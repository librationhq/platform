"""Restore-reach review/close owns one tenant unit; closure asserts no delivery."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from threading import Event
import time
import unittest
from unittest.mock import patch

import psycopg
from psycopg_pool import ConnectionPool
from fastapi.testclient import TestClient

from packages.spine.api import console_api, db, session
from packages.spine.api.app import app
from packages.spine.tenancy import assert_tenant_transaction
from packages.spine.tests import db_util, test_console_escalations as base
from packages.spine.tests import test_restore_reach_review as reviewed

observations = []

class RestoreReachTransactions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        base.prepare_escalations_fixture(cls)

    tearDownClass = classmethod(base.Escalations.tearDownClass.__func__)
    setUp = reviewed.RestoreReachReview.setUp
    _notice = base.Escalations._notice
    _row = base.Escalations._row
    _a_task_on_the_seat = base.Escalations._a_task_on_the_seat
    _sign_in = base.Escalations._sign_in
    _task_row = base.Escalations._task_row
    _staged = base.Escalations._staged
    _task = reviewed.RestoreReachReview._task
    _review = reviewed.RestoreReachReview._review
    _close = reviewed.RestoreReachReview._close
    _unchanged = reviewed.RestoreReachReview._unchanged

    def _clean(self, pool, timeout, backend):
        with pool.connection() as conn:
            self.assertEqual(conn.info.transaction_status, psycopg.pq.TransactionStatus.IDLE)
            self.assertEqual(conn.info.backend_pid, backend)
            self.assertEqual(conn.execute("SELECT coalesce(current_setting('app.tenant_id',true),''), "
                "coalesce(current_setting('app.tenant_transaction',true),'')").fetchone(), ('', ''))
            self.assertEqual(conn.execute('SHOW statement_timeout').fetchone(), timeout)

    @contextmanager
    def _pooled(self):
        def configure(conn):
            conn.execute('SET ROLE spine_app')
            conn.execute("SET statement_timeout='11s'")
        reader, closer = console_api.read_restore_reach_review, console_api.resolve_restore_reach_task
        backends = []
        def check(conn, kwargs):
            with conn.cursor() as cur: assert_tenant_transaction(cur, kwargs['tenant_id'])
            backends.append(conn.info.backend_pid)
        def read(conn, **kwargs):
            check(conn, kwargs)
            return reader(conn, **kwargs)
        def close(conn, **kwargs):
            check(conn, kwargs)
            return closer(conn, **kwargs)
        with ConnectionPool(db_util.DSN, kwargs={'autocommit': True}, min_size=1,
                            max_size=1, timeout=.5, configure=configure) as pool:
            pool.wait(timeout=5)
            with pool.connection() as conn:
                backend = conn.info.backend_pid
                timeout = conn.execute('SHOW statement_timeout').fetchone()
                self.assertEqual(conn.execute('SELECT current_user,rolsuper,rolbypassrls '
                    'FROM pg_roles WHERE rolname=current_user').fetchone(), ('spine_app', False, False))
                tables = conn.execute('SELECT relname,relrowsecurity,relforcerowsecurity, '
                    'pg_get_userbyid(relowner)=current_user FROM pg_class WHERE oid=ANY(%s::regclass[]) ORDER BY relname',
                    (['spine.restore_reach_tasks', 'spine.notices', 'spine.operators', 'spine.event_staging'],)).fetchall()
                self.assertEqual(len(tables), 4)
                self.assertTrue(all(r[1:] == (True, True, False) for r in tables), tables)
            with patch.object(db, '_connection', pool.connection), \
                 patch.object(console_api, 'read_restore_reach_review', side_effect=read), \
                 patch.object(console_api, 'resolve_restore_reach_task', side_effect=close):
                yield pool, timeout, backend
            self.assertTrue(backends)
            self.assertEqual(set(backends), {backend})
            self._clean(pool, timeout, backend)
            observations.append({'case': self.id(), 'calls': len(backends), 'backend': backend,
                'role': 'spine_app', 'superuser': False, 'bypassrls': False,
                'force_rls_nonowner_tables': [r[0] for r in tables],
                'idle_context_empty': True, 'timeout_before_after': timeout[0]})

    def test_prepare_is_owned_readonly_and_close_records_exactly_once(self):
        with self._pooled():
            task = self._task()
            review = self._review(task, '  Reached by the fictional residence desk  ')
            self._unchanged(task)
            self.assertEqual(review['actor'], self.client.get('/api/console/session/whoami').json())
            result = self._close(task, review)
            self.assertEqual(result.status_code, 200, result.text)
            row = self._task_row(task)
            self.assertEqual(result.json(), {'task_id': task, 'notice_id': review['task']['notice_id'],
                'member_ref': review['task']['member_ref'], 'reason': review['task']['reason'],
                'high_need': review['task']['high_need'], 'resolved_by': review['actor']['handle'],
                'resolved_at': row[0].isoformat()})
            self.assertEqual(row[1:], (review['actor']['handle'], review['reason']))
            self.assertEqual(self._staged(task), [{'task_id': task, 'notice_id': review['task']['notice_id'],
                'member_ref': review['task']['member_ref'], 'opened_reason': review['task']['reason'],
                'high_need': review['task']['high_need'], 'resolved_by': review['actor']['handle'],
                'resolved_reason': review['reason'], '_actor': {'type': 'human', 'ref': review['actor']['handle']}}])
            self.assertEqual(self._close(task, review).status_code, 409)
            self.assertEqual(len(self._staged(task)), 1)

    def _wait(self, task, review, blocker, *, expires=False, prepare=False, expected_query=None):
        opened, entered, clock = [], Event(), [time.time()]
        owner, verify = console_api.tenant_connection, session._verify_token
        @contextmanager
        def connection(tenant):
            with owner(tenant) as conn:
                conn.execute("SET LOCAL statement_timeout='6000ms'")
                opened.append(conn); entered.set()
                yield conn
        def controlled(token):
            with patch.object(session.time, 'time', return_value=clock[0]): return verify(token)
        def send():
            with TestClient(app, cookies=dict(self.client.cookies), raise_server_exceptions=False) as client:
                body = {'reason': review['reason']}
                if not prepare: body['review_commitment'] = review['commitment']
                return client.post(f'/api/console/escalations/{task}/resolve' + ('-review' if prepare else ''), json=body)
        with patch.object(console_api, 'tenant_connection', connection), \
             patch.object(session, '_verify_token', side_effect=controlled), ThreadPoolExecutor(max_workers=1) as thread:
            future = thread.submit(send)
            try:
                self.assertTrue(entered.wait(4))
                deadline = time.monotonic() + 4
                while time.monotonic() < deadline:
                    if blocker.info.backend_pid in self.conn.execute('SELECT pg_blocking_pids(%s)',
                        (opened[0].info.backend_pid,)).fetchone()[0]: break
                    time.sleep(.01)
                else: self.fail('Request did not reach the actual PostgreSQL lock wait')
                if expected_query is not None:
                    query = self.conn.execute('SELECT query FROM pg_stat_activity WHERE pid=%s',
                        (opened[0].info.backend_pid,)).fetchone()[0]
                    self.assertIn(expected_query, query)
                    observations.append({'case': self.id(), 'blocked_query': query,
                                         'expires_after_wait': expires})
                if expires: clock[0] += session.SESSION_TTL_SECONDS + 1
            finally: blocker.commit()
            return future.result(timeout=8)

    def test_expiry_after_all_four_dependency_locks_in_both_phases(self):
        with self._pooled() as (pool, timeout, backend):
            for prepare in (False, True):
                for table, key, source in [('notices','notice_id','task'),
                        ('restore_reach_tasks','task_id','task'),('operators','operator_id','actor'),
                        ('tenants','tenant_id','actor')]:
                    with self.subTest(prepare=prepare, table=table):
                        task = self._task(); review = self._review(task)
                        value = task if key == 'task_id' else review[source][key]
                        with psycopg.connect(db_util.DSN, autocommit=True) as blocker:
                            blocker.execute('BEGIN')
                            blocker.execute(f'SELECT 1 FROM spine.{table} WHERE {key}=%s FOR UPDATE', (value,))
                            response = self._wait(task, review, blocker, expires=True, prepare=prepare)
                        self.assertEqual(response.status_code, 401, response.text)
                        self.assertEqual(response.json(), {'detail': session._UNWITNESSED.detail})
                        self._unchanged(task)
                        self._clean(pool, timeout, backend)

    def test_real_wait_current_actor_and_changed_target_refusal_precedence(self):
        with self._pooled() as (pool, timeout, backend):
            for prepare in (False, True):
                for mode, expected in [('valid',200),('disabled',401),('renamed',409),
                        ('closed',409),('closed_expired',401),('closed_disabled',401)]:
                    with self.subTest(prepare=prepare, mode=mode):
                        self._sign_in(); task = self._task(); review = self._review(task)
                        actor = review['actor']
                        try:
                            with psycopg.connect(db_util.DSN, autocommit=True) as blocker:
                                blocker.execute("SELECT set_config('app.tenant_id',%s,false)", (base.T1,))
                                blocker.execute('BEGIN')
                                if mode.startswith('closed'):
                                    from packages.spine.notify.restore_reach import resolve_restore_reach_task
                                    resolve_restore_reach_task(blocker, tenant_id=base.T1, task_id=task,
                                        resolver_ref='fictional-earlier-seat', reason='Fictional earlier closure.')
                                else:
                                    blocker.execute('SELECT 1 FROM spine.restore_reach_tasks WHERE task_id=%s FOR UPDATE', (task,))
                                if 'disabled' in mode:
                                    blocker.execute('UPDATE spine.operators SET active=false WHERE operator_id=%s', (actor['operator_id'],))
                                elif mode == 'renamed':
                                    blocker.execute("UPDATE spine.operators SET display_name='Fictional Changed Seat' WHERE operator_id=%s", (actor['operator_id'],))
                                response = self._wait(task, review, blocker, expires=mode == 'closed_expired', prepare=prepare)
                            self.assertEqual(response.status_code, expected, response.text)
                            if expected == 401:
                                self.assertEqual(response.json(), {'detail': session._UNWITNESSED.detail})
                                self.assertNotIn('fictional-earlier-seat', response.text)
                                self.assertNotIn(task, response.text)
                            if mode.startswith('closed'):
                                self.assertEqual(self._task_row(task)[1:], ('fictional-earlier-seat', 'Fictional earlier closure.'))
                                self.assertEqual(len(self._staged(task)), 1)
                            elif mode != 'valid' or prepare: self._unchanged(task)
                            else: self.assertEqual(len(self._staged(task)), 1)
                            self._clean(pool, timeout, backend)
                            observations.append({'case': 'actual-wait', 'prepare': prepare, 'mode': mode, 'http': expected})
                        finally:
                            self.conn.execute('UPDATE spine.operators SET active=true,display_name=%s WHERE operator_id=%s',
                                (actor['display_name'], actor['operator_id']))

    def test_late_result_and_unknown_sql_failure_roll_back_then_recover(self):
        with self._pooled() as (pool, timeout, backend):
            for kind in ('result', 'sql'):
                task = self._task(); review = self._review(task)
                original = console_api.resolve_restore_reach_task
                def failed(conn, **kwargs):
                    original(conn, **kwargs)
                    if kind == 'sql': conn.execute('SELECT fictional_restore_reach_unknown_function()')
                    raise RuntimeError('Fictional late result failure.')
                with patch.object(console_api, 'resolve_restore_reach_task', side_effect=failed), \
                     TestClient(app, cookies=dict(self.client.cookies), raise_server_exceptions=False) as client:
                    response = client.post(f'/api/console/escalations/{task}/resolve', json={
                        'reason': review['reason'], 'review_commitment': review['commitment']})
                self.assertEqual(response.status_code, 500, response.text)
                self._unchanged(task); self._clean(pool, timeout, backend)
                self.assertEqual(self._close(task, review).status_code, 200)
                self.assertEqual(self._close(task, review).status_code, 409)
                self.assertEqual(len(self._staged(task)), 1)
                observations.append({'case': 'late-' + kind, 'failure_http': 500, 'recovery_http': 200, 'recovery_events': 1})

    def test_actual_deferred_commit_errors_keep_status_and_recover_once(self):
        with self._pooled() as (pool, timeout, backend):
            for sqlstate in ('P0001', '23514', 'XX000'):
                task = self._task(); review = self._review(task)
                self.conn.execute("CREATE OR REPLACE FUNCTION pg_temp.restore_reach_deferred_failure() RETURNS trigger "
                    "LANGUAGE plpgsql AS $$ BEGIN IF NEW.literal='restore_reach.resolved' THEN "
                    "IF current_setting('app.tenant_id',true) IS DISTINCT FROM NEW.tenant_id::text THEN "
                    "RAISE EXCEPTION 'tenant context missing at commit'; END IF; "
                    f"RAISE EXCEPTION 'Fictional deferred restore-reach fault' USING ERRCODE='{sqlstate}', "
                    "CONSTRAINT='fictional_restore_reach_deferred'; END IF; RETURN NEW; END $$")
                self.conn.execute('CREATE CONSTRAINT TRIGGER restore_reach_deferred_failure AFTER INSERT '
                    'ON spine.event_staging DEFERRABLE INITIALLY DEFERRED FOR EACH ROW '
                    'EXECUTE FUNCTION pg_temp.restore_reach_deferred_failure()')
                owner = console_api.tenant_connection
                caught, completed = [], []
                @contextmanager
                def observed(tenant):
                    try:
                        with owner(tenant) as conn:
                            yield conn
                            completed.append(True)
                    except psycopg.Error as exc:
                        caught.append((exc.sqlstate, exc.diag.constraint_name))
                        raise
                try:
                    with patch.object(console_api, 'tenant_connection', observed), \
                         TestClient(app, cookies=dict(self.client.cookies), raise_server_exceptions=False) as client:
                        response = client.post(f'/api/console/escalations/{task}/resolve', json={
                            'reason': review['reason'], 'review_commitment': review['commitment']})
                    self.assertEqual(response.status_code, 500, response.text)
                    self.assertEqual(caught, [(sqlstate, 'fictional_restore_reach_deferred')])
                    self.assertEqual(completed, [True])
                    self._unchanged(task); self._clean(pool, timeout, backend)
                finally:
                    self.conn.execute('DROP TRIGGER restore_reach_deferred_failure ON spine.event_staging')
                self.assertEqual(self._close(task, review).status_code, 200)
                self.assertEqual(self._close(task, review).status_code, 409)
                self.assertEqual(len(self._staged(task)), 1)
                observations.append({'case': 'deferred-error', 'caught': caught, 'body_completed_before_commit': True,
                    'failure_http': 500, 'recovery_http': 200, 'recovery_events': 1})


    def test_session_expiring_during_claim_insert_keeps_task_open_and_retryable(self):
        with self._pooled() as (pool, timeout, backend):
            for expires in (False, True):
                with self.subTest(expires=expires):
                    self._sign_in()
                    task = self._task()
                    review = self._review(task)
                    with psycopg.connect(db_util.DSN, autocommit=True) as blocker:
                        blocker.execute('BEGIN')
                        blocker.execute("SELECT literal FROM spine.event_literals "
                            "WHERE literal='restore_reach.resolved' FOR UPDATE")
                        response = self._wait(task, review, blocker, expires=expires,
                            expected_query='INSERT INTO spine.event_staging')
                    self._clean(pool, timeout, backend)
                    self.assertEqual(response.status_code, 401 if expires else 200, response.text)
                    if expires:
                        self.assertEqual(response.json(), {'detail': session._UNWITNESSED.detail})
                        self._unchanged(task)
                        self._sign_in()
                        renewed = self._review(task, review['reason'])
                        recovery = self._close(task, renewed)
                        self.assertEqual(recovery.status_code, 200, recovery.text)
                        self.assertEqual(self._close(task, renewed).status_code, 409)
                    self.assertEqual(self._task_row(task)[1:], (review['actor']['handle'], review['reason']))
                    self.assertEqual(len(self._staged(task)), 1)
                    self._clean(pool, timeout, backend)
