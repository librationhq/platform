"""Independent Freeze challenges using finite candidate fixture helpers."""
from contextlib import contextmanager
import unittest
from unittest.mock import patch

import psycopg
from psycopg_pool import ConnectionPool
from fastapi.testclient import TestClient

from packages.spine.api import console_api, db, session
from packages.spine.api.app import app
from packages.spine.tests import db_util, test_console_freeze as base, test_freeze_review as fixture
from packages.spine.tenancy import assert_tenant_transaction

observations = []

class IndependentFreeze(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        base.prepare_freeze_fixture(cls)
    tearDownClass = classmethod(base.FreezeRoute.tearDownClass.__func__)
    setUp = base.FreezeRoute.setUp
    _switch = base.FreezeRoute._switch
    _frozen = base.FreezeRoute._frozen
    _episodes = base.FreezeRoute._episodes
    _sign_in = base.FreezeRoute._sign_in
    _review = fixture.FreezeReview._review
    _confirm = fixture.FreezeReview._confirm
    _set = fixture.FreezeReview._set
    _connection = fixture.FreezeReview._connection
    _wait_for_blocker = fixture.FreezeReview._wait_for_blocker
    _http_wait = fixture.FreezeReview._http_wait

    def snapshot(self):
        return self.conn.execute('SELECT frozen,version,current_episode_id,thrown_by,reason,updated_at '
            'FROM spine.tenant_send_freeze WHERE tenant_id=%s', (base.T1,)).fetchone(), self._episodes()

    def clean(self, pool):
        with pool.connection() as conn:
            self.assertEqual(conn.info.transaction_status, psycopg.pq.TransactionStatus.IDLE)
            self.assertEqual(conn.info.backend_pid, self.backend)
            self.assertEqual(conn.execute("SELECT coalesce(current_setting('app.tenant_id',true),''), "
                "coalesce(current_setting('app.tenant_transaction',true),''), "
                "coalesce(current_setting('app.freeze_actor',true),''), "
                "coalesce(current_setting('app.freeze_reason',true),''), current_setting('statement_timeout')").fetchone(),
                ('', '', '', '', '11s'))
            self.assertEqual(conn.execute("SELECT count(*) FROM pg_locks WHERE pid=pg_backend_pid() "
                "AND locktype='advisory'").fetchone(), (0,))

    @contextmanager
    def pooled(self):
        def configure(conn):
            conn.execute('SET ROLE spine_app')
            conn.execute("SET statement_timeout='11s'")
        owner = console_api.locked_freeze_review
        backends = []
        @contextmanager
        def checked(conn, **kwargs):
            with conn.cursor() as cur: assert_tenant_transaction(cur, kwargs['tenant_id'])
            backends.append(conn.info.backend_pid)
            with owner(conn, **kwargs) as result: yield result
        with ConnectionPool(db_util.DSN, kwargs={'autocommit': True}, min_size=1, max_size=1,
                            timeout=.5, configure=configure) as pool:
            pool.wait(timeout=5)
            with pool.connection() as conn:
                self.backend = conn.info.backend_pid
                self.assertEqual(conn.execute('SELECT current_user,rolsuper,rolbypassrls FROM pg_roles '
                    'WHERE rolname=current_user').fetchone(), ('spine_app', False, False))
                tables = conn.execute('SELECT relname,relrowsecurity,relforcerowsecurity, '
                    'pg_get_userbyid(relowner)=current_user FROM pg_class WHERE oid=ANY(%s::regclass[]) ORDER BY relname',
                    (['spine.tenant_send_freeze', 'spine.send_freeze_episodes', 'spine.operators'],)).fetchall()
                self.assertEqual(len(tables), 3)
                self.assertTrue(all(row[1:] == (True, True, False) for row in tables), tables)
            with patch.object(db, '_connection', pool.connection), patch.object(console_api, 'locked_freeze_review', checked):
                yield pool
            self.assertTrue(backends)
            self.assertEqual(set(backends), {self.backend})
            self.clean(pool)
            observations.append({'method': self._testMethodName, 'backend': self.backend,
                'review_calls': len(backends), 'role': 'spine_app', 'nonowner_force_rls': [r[0] for r in tables],
                'no_superuser_or_bypass': True, 'idle_context_and_freeze_actor_empty': True,
                'advisory_locks_released': True, 'timeout_before_after': '11s'})

    def ready(self, act):
        self.assertEqual(self._sign_in().status_code, 200)
        if self._frozen() != (act == 'lift'): self._set(self.conn, act == 'lift', 'campus')
        return self._review(act)

    def send(self, review):
        with TestClient(app, cookies=dict(self.client.cookies), raise_server_exceptions=False) as client:
            return client.post('/api/console/send-posture/freeze' + ('/lift' if review['act'] == 'lift' else ''),
                json={'reason': review['proposal']['reason'], 'review_commitment': review['commitment']})

    def test_error_after_actual_switch_write_keeps_mapping_and_rolls_back(self):
        with self.pooled() as pool:
            for act in ('freeze', 'lift'):
                for kind, expected in (('sql', 500), ('domain', 409)):
                    with self.subTest(act=act, kind=kind):
                        review = self.ready(act)
                        before = self.snapshot()
                        original, owner = console_api.set_freeze, console_api.tenant_connection
                        seen, calls = [], []
                        guard = console_api._require_operator_in_transaction
                        def watched(conn, cookie):
                            calls.append(conn.info.transaction_status.name)
                            return guard(conn, cookie)
                        def fail(conn, **kwargs):
                            original(conn, **kwargs)
                            if kind == 'sql': conn.execute('SELECT fictional_unknown_freeze_function()')
                            raise ValueError('Fictional independent freeze refusal.')
                        @contextmanager
                        def observed(tenant):
                            try:
                                with owner(tenant) as conn: yield conn
                            except psycopg.Error as exc:
                                seen.append(exc.sqlstate)
                                raise
                        with patch.object(console_api, 'set_freeze', side_effect=fail), \
                             patch.object(console_api, 'tenant_connection', observed), \
                             patch.object(console_api, '_require_operator_in_transaction', side_effect=watched):
                            response = self.send(review)
                        self.assertEqual(response.status_code, expected, response.text)
                        self.assertEqual(seen, ['42883'] if kind == 'sql' else [])
                        self.assertEqual(calls, ['INTRANS'])
                        self.assertEqual(self.snapshot(), before)
                        self.clean(pool)
                        response = self._confirm(review)
                        self.assertEqual(response.status_code, 200, response.text)
                        self.assertEqual(len(self._episodes()), len(before[1]) + 1)
                        observations.append({'probe': 'after-switch-write', 'act': act, 'kind': kind,
                            'http': expected, 'sqlstate': seen, 'guard_states': calls,
                            'row_episodes_unchanged': True, 'recovery_http': 200})

    def test_changed_switch_wait_refuses_expired_or_disabled_before_details(self):
        with self.pooled() as pool:
            for act in ('freeze', 'lift'):
                for mode in ('expired', 'disabled'):
                    for prepare in (False, True):
                        with self.subTest(act=act, mode=mode, prepare=prepare):
                            review = self.ready(act)
                            actor = review['actor']['operator_id']
                            try:
                                with self._connection() as blocker:
                                    blocker.execute('BEGIN')
                                    self._set(blocker, act == 'freeze', 'campus')
                                    if mode == 'disabled':
                                        blocker.execute('UPDATE spine.operators SET active=false WHERE operator_id=%s', (actor,))
                                    response = self._http_wait(review, blocker, expires=mode == 'expired', prepare=prepare)
                                self.assertEqual(response.status_code, 401, response.text)
                                self.assertEqual(response.json(), {'detail': session._UNWITNESSED.detail})
                                self.assertNotIn('Fictional concurrency exercise.', response.text)
                                self.assertNotIn('fictional-fixture', response.text)
                                self.assertEqual(self._frozen(), act == 'freeze')
                                self.assertEqual(self._episodes()[-1][1], 'fictional-fixture')
                                self.clean(pool)
                                observations.append({'probe': 'changed-switch-after-real-wait', 'act': act,
                                    'mode': mode, 'prepare': prepare, 'http': 401, 'standing_owner_reason_not_exposed': True})
                            finally:
                                self.conn.execute('UPDATE spine.operators SET active=true WHERE operator_id=%s', (actor,))

    def test_unknown_integrity_at_commit_remains_error_and_recovers(self):
        with self.pooled() as pool:
            for act in ('freeze', 'lift'):
                review = self.ready(act)
                before = self.snapshot()
                self.conn.execute("CREATE OR REPLACE FUNCTION pg_temp.independent_freeze_deferred() RETURNS trigger "
                    "LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'Fictional independent duplicate' USING "
                    "ERRCODE='23505',CONSTRAINT='fictional_freeze_unique'; END $$")
                self.conn.execute('CREATE CONSTRAINT TRIGGER independent_freeze_deferred AFTER INSERT '
                    'ON spine.send_freeze_episodes DEFERRABLE INITIALLY DEFERRED FOR EACH ROW '
                    'EXECUTE FUNCTION pg_temp.independent_freeze_deferred()')
                owner = console_api.tenant_connection
                completed, seen = [], []
                @contextmanager
                def observed(tenant):
                    try:
                        with owner(tenant) as conn:
                            yield conn
                            completed.append(True)
                    except psycopg.Error as exc:
                        seen.append((exc.sqlstate, exc.diag.constraint_name))
                        raise
                try:
                    with patch.object(console_api, 'tenant_connection', observed): response = self.send(review)
                    self.assertEqual(response.status_code, 500, response.text)
                    self.assertEqual(completed, [True])
                    self.assertEqual(seen, [('23505', 'fictional_freeze_unique')])
                    self.assertEqual(self.snapshot(), before)
                    self.clean(pool)
                finally:
                    self.conn.execute('DROP TRIGGER independent_freeze_deferred ON spine.send_freeze_episodes')
                self.assertEqual(self._confirm(review).status_code, 200)
                self.assertEqual(len(self._episodes()), len(before[1]) + 1)
                observations.append({'probe': 'unknown-integrity-at-commit', 'act': act, 'sqlstate_constraint': seen,
                    'http': 500, 'body_completed': True, 'row_episodes_unchanged': True, 'recovery_http': 200})

    def test_ordinary_prior_episode_method_passes_and_detects_replayed_receipt(self):
        ordinary = fixture.FreezeReview.test_same_transaction_prior_episodes_are_below_exact_receipt_boundary
        with self.pooled():
            recorded = console_api.recorded_episode
            measurements = []
            def observe(cur, **kwargs):
                out = recorded(cur, **kwargs)
                rows = cur.execute('SELECT episode_id,episode_seq,at FROM spine.send_freeze_episodes '
                    'WHERE tenant_id=%s AND scope=\'tenant\' ORDER BY episode_seq', (base.T1,)).fetchall()
                same_time = [r for r in rows if r[2].isoformat() == out['at']]
                self.assertEqual(len(same_time), 3)
                self.assertEqual(len([r for r in rows if r[1] > kwargs['before_seq']]), 1)
                measurements.append({'same_transaction_timestamp_episodes': len(same_time),
                    'episodes_above_boundary': 1, 'before_seq': kwargs['before_seq']})
                return out
            with patch.object(console_api, 'recorded_episode', side_effect=observe): ordinary(self)
            base.FreezeRoute.setUp(self)
            def replay(cur, **kwargs):
                out = recorded(cur, **kwargs)
                prior = cur.execute('SELECT episode_id FROM spine.send_freeze_episodes '
                    'WHERE tenant_id=%s AND scope=\'tenant\' AND episode_seq<=%s ORDER BY episode_seq DESC LIMIT 1',
                    (base.T1, kwargs['before_seq'])).fetchone()[0]
                return dict(out, episode_id=str(prior))
            with patch.object(console_api, 'recorded_episode', side_effect=replay):
                with self.assertRaisesRegex(AssertionError, 'unexpectedly found') as caught:
                    ordinary(self)
            observations.append({'probe': 'ordinary-prior-episode-test-fidelity', 'positive': measurements,
                'deliberate_receipt_replay_mutant': 'caught by ordinary assertNotIn',
                'caught_assertion': str(caught.exception), 'ordinary_method_executions': 2,
                'positive_executions': 1, 'deliberate_negative_control': 1})
