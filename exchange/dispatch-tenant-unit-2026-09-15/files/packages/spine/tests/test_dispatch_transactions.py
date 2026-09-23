"""Assignment/page authority and atomicity on one real app-role backend."""
from contextlib import contextmanager
import unittest
from unittest.mock import patch

import psycopg
from fastapi.testclient import TestClient
from psycopg_pool import ConnectionPool

from packages.spine.api import console_api, db
from packages.spine.api.app import app
from packages.spine.tenancy import assert_tenant_transaction
from packages.spine.tests import db_util, test_console_dispatch as base
from packages.spine.tests import test_dispatch_review as fixtures

observations = []


class DispatchTransactions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        base.prepare_dispatch_fixture(cls)

    tearDownClass = classmethod(base.Dispatch.tearDownClass.__func__)
    _card = base.Dispatch._card
    _page = base.Dispatch._page
    _page_row = base.Dispatch._page_row
    _assignment_row = base.Dispatch._assignment_row
    _staged = base.Dispatch._staged
    _sign_in = fixtures.DispatchReview._sign_in
    _assignment = fixtures.DispatchReview._assignment
    _review = fixtures.DispatchReview._review
    _confirm = fixtures.DispatchReview._confirm
    _count = fixtures.DispatchReview._count

    @contextmanager
    def _pooled(self):
        def configure(conn):
            conn.execute('SET ROLE spine_app')

        original = console_api.locked_dispatch_review
        backends = []

        def checked(cur, **kwargs):
            assert_tenant_transaction(cur, kwargs['tenant_id'])
            backends.append(cur.connection.info.backend_pid)
            return original(cur, **kwargs)

        with ConnectionPool(db_util.DSN, kwargs={'autocommit': True}, min_size=1,
                            max_size=1, timeout=0.5, configure=configure) as pool:
            pool.wait(timeout=5)
            with patch.object(db, '_connection', pool.connection), \
                    patch.object(console_api, 'locked_dispatch_review', checked):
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

    def test_all_five_reviewed_acts_use_one_owned_backend(self):
        with self._pooled():
            fixtures.DispatchReview.test_roundtrip_five_acts_and_exact_actor_attribution(self)

    def test_actual_card_wait_rechecks_expiry_and_live_seat_on_same_backend(self):
        with self._pooled():
            fixtures.DispatchReview.test_real_card_lock_wait_expiry_refuses_and_valid_control_succeeds(self)

    def test_unknown_deferred_failure_rolls_back_and_next_assignment_commits(self):
        with self._pooled():
            self._sign_in()
            card = self._card()
            url = f'/api/console/cards/{card}/assign'
            review = self._review(url, {'assignee_ref': base.HANDLE, 'ack_minutes': 30})
            self.conn.execute("CREATE FUNCTION pg_temp.refuse_assignment_commit() RETURNS trigger "
                "LANGUAGE plpgsql AS $$ BEGIN IF NEW.literal='assign.assigned' THEN "
                "IF current_setting('app.tenant_id',true) IS DISTINCT FROM NEW.tenant_id::text "
                "THEN RAISE EXCEPTION 'tenant context missing at commit'; END IF; "
                "RAISE EXCEPTION 'fictional deferred assignment refusal' USING "
                "ERRCODE='23514', CONSTRAINT='fictional_assignment_deferred'; END IF; RETURN NEW; END $$")
            self.conn.execute('CREATE CONSTRAINT TRIGGER assignment_commit_failure AFTER INSERT '
                'ON spine.event_staging DEFERRABLE INITIALLY DEFERRED FOR EACH ROW '
                'EXECUTE FUNCTION pg_temp.refuse_assignment_commit()')
            caught = []
            original = console_api.tenant_connection

            @contextmanager
            def observe_commit(tenant):
                try:
                    with original(tenant) as conn:
                        yield conn
                except psycopg.errors.CheckViolation as exc:
                    caught.append((exc.sqlstate, exc.diag.constraint_name))
                    raise

            try:
                with patch.object(console_api, 'tenant_connection', observe_commit), \
                        TestClient(app, cookies=dict(self.client.cookies), raise_server_exceptions=False) as client:
                    result = client.post(url, json={**review['proposal'], 'review_commitment': review['commitment']})
                self.assertEqual(result.status_code, 500, result.text)
                self.assertEqual(caught, [('23514', 'fictional_assignment_deferred')])
                self.assertIsNone(self._assignment_row(card))
                self.assertEqual(self._count(card), 0)
            finally:
                self.conn.execute('DROP TRIGGER assignment_commit_failure ON spine.event_staging')
            result = self._confirm(url, review)
            self.assertEqual(result.status_code, 200, result.text)
            self.assertEqual(self._assignment_row(card)[1], 'assigned')
            self.assertEqual(self._count(card), 1)
            observations.append({'case': 'actual-deferred-assignment', 'caught': caught,
                                 'failure_http': 500, 'failure_assignment_events': 0,
                                 'recovery_http': 200, 'recovery_assignment_events': 1})
