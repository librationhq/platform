"""Full-module successor of the unchanged eight expiration contract methods.

Actual combined worker/lifecycle and ordinary PostgreSQL; prepared, not run.
Fictional structural rows do not qualify approval, delivery, fold or proof.
"""
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import threading
import time
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit
from uuid import uuid4

import psycopg
from psycopg.conninfo import make_conninfo
from psycopg.pq import TransactionStatus
from psycopg.types.json import Jsonb

from packages.spine import worker
from packages.spine.notify import lifecycle
import appeal_security_fence as fence
from packages.spine import tenancy
from owner_regression_boundary import OwnerBoundary

_CONFIG = None
FAILED_NOTICE = '00000000-0000-4000-8000-000000009502'
ACTOR = {'type': 'system_job', 'ref': 'notify.expiry_sweeper'}


def configure(admin_dsn, app_dsn):
    global _CONFIG
    admin, app = urlsplit(admin_dsn), urlsplit(app_dsn)
    for value in (admin, app):
        if (value.scheme != 'postgresql' or value.hostname != '127.0.0.1'
                or value.port != 9853 or value.path != '/postgres' or value.fragment
                or parse_qs(value.query, keep_blank_values=True) != {'connect_timeout': ['3']}):
            raise ValueError('Explicit isolated loopback PostgreSQL DSNs are required.')
    if (admin.port != app.port or admin.username != 'postgres' or admin.password != 'test'
            or app.username != 'spine_app' or app.password != 'fictional-expiration-owner'):
        raise ValueError('Separate fictional bootstrap and ordinary credentials required.')
    _CONFIG = admin_dsn, app_dsn


def bounded_dsn(dsn, name):
    return make_conninfo(dsn, application_name=name,
                        options='-c statement_timeout=12000 -c lock_timeout=10000 -c timezone=UTC')


class ExpirationJob:
    def __init__(self, app_dsn, tenant):
        self.name = 'expiration-owner-job-' + uuid4().hex
        self.legacy_name = self.name + '-legacy'
        self.value = self.error = None
        self.done = threading.Event()
        def run():
            try:
                with psycopg.connect(bounded_dsn(app_dsn, self.legacy_name), autocommit=True) as conn:
                    conn.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
                    self.value = worker._expire(conn, tenant_id=tenant,
                        draft_dsn=bounded_dsn(app_dsn, self.name))
            except BaseException as exc:
                self.error = exc
            finally:
                self.done.set()
        self.thread = threading.Thread(target=run, name=self.name)
        self.thread.start()

    def result(self):
        self.thread.join(15)
        if self.thread.is_alive():
            raise AssertionError('Owned expiration thread did not finish within 15 seconds.')
        if self.error is not None:
            raise self.error
        return self.value


class ExpirationOwnershipContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if _CONFIG is None:
            raise RuntimeError('configure(admin_dsn,app_dsn) is required.')
        cls.admin_dsn, cls.app_dsn = _CONFIG

    def setUp(self):
        self.boundary = OwnerBoundary(self, (
            worker._expire, lifecycle.due_notice_ids, lifecycle.expire_due_notice,
            lifecycle.expire_due_notices, lifecycle._end_notice,
        ))
        self.admin = psycopg.connect(bounded_dsn(self.admin_dsn, 'expiration-owner-bootstrap'), autocommit=True)
        self.addCleanup(self.admin.close)
        self.observer = psycopg.connect(bounded_dsn(self.admin_dsn, 'expiration-owner-observer'), autocommit=True)
        self.addCleanup(self.observer.close)
        self.app = psycopg.connect(bounded_dsn(self.app_dsn, 'expiration-owner-direct'), autocommit=True)
        self.addCleanup(self.app.close)
        self.legacy = psycopg.connect(bounded_dsn(self.app_dsn, 'expiration-owner-legacy'), autocommit=True)
        self.addCleanup(self.legacy.close)
        self.jobs = []
        self.addCleanup(self._cleanup_jobs)
        self.tenant = str(uuid4())
        self.admin.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) '
            'VALUES(%s,%s,%s,true)', (self.tenant, 'expiration-owner-fixture-' + self.tenant,
                                     'Fictional Cadwell College'))
        with tenancy.tenant_transaction(self.admin, tenant_id=self.tenant):
            self.admin.execute('INSERT INTO spine.case_security_fences(tenant_id) VALUES(%s)',
                               (self.tenant,))
        self.legacy.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))
        self.assertEqual(self.app.execute('SELECT current_user,rolsuper,rolbypassrls '
            'FROM pg_roles WHERE rolname=current_user').fetchone(), ('spine_app', False, False))
        self.assertIs(worker.tenant_transaction, tenancy.tenant_transaction)
        self.assertIs(worker.assert_session_tenant, tenancy.assert_session_tenant)
        self.assertIs(worker.TenantContextError, tenancy.TenantContextError)
        self.assertIs(worker.due_notice_ids, lifecycle.due_notice_ids)
        self.assertIs(worker.expire_due_notice, lifecycle.expire_due_notice)
        self.assertIs(lifecycle.assert_tenant_transaction, tenancy.assert_tenant_transaction)
        self.assertIs(lifecycle.enter_source_write, fence.enter_source_write)
        self.assertIs(worker.psycopg, psycopg)
        self.assertIs(worker.datetime, datetime)
        self.assertIs(worker.timezone, timezone)

    def _cleanup_jobs(self):
        for job in self.jobs:
            if job.thread.is_alive():
                self.observer.execute('SELECT pg_cancel_backend(pid) FROM pg_stat_activity '
                    'WHERE application_name=ANY(%s) AND pid<>pg_backend_pid()',
                    ([job.name, job.legacy_name],))
                job.thread.join(15)
            self.assertFalse(job.thread.is_alive(), 'Owned expiration thread was not reaped.')

    def _notice(self, expiry, *, state='notice_active', discharged=False, deliveries=True, notice=None):
        notice, card, approval = notice or str(uuid4()), str(uuid4()), str(uuid4())
        with tenancy.tenant_transaction(self.admin, tenant_id=self.tenant):
            fence.enter_source_write(self.admin, tenant_id=self.tenant)
            self.admin.execute("INSERT INTO spine.cards(tenant_id,card_id,base) VALUES(%s,%s,'triaged')",
                               (self.tenant, card))
            self.admin.execute('INSERT INTO spine.audiences(tenant_id,card_id,audience_idx,status,'
                'discharge_reason,discharged_by) VALUES(%s,%s,0,%s,%s,%s)',
                (self.tenant, card, 'discharged' if discharged else 'unserved',
                 'Fictional structural discharge' if discharged else None,
                 'fictional-human' if discharged else None))
            # Real schema rows only. No claim of a real signer, renderer or approval producer.
            self.admin.execute('INSERT INTO spine.approvals(tenant_id,approval_id,card_id,'
                'approver_ref,reason,rendering_hash,artifact) VALUES(%s,%s,%s,%s,%s,%s,%s)',
                (self.tenant, approval, card, 'fictional-human', 'Fictional expiration fixture',
                 bytes(32), Jsonb({'fixture': 'structural-expiration-only'})))
            self.admin.execute('INSERT INTO spine.notices(tenant_id,notice_id,card_id,audience_idx,'
                'owner_ref,state,approval_id,expiry) VALUES(%s,%s,%s,0,%s,%s,%s,%s)',
                (self.tenant, notice, card, 'fictional-owner', state, approval, expiry))
            if deliveries:
                for member, delivery_state, endpoint in (
                        ('expiration-queued', 'queued', '+15550101'),
                        ('expiration-sending', 'sending', '+15550102')):
                    self.admin.execute('INSERT INTO spine.delivery_projections(tenant_id,notice_id,'
                        'recipient_ref,channel,endpoint,state,detail) VALUES(%s,%s,%s,\'sms\',%s,%s,%s)',
                        (self.tenant, notice, member, endpoint, delivery_state,
                         'Fictional queued hold' if delivery_state == 'queued' else 'Fictional wire in progress'))
        return notice, card

    def _state(self, pair):
        notice, card = pair
        with tenancy.tenant_transaction(self.observer, tenant_id=self.tenant):
            row = self.observer.execute('SELECT state,expiry,approval_id FROM spine.notices '
                'WHERE tenant_id=%s AND notice_id=%s', (self.tenant, notice)).fetchone()
            audience = self.observer.execute('SELECT status,discharge_reason,discharged_by '
                'FROM spine.audiences WHERE tenant_id=%s AND card_id=%s AND audience_idx=0',
                (self.tenant, card)).fetchone()
            delivery = self.observer.execute('SELECT delivery_id,recipient_ref,state,detail,updated_at '
                'FROM spine.delivery_projections WHERE tenant_id=%s AND notice_id=%s '
                'ORDER BY recipient_ref', (self.tenant, notice)).fetchall()
            events = self.observer.execute('SELECT staging_id,literal,payload FROM spine.event_staging '
                'WHERE tenant_id=%s AND card_id=%s ORDER BY staging_seq', (self.tenant, card)).fetchall()
        return row, audience, delivery, events

    @staticmethod
    def _reason(expiry):
        return (f"the notice's own expiry {expiry.isoformat()} passed "
                '— a human set this clock at dispatch and the sweeper enforces it')

    def _assert_ended(self, pair, expiry, before, *, discharged=False):
        row, audience, delivery, events = self._state(pair)
        self.assertEqual(row, ('expired', expiry, before[0][2]))
        self.assertEqual(audience, before[1] if discharged else ('served', None, None))
        queued, sending = delivery
        self.assertEqual(queued[0:3], (before[2][0][0], 'expiration-queued', 'endpoint_suppressed'))
        self.assertEqual(queued[3], 'Fictional queued hold — notice expired: never sent — ' + self._reason(expiry))
        self.assertEqual(sending, before[2][1])
        self.assertEqual(len(events), 2)
        self.assertEqual([(e[1], e[2]) for e in events], [
            ('delivery.endpoint_suppressed', {'notice_id': pair[0], 'member_ref': 'expiration-queued',
                'channel': 'sms', 'why': 'notice_expired', '_actor': ACTOR}),
            ('notice.expired', {'notice_id': pair[0], 'actor_ref': 'notify.expiry_sweeper',
                'reason': self._reason(expiry), 'held_rows_withdrawn': 1, '_actor': ACTOR})])

    def _expire(self, *, conn=None, marker='expiration-owner-work'):
        return worker._expire(self.legacy if conn is None else conn, tenant_id=self.tenant,
                              draft_dsn=bounded_dsn(self.app_dsn, marker))

    @contextmanager
    def _observe_connect(self):
        actual, opened = psycopg.connect, []
        def observe(*args, **kwargs):
            conn = actual(*args, **kwargs)
            opened.append(conn)
            self.addCleanup(conn.close)
            return conn
        with patch.object(worker.psycopg, 'connect', observe):
            yield opened

    def _context(self):
        return self.legacy.execute("SELECT current_setting('app.tenant_id',true),"
            "current_setting('app.tenant_transaction',true),current_setting('app.case_source_fence',true)").fetchone()

    def _job(self):
        job = ExpirationJob(self.app_dsn, self.tenant)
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
                self.fail('Expiration ended before expected PostgreSQL wait: ' + repr(job.error))
            time.sleep(.02)
        self.fail('Expected PostgreSQL blocker was not observed within five seconds.')

    def test_actual_ending_suppresses_queued_preserves_sending_and_discharge(self):
        expiry = datetime.now(timezone.utc) - timedelta(hours=2)
        normal = self._notice(expiry)
        discharged = self._notice(expiry, discharged=True)
        before = self._state(normal), self._state(discharged)
        context = self._context()
        with self._observe_connect() as opened:
            self.assertEqual(self._expire(), {'expired': 2})
        self.assertEqual(len(opened), 1)
        self.assertTrue(opened[0].closed)
        self.assertEqual(self._context(), context)
        self.assertEqual(self.legacy.info.transaction_status, TransactionStatus.IDLE)
        self._assert_ended(normal, expiry, before[0])
        self._assert_ended(discharged, expiry, before[1], discharged=True)
        self.assertEqual(self._expire(), {'expired': 0})

    def test_exact_cutoff_exclusions_and_real_null_schema_floor(self):
        cutoff = datetime(2026, 9, 15, 12, tzinfo=timezone.utc)
        older = self._notice(cutoff - timedelta(microseconds=1), deliveries=False)
        others = [self._notice(cutoff, deliveries=False),
                  self._notice(cutoff + timedelta(microseconds=1), deliveries=False),
                  self._notice(cutoff - timedelta(days=1), state='approved', deliveries=False),
                  self._notice(None, state='draft', deliveries=False)]
        prior = [self._state(p) for p in others]
        with self.assertRaises(psycopg.errors.CheckViolation) as caught:
            self._notice(None, deliveries=False)
        self.assertEqual(caught.exception.diag.constraint_name, 'expiry_in_flight')
        with self.assertRaises(tenancy.TenantContextError):
            lifecycle.due_notice_ids(self.legacy, tenant_id=self.tenant, now=cutoff)
        with tenancy.tenant_transaction(self.app, tenant_id=self.tenant):
            self.assertEqual(lifecycle.due_notice_ids(self.app, tenant_id=self.tenant, now=cutoff), [older[0]])
            for notice, _ in others:
                self.assertIsNone(lifecycle.expire_due_notice(self.app, tenant_id=self.tenant,
                                                              notice_id=notice, now=cutoff))
            self.assertIsNone(lifecycle.expire_due_notice(self.app, tenant_id=self.tenant,
                                                          notice_id=str(uuid4()), now=cutoff))
        self.assertEqual([self._state(p) for p in others], prior)
        self.assertEqual(self._state(older)[0][0], 'notice_active')
        self.assertEqual(self._state(older)[3], [])

    def test_configuration_legacy_refusals_and_empty_checkout_close(self):
        with self._observe_connect() as opened:
            for dsn in (None, '', '   ', 123):
                with self.subTest(dsn=dsn), self.assertRaisesRegex(ValueError, 'Expiration requires'):
                    worker._expire(self.legacy, tenant_id=self.tenant, draft_dsn=dsn)
        self.assertEqual(opened, [])
        with self.legacy.transaction():
            with self._observe_connect() as opened, self.assertRaises(tenancy.TenantContextError):
                self._expire()
            self.assertEqual(opened, [])
        for mode in ('closed', 'nonautocommit', 'wrongtenant', 'unset'):
            with self.subTest(mode=mode):
                conn = psycopg.connect(bounded_dsn(self.app_dsn, 'expiration-owner-invalid'), autocommit=True)
                self.addCleanup(conn.close)
                if mode != 'unset':
                    conn.execute("SELECT set_config('app.tenant_id',%s,false)",
                                 (str(uuid4()) if mode == 'wrongtenant' else self.tenant,))
                if mode == 'closed': conn.close()
                if mode == 'nonautocommit': conn.autocommit = False
                with self._observe_connect() as opened, self.assertRaises(tenancy.TenantContextError):
                    self._expire(conn=conn)
                self.assertEqual(opened, [])
                conn.close()
        with self._observe_connect() as opened:
            self.assertEqual(self._expire(), {'expired': 0})
        self.assertEqual(len(opened), 1)
        self.assertTrue(opened[0].closed)

    def test_source_exclusion_precedes_notice_lock_and_stale_recheck(self):
        pair = self._notice(datetime.now(timezone.utc) - timedelta(hours=2))
        before = self._state(pair)
        with tenancy.tenant_transaction(self.app, tenant_id=self.tenant):
            fence.enter_security_admission(self.app, tenant_id=self.tenant)
            job = self._job()
            self._blocked(job, {self.app.info.backend_pid}, 'enter_case_source_write')
            # A late source hook would already hold this row and NOWAIT would fail.
            self.app.execute('SELECT notice_id FROM spine.notices WHERE tenant_id=%s '
                'AND notice_id=%s FOR UPDATE NOWAIT', (self.tenant, pair[0])).fetchone()
            self.assertEqual(self._state(pair), before)
            self.app.execute('UPDATE spine.notices SET expiry=%s WHERE tenant_id=%s AND notice_id=%s',
                (datetime.now(timezone.utc) + timedelta(days=1), self.tenant, pair[0]))
        self.assertEqual(job.result(), {'expired': 0})
        after = self._state(pair)
        self.assertEqual(after[0][0], 'notice_active')
        self.assertEqual(after[1:], before[1:])

    def test_real_row_wait_uses_changed_current_expiry_or_state(self):
        for mutation in ('extended', 'ended', 'still_due'):
            with self.subTest(mutation=mutation):
                old = datetime.now(timezone.utc) - timedelta(hours=2)
                pair = self._notice(old)
                before = self._state(pair)
                current = old - timedelta(hours=1) if mutation == 'still_due' else old + timedelta(days=2)
                with tenancy.tenant_transaction(self.app, tenant_id=self.tenant):
                    fence.enter_source_write(self.app, tenant_id=self.tenant)
                    self.app.execute('SELECT notice_id FROM spine.notices WHERE tenant_id=%s '
                        'AND notice_id=%s FOR UPDATE', (self.tenant, pair[0])).fetchone()
                    job = self._job()
                    self._blocked(job, {self.app.info.backend_pid}, 'FOR UPDATE')
                    if mutation == 'ended':
                        # Structural concurrent state writer, not a claim of an ending producer.
                        self.app.execute("UPDATE spine.notices SET state='notice_resolved' "
                            'WHERE tenant_id=%s AND notice_id=%s', (self.tenant, pair[0]))
                    else:
                        self.app.execute('UPDATE spine.notices SET expiry=%s WHERE tenant_id=%s AND notice_id=%s',
                                         (current, self.tenant, pair[0]))
                self.assertEqual(job.result(), {'expired': 1 if mutation == 'still_due' else 0})
                if mutation == 'still_due':
                    self._assert_ended(pair, current, before)
                else:
                    self.assertEqual(self._state(pair)[1:], before[1:])

    def test_deferred_failure_keeps_prior_commit_rolls_back_second_and_retries_remainder(self):
        cutoff = datetime.now(timezone.utc)
        first = self._notice(cutoff - timedelta(hours=3))
        second = self._notice(cutoff - timedelta(hours=2), notice=FAILED_NOTICE)
        first_before, second_before = self._state(first), self._state(second)
        with self._observe_connect() as opened:
            with self.assertRaises(psycopg.Error) as caught:
                self._expire(marker='expiration-owner-commit-refusal')
        self.assertEqual(caught.exception.sqlstate, 'PX902')
        self.assertEqual(len(opened), 1)
        self.assertTrue(opened[0].closed)
        self._assert_ended(first, first_before[0][1], first_before)
        committed_first = self._state(first)
        self.assertEqual(self._state(second), second_before)
        self.assertEqual(self._expire(), {'expired': 1})
        self.assertEqual(self._state(first), committed_first)
        self._assert_ended(second, second_before[0][1], second_before)

    def test_duplicate_concurrent_candidates_create_one_ending(self):
        expiry = datetime.now(timezone.utc) - timedelta(hours=2)
        pair = self._notice(expiry)
        before = self._state(pair)
        with tenancy.tenant_transaction(self.app, tenant_id=self.tenant):
            fence.enter_source_write(self.app, tenant_id=self.tenant)
            self.app.execute('SELECT notice_id FROM spine.notices WHERE tenant_id=%s '
                'AND notice_id=%s FOR UPDATE', (self.tenant, pair[0])).fetchone()
            first = self._job()
            first_pid = self._blocked(first, {self.app.info.backend_pid}, 'FOR UPDATE')
            second = self._job()
            self._blocked(second, {self.app.info.backend_pid, first_pid}, 'FOR UPDATE')
        self.assertEqual(sorted([first.result()['expired'], second.result()['expired']]), [0, 1])
        self._assert_ended(pair, expiry, before)

    def test_direct_batch_is_caller_atomic_on_outer_rollback(self):
        expiry = datetime.now(timezone.utc) - timedelta(hours=2)
        pairs = [self._notice(expiry), self._notice(expiry - timedelta(hours=1))]
        before = [self._state(p) for p in pairs]
        class RollBackFixture(Exception): pass
        with self.assertRaises(RollBackFixture):
            with tenancy.tenant_transaction(self.app, tenant_id=self.tenant):
                ended = lifecycle.expire_due_notices(self.app, tenant_id=self.tenant,
                                                     now=datetime.now(timezone.utc))
                self.assertEqual({e['notice_id'] for e in ended}, {p[0] for p in pairs})
                self.assertEqual(self.app.execute("SELECT count(*) FROM spine.notices "
                    "WHERE tenant_id=%s AND state='expired'", (self.tenant,)).fetchone()[0], 2)
                self.assertEqual([self._state(p) for p in pairs], before)
                raise RollBackFixture()
        self.assertEqual([self._state(p) for p in pairs], before)
