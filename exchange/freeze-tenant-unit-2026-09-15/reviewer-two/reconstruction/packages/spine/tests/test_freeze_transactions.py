"""Campus freeze/lift ownership, current authority and commit-time atomicity."""
from contextlib import contextmanager
import unittest
from unittest.mock import patch

import psycopg
from fastapi.testclient import TestClient
from psycopg_pool import ConnectionPool

from packages.spine.api import console_api, db
from packages.spine.api.app import app
from packages.spine.tenancy import assert_tenant_transaction
from packages.spine.tests import db_util, test_console_freeze as fixtures
from packages.spine.tests import test_freeze_review as reviewed

observations = []


class FreezeTransactions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        fixtures.prepare_freeze_fixture(cls)

    tearDownClass = classmethod(fixtures.FreezeRoute.tearDownClass.__func__)
    setUp = fixtures.FreezeRoute.setUp
    _switch = fixtures.FreezeRoute._switch
    _episodes = fixtures.FreezeRoute._episodes
    _frozen = fixtures.FreezeRoute._frozen
    _sign_in = fixtures.FreezeRoute._sign_in
    _review = reviewed.FreezeReview._review
    _confirm = reviewed.FreezeReview._confirm
    _set = reviewed.FreezeReview._set
    _connection = reviewed.FreezeReview._connection
    _wait_for_blocker = reviewed.FreezeReview._wait_for_blocker
    _http_wait = reviewed.FreezeReview._http_wait

    @contextmanager
    def _pooled(self):
        def configure(conn):
            conn.execute('SET ROLE spine_app')

        original = console_api.locked_freeze_review
        backends = []

        @contextmanager
        def checked(conn, **kwargs):
            with conn.cursor() as cur:
                assert_tenant_transaction(cur, kwargs['tenant_id'])
            backends.append(conn.info.backend_pid)
            with original(conn, **kwargs) as result:
                yield result

        with ConnectionPool(db_util.DSN, kwargs={'autocommit': True}, min_size=1,
                            max_size=1, timeout=0.5, configure=configure) as pool:
            pool.wait(timeout=5)
            with patch.object(db, '_connection', pool.connection), \
                    patch.object(console_api, 'locked_freeze_review', checked):
                yield pool
            with pool.connection() as conn:
                self.assertEqual(conn.info.transaction_status, psycopg.pq.TransactionStatus.IDLE)
                self.assertEqual(conn.execute(
                    "SELECT coalesce(current_setting('app.tenant_id',true),''), "
                    "coalesce(current_setting('app.tenant_transaction',true),'')"
                ).fetchone(), ('', ''))
                self.assertEqual(conn.execute('SELECT current_user,rolsuper,rolbypassrls '
                    'FROM pg_roles WHERE rolname=current_user').fetchone(), ('spine_app', False, False))
                self.assertTrue(backends)
                self.assertEqual(set(backends), {conn.info.backend_pid})
            observations.append({'case': self.id(), 'review_calls': len(backends),
                                 'physical_backends': 1, 'idle_context_empty': True})

    def test_both_reviewed_acts_use_one_owned_backend_and_exact_receipts(self):
        with self._pooled():
            reviewed.FreezeReview.test_both_reviews_read_only_and_exact_one_episode_receipt(self)

    def test_current_seat_disable_rename_and_valid_real_wait_control(self):
        with self._pooled():
            reviewed.FreezeReview.test_actor_disable_rename_and_valid_wait_control(self)

    def test_actual_deferred_commit_failures_roll_back_and_recover_both_acts(self):
        with self._pooled():
            self.assertEqual(self._sign_in().status_code, 200)
            for act in ('freeze', 'lift'):
                for sqlstate in ('P0001', '23514'):
                    with self.subTest(act=act, sqlstate=sqlstate):
                        desired_before = act == 'lift'
                        if self._frozen() != desired_before:
                            self._set(self.conn, desired_before, 'campus')
                        review = self._review(act, reason='Fictional deferred freeze check.')
                        before = self._episodes()
                        row_before = self.conn.execute(
                            'SELECT frozen,version,current_episode_id,thrown_by,reason,updated_at '
                            'FROM spine.tenant_send_freeze WHERE tenant_id=%s', (fixtures.T1,)).fetchone()
                        self.conn.execute(
                            "CREATE OR REPLACE FUNCTION pg_temp.refuse_freeze_commit() RETURNS trigger "
                            "LANGUAGE plpgsql AS $$ BEGIN "
                            "IF current_setting('app.tenant_id',true) IS DISTINCT FROM NEW.tenant_id::text "
                            "THEN RAISE EXCEPTION 'tenant context missing at commit'; END IF; "
                            "RAISE EXCEPTION 'Fictional deferred freeze failure.' USING "
                            f"ERRCODE='{sqlstate}', CONSTRAINT='fictional_freeze_deferred'; END $$")
                        self.conn.execute(
                            'CREATE CONSTRAINT TRIGGER freeze_transaction_commit_failure AFTER INSERT '
                            'ON spine.send_freeze_episodes DEFERRABLE INITIALLY DEFERRED FOR EACH ROW '
                            'EXECUTE FUNCTION pg_temp.refuse_freeze_commit()')
                        caught = []; body_completed = []
                        original = console_api.tenant_connection

                        @contextmanager
                        def observe_commit(tenant_id):
                            try:
                                with original(tenant_id) as conn:
                                    yield conn
                                    body_completed.append(True)
                            except psycopg.Error as exc:
                                caught.append((exc.sqlstate, exc.diag.constraint_name))
                                raise

                        try:
                            with patch.object(console_api, 'tenant_connection', observe_commit), \
                                    TestClient(app, cookies=dict(self.client.cookies), raise_server_exceptions=False) as client:
                                path = '/api/console/send-posture/freeze' + ('/lift' if act == 'lift' else '')
                                response = client.post(path, json={
                                    'reason': review['proposal']['reason'], 'review_commitment': review['commitment']})
                            self.assertEqual(body_completed, [True], 'failure must occur after the route body')
                            self.assertEqual(caught, [(sqlstate, 'fictional_freeze_deferred')])
                            self.assertEqual(response.status_code, 409 if sqlstate == 'P0001' else 500, response.text)
                            if sqlstate == 'P0001':
                                self.assertEqual(response.json(), {'detail': 'Fictional deferred freeze failure.'})
                            self.assertEqual(self._episodes(), before)
                            self.assertEqual(self.conn.execute(
                                'SELECT frozen,version,current_episode_id,thrown_by,reason,updated_at '
                                'FROM spine.tenant_send_freeze WHERE tenant_id=%s', (fixtures.T1,)).fetchone(), row_before)
                        finally:
                            self.conn.execute('DROP TRIGGER freeze_transaction_commit_failure ON spine.send_freeze_episodes')
                        recovery = self._confirm(review)
                        self.assertEqual(recovery.status_code, 200, recovery.text)
                        self.assertEqual(len(self._episodes()), len(before) + 1)
                        self.assertEqual(self._frozen(), act == 'freeze')
                        self.assertEqual(recovery.json()['episode']['action'], 'frozen' if act == 'freeze' else 'unfrozen')
                        observations.append({'case': 'actual-deferred-freeze', 'act': act,
                            'caught': caught, 'body_completed_before_failure': True,
                            'failure_http': response.status_code, 'failure_episodes': 0,
                            'switch_row_unchanged': True, 'recovery_http': recovery.status_code,
                            'recovery_episodes': 1})
