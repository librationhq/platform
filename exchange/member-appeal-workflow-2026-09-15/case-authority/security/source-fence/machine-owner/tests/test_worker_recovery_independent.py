"""Prepared real-PG recovery contracts; not executed or whole-worker evidence.

A separately reviewed future instrument must supply exact worker/walk extracts
and the real selected dependencies. The only continuation replacements are
fail-fast negative tripwires in tests that require those branches never to run.
No owner, database result, statespec action or recovery function is substituted.
"""
from contextlib import contextmanager, ExitStack
from datetime import datetime, timezone
import hashlib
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

import worker_recovery_owner as adapter
import walk_recovery_advance as advance
import appeal_security_fence as fence
from packages.spine import tenancy
from packages.spine.statespec import model

NOW = datetime(2026, 8, 1, 4, 0, tzinfo=timezone.utc)
COMPLETED = 'understand.pipeline_completed'
FAIL_CARD = '00000000-0000-4000-8000-000000009301'
_CONFIG = None


def configure(admin_dsn, app_dsn):
    global _CONFIG
    admin, ordinary = urlsplit(admin_dsn), urlsplit(app_dsn)
    for value in (admin, ordinary):
        if (value.scheme != 'postgresql' or value.hostname != '127.0.0.1'
                or value.port is None or value.path != '/postgres' or value.fragment
                or parse_qs(value.query, keep_blank_values=True) != {'connect_timeout': ['3']}):
            raise ValueError('Explicit isolated loopback PostgreSQL DSNs are required.')
    if (admin.port != ordinary.port or admin.username != 'postgres'
            or admin.password != 'test' or ordinary.username != 'spine_app'
            or ordinary.password != 'fictional-worker-recovery'):
        raise ValueError('Separate fictional bootstrap and ordinary application credentials required.')
    _CONFIG = admin_dsn, app_dsn


class RecoveryJob:
    """Owned thread/connections, with real lock/statement bounds and no mocks."""
    def __init__(self, app_dsn, tenant, card):
        self.name = 'recovery-job-' + uuid4().hex
        self.legacy_name = self.name + '-legacy'
        self.result_value = None
        self.error = None
        self.done = threading.Event()
        def run():
            try:
                child_dsn = make_conninfo(app_dsn, application_name=self.name,
                    options='-c statement_timeout=12000 -c lock_timeout=10000')
                with psycopg.connect(make_conninfo(app_dsn, application_name=self.legacy_name),
                                      autocommit=True) as conn:
                    conn.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
                    self.result_value = adapter._recover_sealed_strand_owned(
                        conn, draft_dsn=child_dsn, tenant_id=tenant, card_id=card)
            except BaseException as exc:
                self.error = exc
            finally:
                self.done.set()
        self.thread = threading.Thread(target=run, name=self.name)
        self.thread.start()

    def result(self):
        self.thread.join(15)
        if self.thread.is_alive():
            raise AssertionError('Owned recovery thread did not finish within 15 seconds.')
        if self.error is not None:
            raise self.error
        if not isinstance(self.result_value, bool):
            raise AssertionError('Recovery did not return its declared boolean.')
        return self.result_value


class WorkerRecoveryContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if _CONFIG is None:
            raise RuntimeError('configure(admin_dsn, app_dsn) is required.')
        cls.admin_dsn, cls.app_dsn = _CONFIG

    def setUp(self):
        self.admin = psycopg.connect(self.admin_dsn, autocommit=True)
        self.observer = psycopg.connect(self.admin_dsn, autocommit=True)
        self.legacy = psycopg.connect(self.app_dsn, autocommit=True)
        self.addCleanup(self.admin.close)
        self.addCleanup(self.observer.close)
        self.addCleanup(self.legacy.close)
        self.jobs = []
        self.addCleanup(self._cleanup_jobs)
        self.tenant = str(uuid4())
        self.admin.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) '
            'VALUES(%s,%s,%s,true)', (self.tenant, 'recovery-owner-fixture-' + self.tenant,
                                     'Fictional Cadwell College'))
        with tenancy.tenant_transaction(self.admin, tenant_id=self.tenant):
            self.admin.execute('INSERT INTO spine.case_security_fences(tenant_id) VALUES(%s)',
                               (self.tenant,))
        self.legacy.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))
        self.assertEqual(self.legacy.execute(
            'SELECT current_user,rolsuper,rolbypassrls FROM pg_roles WHERE rolname=current_user'
        ).fetchone(), ('spine_app', False, False))
        self.assertIs(adapter.tenant_transaction, tenancy.tenant_transaction)
        self.assertIs(adapter.assert_session_tenant, tenancy.assert_session_tenant)
        self.assertIs(adapter.TenantContextError, tenancy.TenantContextError)
        self.assertIs(adapter.enter_source_write, fence.enter_source_write)
        self.assertIs(adapter._advance_to_triaged, advance._advance_to_triaged)
        self.assertIs(advance.actions, model.actions)
        self.assertIs(advance.Base, model.Base)
        self.assertIs(advance.CardState, model.CardState)
        self.assertIs(adapter.psycopg, psycopg)

    def _cleanup_jobs(self):
        for job in self.jobs:
            if job.thread.is_alive():
                self.observer.execute('SELECT pg_cancel_backend(pid) FROM pg_stat_activity '
                    'WHERE application_name=ANY(%s) AND pid<>pg_backend_pid()',
                    ([job.name, job.legacy_name],))
                job.thread.join(15)
            self.assertFalse(job.thread.is_alive(), 'Owned recovery thread was not reaped.')

    def _card(self, *, kind='staging', card=None, base='understanding', report=False):
        card = card or str(uuid4())
        with tenancy.tenant_transaction(self.admin, tenant_id=self.tenant):
            fence.enter_source_write(self.admin, tenant_id=self.tenant)
            self.admin.execute('INSERT INTO spine.cards(tenant_id,card_id,base) VALUES(%s,%s,%s)',
                               (self.tenant, card, base))
            if report:
                # Explicit legal null-receipt legacy fixture, not real intake.
                self.admin.execute('INSERT INTO spine.reports(tenant_id,card_id,source_channel,'
                    'verification_tier,content_text,provenance,intake_priority) '
                    "VALUES(%s,%s,'operator_console','operator',%s,%s,'normal')",
                    (self.tenant, card, 'Fictional entrance is obstructed.',
                     Jsonb({'source': 'fictional recovery fixture'})))
            if kind in ('staging', 'degraded'):
                self.admin.execute('INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) '
                    'VALUES(%s,%s,%s,%s)', (self.tenant, card,
                        COMPLETED if kind == 'staging' else 'understand.pipeline_degraded',
                        Jsonb({'steps_degraded': [], 'gated_at_u1': False,
                               'needs_operator': kind == 'degraded',
                               '_actor': {'type': 'system_job', 'ref': 'understand.pipeline'}})))
            elif kind == 'event':
                event = str(uuid4())
                seq = self.admin.execute('SELECT coalesce(max(seq),0)+1 FROM spine.events '
                    'WHERE tenant_id=%s', (self.tenant,)).fetchone()[0]
                raw = ('LOCAL STRUCTURAL COMPLETION FIXTURE ' + event).encode()
                # Existing NULL-origin event path, never a claimed fold/token.
                self.admin.execute('INSERT INTO spine.events(event_id,tenant_id,seq,card_id,literal,'
                    'actor_type,actor_ref,payload,canonical_bytes,row_hash) '
                    "VALUES(%s,%s,%s,%s,%s,'system_job','understand.pipeline',%s,%s,%s)",
                    (event, self.tenant, seq, card, COMPLETED,
                     Jsonb({'steps_degraded': [], 'gated_at_u1': False, 'needs_operator': False}),
                     raw, hashlib.sha256(raw).digest()))
            elif kind != 'absent':
                raise AssertionError('Unknown fixture kind.')
        return card

    def _state(self, card):
        with tenancy.tenant_transaction(self.observer, tenant_id=self.tenant):
            state = self.observer.execute('SELECT base,resolve,protect FROM spine.cards '
                'WHERE tenant_id=%s AND card_id=%s', (self.tenant, card)).fetchone()
            staged = self.observer.execute('SELECT staging_id,literal,payload FROM spine.event_staging '
                'WHERE tenant_id=%s AND card_id=%s ORDER BY staging_seq', (self.tenant, card)).fetchall()
            events = self.observer.execute('SELECT event_id,literal,payload FROM spine.events '
                'WHERE tenant_id=%s AND card_id=%s ORDER BY seq', (self.tenant, card)).fetchall()
            counts = tuple(self.observer.execute('SELECT count(*) FROM spine.' + name +
                ' WHERE tenant_id=%s AND card_id=%s', (self.tenant, card)).fetchone()[0]
                for name in ('ai_runs', 'routing_records', 'impact_snapshots', 'audiences', 'notices'))
        return state, staged, events, counts

    def _context(self):
        return self.legacy.execute("SELECT current_setting('app.tenant_id',true),"
            "current_setting('app.tenant_transaction',true),"
            "current_setting('app.case_source_fence',true)").fetchone()

    def _assert_legacy(self, context):
        self.assertFalse(self.legacy.closed)
        self.assertTrue(self.legacy.autocommit)
        self.assertEqual(self.legacy.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(self._context(), context)

    @contextmanager
    def _observe_real_connect(self):
        actual = psycopg.connect
        opened = []
        def observe(*args, **kwargs):
            conn = actual(*args, **kwargs)
            opened.append(conn)
            self.addCleanup(conn.close)
            return conn
        with patch.object(adapter.psycopg, 'connect', observe):
            yield opened

    def _recover(self, card):
        return adapter._recover_sealed_strand_owned(self.legacy, draft_dsn=self.app_dsn,
                                                    tenant_id=self.tenant, card_id=card)

    def _queue(self, dsn=None):
        # Test ONLY the recovery branch. No continuation dependency is supplied
        # as if qualified: each forbidden call fails and is independently counted.
        calls = []
        def forbidden(*args, **kwargs):
            calls.append(True)
            raise AssertionError('Recovery must not enter provider/prompt/route/draft continuation.')
        with ExitStack() as stack:
            for name in ('graph_release_in_force', 'understand_and_route', '_assess_and_draft_owned'):
                stack.enter_context(patch.object(adapter, name, forbidden, create=True))
            result = adapter._understand(self.legacy, tenant_id=self.tenant,
                understanding=object(), now=NOW, draft_dsn=dsn or self.app_dsn)
        self.assertEqual(calls, [])
        return result

    def test_staging_and_event_only_completion_recover_without_new_work(self):
        for kind in ('staging', 'event'):
            with self.subTest(kind=kind):
                card = self._card(kind=kind)
                before, context = self._state(card), self._context()
                with self._observe_real_connect() as opened:
                    self.assertIs(self._recover(card), True)
                self.assertEqual(len(opened), 1)
                self.assertTrue(opened[0].closed)
                self._assert_legacy(context)
                self.assertEqual(self._state(card), (('triaged', 'none', 'none'), *before[1:]))
                self.assertEqual(before[3], (0, 0, 0, 0, 0))

    def test_absent_degraded_or_other_card_completion_is_false(self):
        other = self._card()
        other_before = self._state(other)
        for kind in ('absent', 'degraded'):
            with self.subTest(kind=kind):
                card = self._card(kind=kind)
                before, context = self._state(card), self._context()
                with self._observe_real_connect() as opened:
                    self.assertIs(self._recover(card), False)
                self.assertEqual(len(opened), 1)
                self.assertTrue(opened[0].closed)
                self.assertEqual(self._state(card), before)
                self._assert_legacy(context)
        self.assertEqual(self._state(other), other_before)

    def test_unowned_old_entry_and_stale_card_refuse_without_changes(self):
        card = self._card()
        before = self._state(card)
        with self.assertRaises(psycopg.Error) as caught:
            adapter._recover_sealed_strand(self.legacy, tenant_id=self.tenant, card_id=card)
        self.assertEqual(caught.exception.sqlstate, 'PFS03')
        self.assertEqual(self._state(card), before)
        self.assertIs(self._recover(card), True)
        stale = self._card(base='triage_review')
        stale_before, context = self._state(stale), self._context()
        with self._observe_real_connect() as opened:
            with self.assertRaisesRegex(ValueError,
                    "pipeline_complete expected the card in 'understanding' and found 'triage_review'"):
                self._recover(stale)
        self.assertEqual(len(opened), 1)
        self.assertTrue(opened[0].closed)
        self.assertEqual(self._state(stale), stale_before)
        self._assert_legacy(context)

    def test_deferred_commit_failure_rolls_back_and_queue_does_not_count_success(self):
        card = self._card(card=FAIL_CARD, report=True)
        before, context = self._state(card), self._context()
        dsn = make_conninfo(self.app_dsn, application_name='recovery-fixture-commit-refusal')
        with self._observe_real_connect() as opened:
            result = self._queue(dsn)
        self.assertEqual(len(opened), 1)
        self.assertTrue(opened[0].closed)
        self.assertEqual({k: result[k] for k in ('understood', 'recovered', 'drafted', 'to_a_human')},
                         {'understood': 0, 'recovered': 0, 'drafted': 0, 'to_a_human': 0})
        self.assertEqual(len(result['failures']), 1)
        self.assertEqual(result['failures'][0]['card_id'], card)
        self.assertIn('recover: RaiseException: Fictional recovery commit refusal',
                      result['failures'][0]['error'])
        self.assertEqual(self._state(card), before)
        self._assert_legacy(context)
        self.assertEqual(self._queue(), {'understood': 0, 'recovered': 1, 'drafted': 0,
                                         'to_a_human': 0, 'failures': []})
        self.assertEqual(self._state(card), (('triaged', 'none', 'none'), *before[1:]))

    def _blocked(self, job, blocker_pid):
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            rows = self.observer.execute('SELECT query,pg_blocking_pids(pid) '
                'FROM pg_stat_activity WHERE application_name=%s', (job.name,)).fetchall()
            if len(rows) == 1 and blocker_pid in rows[0][1]:
                return rows[0][0]
            if job.done.is_set():
                self.fail('Recovery finished before the required source-lock wait: ' + repr(job.error))
            time.sleep(.02)
        self.fail('Actual PostgreSQL source blocker not observed within five seconds.')

    def test_admission_blocks_source_entry_before_discriminator(self):
        card = self._card()
        with psycopg.connect(self.admin_dsn, autocommit=True) as blocker:
            with tenancy.tenant_transaction(blocker, tenant_id=self.tenant):
                fence.enter_security_admission(blocker, tenant_id=self.tenant)
                job = RecoveryJob(self.app_dsn, self.tenant, card)
                self.jobs.append(job)
                query = self._blocked(job, blocker.info.backend_pid)
                self.assertIn('enter_case_source_write', query)
                self.assertEqual(self._state(card)[0], ('understanding', 'none', 'none'))
                # Legal removal of this pending, outcome-free fictional stage.
                # If the discriminator ran before source entry, recovery would
                # remember True and incorrectly advance after this release.
                removed = blocker.execute('DELETE FROM spine.event_staging WHERE tenant_id=%s '
                    'AND card_id=%s AND literal=%s RETURNING staging_id',
                    (self.tenant, card, COMPLETED)).fetchall()
                self.assertEqual(len(removed), 1)
                self.assertFalse(job.done.is_set())
        self.assertIs(job.result(), False)
        self.assertEqual(self._state(card), (('understanding', 'none', 'none'), [], [], (0, 0, 0, 0, 0)))

    def test_parallel_shared_writer_does_not_block_recovery(self):
        card = self._card()
        before = self._state(card)
        with psycopg.connect(self.app_dsn, autocommit=True) as writer:
            with tenancy.tenant_transaction(writer, tenant_id=self.tenant):
                fence.enter_source_write(writer, tenant_id=self.tenant)
                job = RecoveryJob(self.app_dsn, self.tenant, card)
                self.jobs.append(job)
                self.assertIs(job.result(), True)
                self.assertEqual(writer.info.transaction_status, TransactionStatus.INTRANS)
                self.assertEqual(self._state(card), (('triaged', 'none', 'none'), *before[1:]))

    def test_actual_queue_counts_committed_recoveries_and_skips_continuation(self):
        cards = [self._card(kind=kind, report=True) for kind in ('staging', 'event')]
        before = {card: self._state(card) for card in cards}
        context = self._context()
        self.assertEqual({c for c, _refs in adapter._pending_cards(
            self.legacy, tenant_id=self.tenant, limit=adapter.CARDS_PER_BEAT)}, set(cards))
        with self._observe_real_connect() as opened:
            result = self._queue()
        self.assertEqual(len(opened), 2)
        self.assertTrue(all(c.closed for c in opened))
        self.assertEqual(result, {'understood': 0, 'recovered': 2, 'drafted': 0,
                                  'to_a_human': 0, 'failures': []})
        self._assert_legacy(context)
        for card in cards:
            self.assertEqual(self._state(card), (('triaged', 'none', 'none'), *before[card][1:]))
        with self._observe_real_connect() as reopened:
            self.assertEqual(self._queue(), {'understood': 0, 'recovered': 0, 'drafted': 0,
                                            'to_a_human': 0, 'failures': []})
        self.assertEqual(reopened, [])
