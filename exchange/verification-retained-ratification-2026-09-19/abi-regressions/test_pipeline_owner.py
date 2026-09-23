"""Seven existing persistence regressions adapted to F-010's actual run ID.

Whole selected pipeline/runs modules; source preparation only. Existing real
connection observation, ownership, lease, rollback and SQL faults are retained.
"""
from contextlib import contextmanager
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

from packages.spine.understand import pipeline as adapter
import appeal_security_fence as fence
from packages.spine import tenancy
from packages.spine.understand import runs as real_runs

PROMPT = 'Fictional pipeline persistence fixture.'
INVALID_OUTPUT = 'literal invalid U1 output for the fictional persistence fixture'
MODEL = ('fictional-persistence-model', 'fixture-v1')
BOUNDARIES = ('start', 'landing', 'step', 'terminal')
FAIL_CARDS = {name: '00000000-0000-4000-8000-00000000940' + str(i)
              for i, name in enumerate(BOUNDARIES, 1)}
BEST_EFFORT_CARD = '00000000-0000-4000-8000-000000009405'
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
            or ordinary.password != 'fictional-pipeline-owner'):
        raise ValueError('Separate fictional bootstrap and ordinary credentials required.')
    _CONFIG = admin_dsn, app_dsn


def bounded_dsn(dsn, name):
    return make_conninfo(dsn, application_name=name,
                        options='-c statement_timeout=12000 -c lock_timeout=10000')


class PipelineJob:
    """One owned thread, real connections and bounded server waits."""
    def __init__(self, app_dsn, tenant, invoke):
        self.name = 'pipeline-owner-job-' + uuid4().hex
        self.legacy_name = self.name + '-legacy'
        self.value = None
        self.error = None
        self.done = threading.Event()

        def run():
            try:
                with psycopg.connect(bounded_dsn(app_dsn, self.legacy_name),
                                      autocommit=True) as legacy:
                    legacy.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
                    self.value = invoke(legacy, bounded_dsn(app_dsn, self.name))
            except BaseException as exc:
                self.error = exc
            finally:
                self.done.set()
        self.thread = threading.Thread(target=run, name=self.name)
        self.thread.start()

    def result(self):
        self.thread.join(15)
        if self.thread.is_alive():
            raise AssertionError('Owned pipeline thread did not finish within 15 seconds.')
        if self.error is not None:
            raise self.error
        return self.value


class PipelineOwnershipContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if _CONFIG is None:
            raise RuntimeError('configure(admin_dsn,app_dsn) is required.')
        cls.admin_dsn, cls.app_dsn = _CONFIG

    def setUp(self):
        self.admin = psycopg.connect(bounded_dsn(self.admin_dsn, 'pipeline-owner-bootstrap'), autocommit=True)
        self.addCleanup(self.admin.close)
        self.observer = psycopg.connect(bounded_dsn(self.admin_dsn, 'pipeline-owner-observer'), autocommit=True)
        self.addCleanup(self.observer.close)
        self.legacy = psycopg.connect(bounded_dsn(self.app_dsn, 'pipeline-owner-legacy'), autocommit=True)
        self.addCleanup(self.legacy.close)
        self.jobs = []
        self.addCleanup(self._cleanup_jobs)
        self.tenant = str(uuid4())
        self.refs = {}
        self.admin.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) '
            'VALUES(%s,%s,%s,true)', (self.tenant, 'pipeline-owner-fixture-' + self.tenant,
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
        self.assertIs(adapter.record_step, real_runs.record_step)
        self.assertIs(real_runs.enter_source_write, fence.enter_source_write)
        self.assertIs(adapter.psycopg, psycopg)

    def _cleanup_jobs(self):
        for job in self.jobs:
            if job.thread.is_alive():
                self.observer.execute('SELECT pg_cancel_backend(pid) FROM pg_stat_activity '
                    'WHERE application_name=ANY(%s) AND pid<>pg_backend_pid()',
                    ([job.name, job.legacy_name],))
                job.thread.join(15)
            self.assertFalse(job.thread.is_alive(), 'Owned pipeline thread was not reaped.')

    def _card(self, base='understanding', *, card=None, report=False):
        card = card or str(uuid4())
        with tenancy.tenant_transaction(self.admin, tenant_id=self.tenant):
            fence.enter_source_write(self.admin, tenant_id=self.tenant)
            self.admin.execute('INSERT INTO spine.cards(tenant_id,card_id,base) VALUES(%s,%s,%s)',
                               (self.tenant, card, base))
            if report:
                # Actual legal legacy null-receipt source, not a real intake act.
                report_id = self.admin.execute('INSERT INTO spine.reports(tenant_id,card_id,'
                    'source_channel,verification_tier,content_text,provenance,intake_priority) '
                    "VALUES(%s,%s,'operator_console','operator',%s,%s,'normal') RETURNING report_id",
                    (self.tenant, card, 'Fictional entrance is obstructed.',
                     Jsonb({'source': 'fictional pipeline persistence fixture'}))).fetchone()[0]
                self.refs[card] = ['report:' + str(report_id)]
        return card

    def _state(self, card):
        with tenancy.tenant_transaction(self.observer, tenant_id=self.tenant):
            state = self.observer.execute('SELECT base,resolve,protect FROM spine.cards '
                'WHERE tenant_id=%s AND card_id=%s', (self.tenant, card)).fetchone()
            stages = self.observer.execute('SELECT staging_id,literal,payload FROM spine.event_staging '
                'WHERE tenant_id=%s AND card_id=%s ORDER BY staging_seq', (self.tenant, card)).fetchall()
            runs = self.observer.execute('SELECT run_id,step,model_id,model_version,prompt_hash,'
                'input_refs,source_refs,output FROM spine.ai_runs WHERE tenant_id=%s AND card_id=%s '
                'ORDER BY run_id', (self.tenant, card)).fetchall()
        return state, stages, runs

    def _context(self, conn=None):
        conn = self.legacy if conn is None else conn
        return conn.execute("SELECT current_setting('app.tenant_id',true),"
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

    def _invoke(self, boundary, card, *, legacy=None, dsn=None, model_for=None):
        legacy = self.legacy if legacy is None else legacy
        dsn = bounded_dsn(self.app_dsn, 'pipeline-owner-write') if dsn is None else dsn
        if boundary == 'start':
            return adapter.enter_understanding(legacy, tenant_id=self.tenant, card_id=card,
                                                persistence_dsn=dsn)
        if boundary == 'landing':
            return adapter._land_the_card(legacy, self.tenant, card, 5.0, persistence_dsn=dsn)
        if boundary == 'step':
            return adapter._seal(legacy, self.tenant, card, 'u1', INVALID_OUTPUT,
                {'u1': PROMPT}, self.refs[card], model_for or (lambda step: MODEL),
                None, {}, 'fictional-taxonomy-v1', persistence_dsn=dsn)
        if boundary == 'terminal':
            return adapter._seal_pipeline(legacy, self.tenant, card,
                'understand.pipeline_degraded', ['u1'], ['invalid_output'],
                gated=False, route='triage_review', persistence_dsn=dsn)
        raise AssertionError('Unknown persistence boundary.')

    def _one_checkout_closed(self, opened):
        self.assertEqual(len(opened), 1)
        self.assertTrue(opened[0].closed)

    def test_start_cas_commits_early_return_and_preserves_later_states(self):
        for base in ('received', 'understanding', 'triage_review'):
            with self.subTest(base=base):
                card = self._card(base)
                context = self._context()
                with self._observe_real_connect() as opened:
                    self.assertIsNone(self._invoke('start', card))
                self._one_checkout_closed(opened)
                self._assert_legacy(context)
                expected = 'understanding' if base == 'received' else base
                self.assertEqual(self._state(card), ((expected, 'none', 'none'), [], []))
        later = self._card('triaged')
        before = self._state(later)
        with self._observe_real_connect() as opened:
            with self.assertRaisesRegex(ValueError, 'will not start on a card'):
                self._invoke('start', later)
        self._one_checkout_closed(opened)
        self.assertEqual(self._state(later), before)

    def test_deadline_and_terminal_pairs_commit_or_refuse_atomically(self):
        sentinel = self._card('received')
        sentinel_before = self._state(sentinel)
        for boundary, literal in (('landing', 'understand.card_landed'),
                                  ('terminal', 'understand.pipeline_degraded')):
            with self.subTest(boundary=boundary):
                card = self._card()
                with self._observe_real_connect() as opened:
                    self.assertIsNone(self._invoke(boundary, card))
                self._one_checkout_closed(opened)
                state, stages, runs = self._state(card)
                self.assertEqual(state, ('triage_review', 'none', 'none'))
                self.assertEqual(runs, [])
                self.assertEqual(len(stages), 1)
                self.assertEqual(stages[0][1], literal)
                expected = ({'cause': 'card_deadline', 'card_landing_seconds': 5.0,
                             '_actor': {'type': 'system_job', 'ref': 'understand.pipeline'}}
                            if boundary == 'landing' else
                            {'steps_degraded': ['u1'], 'cause': ['invalid_output'],
                             'gated_at_u1': False, 'needs_operator': True,
                             '_actor': {'type': 'system_job', 'ref': 'understand.pipeline'}})
                self.assertEqual(stages[0][2], expected)
                stale = self._card('triaged')
                before = self._state(stale)
                with self.assertRaises(ValueError):
                    self._invoke(boundary, stale)
                self.assertEqual(self._state(stale), before)
        continued = self._card()
        with self._observe_real_connect() as opened:
            adapter._seal_pipeline(self.legacy, self.tenant, continued,
                'understand.pipeline_completed', [], [], gated=False, route='continue',
                persistence_dsn=bounded_dsn(self.app_dsn, 'pipeline-owner-continue'))
        self._one_checkout_closed(opened)
        state, stages, runs = self._state(continued)
        self.assertEqual(state, ('understanding', 'none', 'none'))
        self.assertEqual(runs, [])
        self.assertEqual([(s[1], s[2]) for s in stages], [('understand.pipeline_completed',
            {'steps_degraded': [], 'gated_at_u1': False, 'needs_operator': False,
             '_actor': {'type': 'system_job', 'ref': 'understand.pipeline'}})])
        self.assertEqual(self._state(sentinel), sentinel_before)

    def test_real_step_persistence_commits_run_and_actor_linked_stage(self):
        card = self._card(report=True)
        context = self._context()
        with self._observe_real_connect() as opened:
            run_id, result = self._invoke('step', card)
        self._one_checkout_closed(opened)
        self._assert_legacy(context)
        self.assertEqual(result.cause, 'invalid_output')
        state, stages, runs = self._state(card)
        self.assertEqual(state, ('understanding', 'none', 'none'))
        self.assertEqual(len(runs), 1)
        run = runs[0]
        self.assertEqual(run_id, str(run[0]))
        self.assertEqual(run[1:4], ('u1', *MODEL))
        self.assertEqual(bytes(run[4]), hashlib.sha256(PROMPT.encode()).digest())
        self.assertEqual(run[5:7], (self.refs[card], self.refs[card]))
        self.assertEqual(run[7]['cause'], 'invalid_output')
        self.assertTrue(run[7]['abstained'])
        self.assertNotIn('detail', run[7])
        self.assertEqual(len(stages), 1)
        self.assertEqual(stages[0][1], 'understand.abstained')
        self.assertEqual(stages[0][2], {'step': 'u1', 'ai_run_id': str(run[0]),
            'model': {'id': MODEL[0], 'version': MODEL[1]}, 'model_requested': MODEL[0],
            'model_served': None, '_actor': {'type': 'ai_run', 'ref': str(run[0])},
            'cause': 'invalid_output'})

    def test_each_late_commit_refusal_rolls_back_its_entire_new_unit(self):
        sentinel = self._card('received')
        sentinel_before = self._state(sentinel)
        for index, boundary in enumerate(BOUNDARIES, 1):
            with self.subTest(boundary=boundary):
                card = self._card('received' if boundary == 'start' else 'understanding',
                                  card=FAIL_CARDS[boundary], report=boundary == 'step')
                before, context = self._state(card), self._context()
                dsn = bounded_dsn(self.app_dsn, 'pipeline-owner-commit-' + boundary)
                with self._observe_real_connect() as opened:
                    with self.assertRaises(psycopg.Error) as caught:
                        self._invoke(boundary, card, dsn=dsn)
                self.assertEqual(caught.exception.sqlstate, 'PZ10' + str(index))
                self._one_checkout_closed(opened)
                self._assert_legacy(context)
                self.assertEqual(self._state(card), before)
                self.assertEqual(self._state(sentinel), sentinel_before)
                # Same actual helper can retry after the fixture's commit refusal.
                result = self._invoke(boundary, card)
                if boundary == 'step':
                    run_id, claim = result
                    self.assertEqual(claim.cause, 'invalid_output')
                    persisted = self._state(card)[2]
                    self.assertEqual(len(persisted), 1)
                    self.assertEqual(run_id, str(persisted[0][0]))
                else:
                    self.assertIsNone(result)
                    expected = 'understanding' if boundary == 'start' else 'triage_review'
                    self.assertEqual(self._state(card)[0][0], expected)

    def _blocked(self, job, blocker_pid):
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            rows = self.observer.execute('SELECT query,pg_blocking_pids(pid) '
                'FROM pg_stat_activity WHERE application_name=%s', (job.name,)).fetchall()
            if len(rows) == 1 and blocker_pid in rows[0][1]:
                return rows[0][0]
            if job.done.is_set():
                self.fail('Persistence ended before required source wait: ' + repr(job.error))
            time.sleep(.02)
        self.fail('Actual PostgreSQL source blocker not observed within five seconds.')

    def test_source_entry_precedes_all_four_mutation_boundaries(self):
        for boundary in BOUNDARIES:
            with self.subTest(boundary=boundary):
                card = self._card('received' if boundary == 'start' else 'understanding',
                                  report=boundary == 'step')
                before = self._state(card)
                with psycopg.connect(bounded_dsn(self.app_dsn, 'pipeline-owner-blocker'),
                                      autocommit=True) as blocker:
                    with tenancy.tenant_transaction(blocker, tenant_id=self.tenant):
                        fence.enter_security_admission(blocker, tenant_id=self.tenant)
                        job = PipelineJob(self.app_dsn, self.tenant,
                            lambda legacy, dsn: self._invoke(boundary, card, legacy=legacy, dsn=dsn))
                        self.jobs.append(job)
                        query = self._blocked(job, blocker.info.backend_pid)
                        self.assertIn('enter_case_source_write', query)
                        self.assertEqual(self._state(card), before)
                        if boundary == 'start':
                            blocker.execute("UPDATE spine.cards SET base='triage_review' "
                                'WHERE tenant_id=%s AND card_id=%s', (self.tenant, card))
                        self.assertFalse(job.done.is_set())
                result = job.result()
                state, stages, runs = self._state(card)
                if boundary == 'step':
                    run_id, claim = result
                    self.assertEqual(claim.cause, 'invalid_output')
                    self.assertEqual((len(stages), len(runs)), (1, 1))
                    self.assertEqual(run_id, str(runs[0][0]))
                else:
                    self.assertIsNone(result)
                    self.assertEqual(state[0], 'triage_review')
                    self.assertEqual(len(stages), 0 if boundary == 'start' else 1)

    def _can_take_lease(self, card):
        key = 'understand:' + self.tenant + ':' + card
        acquired = self.observer.execute('SELECT pg_try_advisory_lock(hashtextextended(%s,0))',
                                        (key,)).fetchone()[0]
        if acquired:
            self.assertTrue(self.observer.execute(
                'SELECT pg_advisory_unlock(hashtextextended(%s,0))', (key,)).fetchone()[0])
        return acquired

    def test_callbacks_and_each_checkout_leave_legacy_lease_intact(self):
        card = self._card('received', report=True)
        context = self._context()
        with psycopg.connect(bounded_dsn(self.app_dsn, 'pipeline-owner-callback'),
                              autocommit=True) as callback_conn:
            with adapter._card_lease(self.legacy, self.tenant, card):
                self.assertFalse(self._can_take_lease(card))
                for boundary in BOUNDARIES:
                    with self.subTest(boundary=boundary):
                        calls = []
                        with self._observe_real_connect() as opened:
                            def model_for(step):
                                calls.append(step)
                                self.assertEqual(opened, [])
                                self._assert_legacy(context)
                                # Actual exclusive admission would block behind
                                # an already-open shared persistence unit.
                                with tenancy.tenant_transaction(callback_conn, tenant_id=self.tenant):
                                    fence.enter_security_admission(callback_conn, tenant_id=self.tenant)
                                return MODEL
                            self._invoke(boundary, card, model_for=model_for)
                        self._one_checkout_closed(opened)
                        self.assertEqual(calls, ['u1'] if boundary == 'step' else [])
                        self._assert_legacy(context)
                        self.assertFalse(self._can_take_lease(card))
                before = self._state(card)
                with self._observe_real_connect() as opened:
                    def refuse_model(step):
                        self.assertEqual(opened, [])
                        raise RuntimeError('Fictional model metadata callback refusal')
                    with self.assertRaisesRegex(RuntimeError, 'Fictional model metadata callback refusal'):
                        self._invoke('step', card, model_for=refuse_model)
                self.assertEqual(opened, [])
                self.assertEqual(self._state(card), before)
                self.assertFalse(self._can_take_lease(card))
        self.assertTrue(self._can_take_lease(card))
        self._assert_legacy(context)

    def test_best_effort_failure_landing_keeps_type_only_and_suppresses_refusal(self):
        card = self._card()
        with self._observe_real_connect() as opened:
            self.assertIsNone(adapter._land_for_a_human(self.legacy, self.tenant, card,
                'ValueError', persistence_dsn=bounded_dsn(self.app_dsn, 'pipeline-owner-failed-build')))
        self._one_checkout_closed(opened)
        state, stages, runs = self._state(card)
        self.assertEqual(state, ('triage_review', 'none', 'none'))
        self.assertEqual(runs, [])
        self.assertEqual([(s[1], s[2]) for s in stages], [('understand.pipeline_degraded',
            {'steps_degraded': [], 'gated_at_u1': False, 'needs_operator': True,
             'build_failed': 'ValueError', '_actor': {'type': 'system_job', 'ref': 'understand.pipeline'}})])
        for base, fixed_card, marker in (
                ('received', None, 'pipeline-owner-never-started'),
                ('understanding', BEST_EFFORT_CARD, 'pipeline-owner-commit-best-effort')):
            with self.subTest(base=base):
                refused = self._card(base, card=fixed_card)
                before = self._state(refused)
                if fixed_card is not None:
                    # Establish that this exact fixture reaches the actual
                    # deferred COMMIT error before testing its suppression.
                    with self.assertRaises(psycopg.Error) as caught:
                        adapter._seal_pipeline(self.legacy, self.tenant, refused,
                            'understand.pipeline_degraded', [], [], gated=False,
                            route='triage_review', build_failed='RuntimeError',
                            persistence_dsn=bounded_dsn(self.app_dsn, marker))
                    self.assertEqual(caught.exception.sqlstate, 'PZ104')
                    self.assertEqual(self._state(refused), before)
                with self._observe_real_connect() as opened:
                    self.assertIsNone(adapter._land_for_a_human(self.legacy, self.tenant, refused,
                        'RuntimeError', persistence_dsn=bounded_dsn(self.app_dsn, marker)))
                self._one_checkout_closed(opened)
                self.assertEqual(self._state(refused), before)
