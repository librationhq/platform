"""Three Holds acts keep owned tenant state, current sessions and atomic results."""
from contextlib import contextmanager
import unittest
from unittest.mock import patch

import psycopg
from fastapi.testclient import TestClient
from psycopg_pool import ConnectionPool

from packages.spine.api import console_api, db
from packages.spine.api.app import app
from packages.spine.tenancy import assert_tenant_transaction
from packages.spine.tests import db_util, test_console_holds as base
from packages.spine.tests import test_holds_review as fixtures

observations = []


class HoldsTransactions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        base.prepare_holds_fixture(cls)

    tearDownClass = classmethod(base.Holds.tearDownClass.__func__)
    _card = base.Holds._card
    _audience = base.Holds._audience
    _live_notice = base.Holds._live_notice
    _task = base.Holds._task
    _sign_in = base.Holds._sign_in
    _post = base.Holds._post
    _fixture = fixtures.HoldsReview._fixture
    _review = fixtures.HoldsReview._review
    _final = fixtures.HoldsReview._final
    _state = fixtures.HoldsReview._state
    _connection = fixtures.HoldsReview._connection
    _wait_for_blocker = fixtures.HoldsReview._wait_for_blocker
    _http_wait = fixtures.HoldsReview._http_wait
    _delivery = fixtures.HoldsReview._delivery

    def setUp(self):
        self._sign_in()

    @contextmanager
    def _pooled(self):
        def configure(conn):
            conn.execute('SET ROLE spine_app')

        original = console_api.locked_holds_review
        backends = []

        @contextmanager
        def checked(conn, **kwargs):
            backends.append(conn.info.backend_pid)
            with conn.cursor() as cur:
                assert_tenant_transaction(cur, kwargs['tenant_id'])
            with original(conn, **kwargs) as review:
                yield review

        with ConnectionPool(db_util.DSN, kwargs={'autocommit': True}, min_size=1,
                            max_size=1, timeout=0.5, configure=configure) as pool:
            pool.wait(timeout=5)
            with pool.connection() as conn:
                initial_timeout = conn.execute('SHOW statement_timeout').fetchone()
            with patch.object(db, '_connection', pool.connection), \
                    patch.object(console_api, 'locked_holds_review', checked):
                yield pool
            with pool.connection() as conn:
                self.assertEqual(conn.info.transaction_status, psycopg.pq.TransactionStatus.IDLE)
                self.assertEqual(conn.execute(
                    "SELECT coalesce(current_setting('app.tenant_id',true),''), "
                    "coalesce(current_setting('app.tenant_transaction',true),'')"
                ).fetchone(), ('', ''))
                self.assertEqual(conn.execute('SELECT current_user,rolsuper,rolbypassrls '
                    'FROM pg_roles WHERE rolname=current_user').fetchone(), ('spine_app', False, False))
                self.assertEqual(conn.execute('SHOW statement_timeout').fetchone(), initial_timeout)
                self.assertTrue(backends)
                self.assertEqual(set(backends), {conn.info.backend_pid})
            observations.append({'case': self.id(), 'review_calls': len(backends),
                                 'physical_backends': 1, 'idle_context_empty': True,
                                 'statement_timeout_before_and_after': initial_timeout[0]})

    def test_all_three_acts_use_one_owned_backend(self):
        with self._pooled():
            fixtures.HoldsReview.test_prepare_is_read_only_and_final_records_exact_result(self)

    def test_real_locks_expiry_disabled_and_valid_controls(self):
        with self._pooled():
            fixtures.HoldsReview.test_session_expiry_after_every_business_and_directory_lock(self)
            fixtures.HoldsReview.test_changed_actor_disabled_actor_and_valid_wait_control(self)
            fixtures.HoldsReview.test_changed_target_after_wait_does_not_mask_expired_session(self)

    def test_corrupt_result_rolls_back_all_three_acts(self):
        with self._pooled():
            fixtures.HoldsReview.test_result_mismatch_rolls_back_state_event_and_delivery_changes(self)

    def test_known_deferred_hold_refuses_then_recovery_commits(self):
        with self._pooled():
            card, target, path = self._fixture('audience_discharge')
            self._audience(card, idx=1)
            self._live_notice(card, idx=1)
            review = self._review(path)
            original = console_api.discharge_audience
            caught = []
            owner = console_api.tenant_connection

            def terminal_after_discharge(conn, **kwargs):
                result = original(conn, **kwargs)
                conn.execute("UPDATE spine.cards SET base='closed_not_campus' WHERE card_id=%s", (card,))
                return result

            @contextmanager
            def observe_commit(tenant):
                try:
                    with owner(tenant) as conn:
                        yield conn
                except psycopg.errors.CheckViolation as exc:
                    caught.append((exc.sqlstate, exc.diag.constraint_name))
                    raise

            with patch.object(console_api, 'discharge_audience', side_effect=terminal_after_discharge), \
                    patch.object(console_api, 'tenant_connection', observe_commit), \
                    TestClient(app, cookies=dict(self.client.cookies), raise_server_exceptions=False) as client:
                response = client.post(path, json={'reason': review['proposal']['reason'],
                    'review_commitment': review['commitment']})
            self.assertEqual(response.status_code, 409, response.text)
            self.assertEqual(caught, [('23514', 'card_hold_i5')])
            self.assertEqual(self.conn.execute('SELECT status FROM spine.audiences WHERE card_id=%s AND audience_idx=0', (card,)).fetchone()[0], 'unserved')
            self.assertEqual(self.conn.execute('SELECT base FROM spine.cards WHERE card_id=%s', (card,)).fetchone(), ('triaged',))
            self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE card_id=%s', (card,)).fetchone()[0], 0)
            response = self._final(path, review)
            self.assertEqual(response.status_code, 200, response.text)
            self.assertEqual(self.conn.execute('SELECT status FROM spine.audiences WHERE card_id=%s AND audience_idx=0', (card,)).fetchone()[0], 'discharged')
            self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE card_id=%s', (card,)).fetchone()[0], 1)
            observations.append({'case': 'actual-card-hold-deferred', 'caught': caught,
                'failure_http': 409, 'failure_events': 0, 'recovery_http': 200, 'recovery_events': 1})

    def test_unknown_sql_failure_at_commit_remains_error_then_recovery_commits(self):
        with self._pooled():
            card, target, path = self._fixture('audience_discharge')
            review = self._review(path)
            self.conn.execute("CREATE FUNCTION pg_temp.refuse_hold_commit() RETURNS trigger "
                "LANGUAGE plpgsql AS $$ BEGIN IF NEW.literal='protect.obligation_discharged' THEN "
                "IF current_setting('app.tenant_id',true) IS DISTINCT FROM NEW.tenant_id::text "
                "THEN RAISE EXCEPTION 'tenant context missing at commit'; END IF; "
                "RAISE EXCEPTION 'fictional unexpected commit fault' USING ERRCODE='XX000'; "
                "END IF; RETURN NEW; END $$")
            self.conn.execute('CREATE CONSTRAINT TRIGGER holds_commit_failure AFTER INSERT '
                'ON spine.event_staging DEFERRABLE INITIALLY DEFERRED FOR EACH ROW '
                'EXECUTE FUNCTION pg_temp.refuse_hold_commit()')
            caught = []
            owner = console_api.tenant_connection

            @contextmanager
            def observe_commit(tenant):
                try:
                    with owner(tenant) as conn:
                        yield conn
                except psycopg.errors.InternalError_ as exc:
                    caught.append(exc.sqlstate)
                    raise

            try:
                with patch.object(console_api, 'tenant_connection', observe_commit), \
                        TestClient(app, cookies=dict(self.client.cookies), raise_server_exceptions=False) as client:
                    response = client.post(path, json={'reason': review['proposal']['reason'],
                        'review_commitment': review['commitment']})
                self.assertEqual(response.status_code, 500, response.text)
                self.assertEqual(caught, ['XX000'])
                self.assertEqual(self._state('audience_discharge', card, target), 'unserved')
                self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE card_id=%s', (card,)).fetchone()[0], 0)
            finally:
                self.conn.execute('DROP TRIGGER holds_commit_failure ON spine.event_staging')
            response = self._final(path, review)
            self.assertEqual(response.status_code, 200, response.text)
            self.assertEqual(self._state('audience_discharge', card, target), 'discharged')
            self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE card_id=%s', (card,)).fetchone()[0], 1)
            observations.append({'case': 'unexpected-deferred-sql-fault', 'caught': caught,
                'failure_http': 500, 'failure_events': 0, 'recovery_http': 200, 'recovery_events': 1})
