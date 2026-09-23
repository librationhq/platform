"""Independent real lock schedules; no performer or outcome replacement."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import os
from threading import Event
import time
from unittest.mock import patch

import psycopg
from fastapi.testclient import TestClient

from packages.spine.api import console_api, session
from packages.spine.api.app import app
from packages.spine.tests import db_util
from packages.spine.tests import test_restore_reach_transactions as maintained

observations = []


class IndependentRestoreReach(maintained.RestoreReachTransactions):
    def _observe_wait(self, task, review, blocker, *, expire=False,
                      rotate=False, prepare=False):
        entered = Event()
        opened, verifications = [], []
        clock = [time.time()]
        owner, verify = console_api.tenant_connection, session._verify_token

        @contextmanager
        def connection(tenant):
            with owner(tenant) as conn:
                conn.execute("SET LOCAL statement_timeout='6000ms'")
                opened.append(conn)
                entered.set()
                yield conn

        def controlled(token):
            with patch.object(session.time, 'time', return_value=clock[0]):
                actual = verify(token)
            verifications.append({'valid': actual is not None, 'clock': clock[0]})
            return actual

        def send():
            with TestClient(app, cookies=dict(self.client.cookies), raise_server_exceptions=False) as client:
                body = {'reason': review['reason']}
                if not prepare:
                    body['review_commitment'] = review['commitment']
                return client.post(f'/api/console/escalations/{task}/resolve' +
                                   ('-review' if prepare else ''), json=body)

        with patch.object(console_api, 'tenant_connection', connection), \
             patch.object(session, '_verify_token', side_effect=controlled), \
             ThreadPoolExecutor(max_workers=1) as thread:
            future = thread.submit(send)
            try:
                self.assertTrue(entered.wait(4))
                deadline = time.monotonic() + 4
                while time.monotonic() < deadline:
                    row = self.conn.execute('SELECT pg_blocking_pids(%s), query FROM pg_stat_activity WHERE pid=%s',
                                            (opened[0].info.backend_pid, opened[0].info.backend_pid)).fetchone()
                    if row and blocker.info.backend_pid in row[0]:
                        break
                    time.sleep(.01)
                else:
                    self.fail('No actual PostgreSQL blocking relationship observed')
                at_wait = list(verifications)
                if expire:
                    clock[0] += session.SESSION_TTL_SECONDS + 1
                if rotate:
                    os.environ['SPINE_SESSION_SECRET'] = 'fictional-reviewer-one-rotated-key'
            finally:
                blocker.commit()
            response = future.result(timeout=8)
        record = {'case': self.id(), 'prepare': prepare, 'expire': expire,
                  'rotate': rotate, 'blocked_query': row[1],
                  'verified_before_wait': at_wait, 'verified_total': verifications,
                  'response_status': response.status_code, 'response': response.text,
                  'task_id': task, 'task_row': self._task_row(task),
                  'staged': self._staged(task)}
        observations.append(record)
        return response, record

    def test_event_card_fk_wait_requires_current_session(self):
        with self._pooled() as (pool, timeout, backend):
            for expire in (False, True):
                with self.subTest(expire=expire):
                    self._sign_in()
                    task = self._task()
                    review = self._review(task)
                    card = self.conn.execute('SELECT card_id FROM spine.notices WHERE notice_id=%s',
                                             (review['task']['notice_id'],)).fetchone()[0]
                    with psycopg.connect(db_util.DSN, autocommit=True) as blocker:
                        blocker.execute('BEGIN')
                        blocker.execute('SELECT 1 FROM spine.cards WHERE card_id=%s FOR UPDATE', (card,))
                        response, record = self._observe_wait(task, review, blocker, expire=expire)
                    self.assertIn('INSERT INTO spine.event_staging', record['blocked_query'])
                    self.assertGreaterEqual(len(record['verified_before_wait']), 2)
                    self.assertTrue(all(v['valid'] for v in record['verified_before_wait']))
                    self._clean(pool, timeout, backend)
                    self.assertEqual(response.status_code, 401 if expire else 200, response.text)
                    if expire:
                        self._unchanged(task)
                    else:
                        self.assertEqual(len(self._staged(task)), 1)

    def test_key_rotation_hides_closed_target_after_real_wait_and_recovers(self):
        with self._pooled() as (pool, timeout, backend):
            for prepare in (False, True):
                with self.subTest(prepare=prepare):
                    os.environ['SPINE_SESSION_SECRET'] = 'test-session-secret'
                    self._sign_in()
                    task, untouched = self._task(), self._task()
                    review = self._review(task)
                    with psycopg.connect(db_util.DSN, autocommit=True) as blocker:
                        blocker.execute("SELECT set_config('app.tenant_id',%s,false)", (review['actor']['tenant_id'],))
                        blocker.execute('BEGIN')
                        from packages.spine.notify.restore_reach import resolve_restore_reach_task
                        resolve_restore_reach_task(blocker, tenant_id=review['actor']['tenant_id'], task_id=task,
                                                   resolver_ref='fictional-prior-operator', reason='Fictional prior claim.')
                        response, record = self._observe_wait(task, review, blocker, rotate=True, prepare=prepare)
                    self.assertEqual(response.status_code, 401, response.text)
                    self.assertEqual(response.json(), {'detail': session._UNWITNESSED.detail})
                    self.assertNotIn('fictional-prior-operator', response.text)
                    self.assertEqual(len(self._staged(task)), 1)
                    self._clean(pool, timeout, backend)
                    self._sign_in()
                    renewed = self._review(untouched, '  Fictional renewed claim.  ')
                    result = self._close(untouched, renewed)
                    self.assertEqual(result.status_code, 200, result.text)
                    self.assertEqual(self._staged(untouched)[0]['resolved_reason'], 'Fictional renewed claim.')
                    self.assertEqual(self._close(untouched, renewed).status_code, 409)

