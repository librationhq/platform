"""Independently conceived counterexamples; named candidate fixtures reused."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from threading import Event
import unittest
from unittest.mock import patch

import psycopg
from psycopg_pool import ConnectionPool
from fastapi.testclient import TestClient

from packages.spine.api import console_api, db, session
from packages.spine.api.app import app
from packages.spine.tests import db_util, test_console_holds as base, test_holds_review as fixtures
from packages.spine.tenancy import assert_tenant_transaction

observations = []
ACTS = [('audience_discharge', 'discharge_audience', 'unserved'),
        ('notice_resolve', 'resolve_notice', 'notice_active'),
        ('stale_resolve', 'resolve_stale_task', None)]

class IndependentHolds(unittest.TestCase):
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

    def clean(self, pool):
        with pool.connection() as conn:
            self.assertEqual(conn.info.transaction_status, psycopg.pq.TransactionStatus.IDLE)
            row = conn.execute("SELECT coalesce(current_setting('app.tenant_id',true),''), "
                "coalesce(current_setting('app.tenant_transaction',true),''), "
                "current_setting('statement_timeout'), current_user").fetchone()
            self.assertEqual(row, ('', '', '11s', 'spine_app'))
            self.assertEqual(conn.info.backend_pid, self.backend)

    @contextmanager
    def pooled(self):
        def configure(conn):
            conn.execute('SET ROLE spine_app')
            conn.execute("SET statement_timeout='11s'")
        with ConnectionPool(db_util.DSN, kwargs={'autocommit': True}, min_size=1,
                            max_size=1, timeout=.5, configure=configure) as pool:
            pool.wait(timeout=5)
            with pool.connection() as conn:
                self.backend = conn.info.backend_pid
                self.assertEqual(conn.execute('SELECT rolsuper,rolbypassrls FROM pg_roles '
                    'WHERE rolname=current_user').fetchone(), (False, False))
                roles = conn.execute("SELECT relname,relrowsecurity,relforcerowsecurity, "
                    "pg_get_userbyid(relowner)=current_user FROM pg_class "
                    "WHERE oid=ANY(%s::regclass[]) ORDER BY relname", ([
                        'spine.cards', 'spine.audiences', 'spine.notices',
                        'spine.escalation_tasks', 'spine.event_staging',
                        'spine.delivery_projections', 'spine.operators'],)).fetchall()
                self.assertEqual(len(roles), 7)
                self.assertTrue(all(row[1:] == (True, True, False) for row in roles), roles)
            with patch.object(db, '_connection', pool.connection):
                yield pool
            self.clean(pool)
            observations.append({'method': self._testMethodName, 'backend': self.backend,
                'role': 'spine_app', 'superuser': False, 'bypassrls': False,
                'forced_rls_nonowned_tables': [r[0] for r in roles],
                'idle_context_empty': True, 'timeout_before_after': '11s'})

    def untouched(self, act, card, target, before):
        self.assertEqual(self._state(act, card, target), before)
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.event_staging '
            'WHERE card_id=%s', (card,)).fetchone()[0], 0)
        if act == 'notice_resolve':
            self.assertEqual(self.conn.execute('SELECT state FROM spine.delivery_projections '
                'WHERE notice_id=%s', (target,)).fetchall(), [('queued',)])

    def test_sql_error_after_mutation_is_not_reauthenticated_or_masked(self):
        with self.pooled() as pool:
            for act, name, before in ACTS:
                with self.subTest(act=act):
                    card, target, path = self._fixture(act)
                    if act == 'notice_resolve': self._delivery(target)
                    review = self._review(path)
                    original = getattr(console_api, name)
                    guard = console_api._require_operator_in_transaction
                    owner = console_api.tenant_connection
                    calls, errors = [], []
                    def traced(conn, cookie):
                        calls.append(conn.info.transaction_status.name)
                        return guard(conn, cookie)
                    def failed(conn, **kwargs):
                        original(conn, **kwargs)
                        conn.execute('SELECT fictional_unknown_hold_function()')
                    @contextmanager
                    def observed(tenant):
                        try:
                            with owner(tenant) as conn: yield conn
                        except psycopg.Error as exc:
                            errors.append(exc.sqlstate)
                            raise
                    with patch.object(console_api, name, side_effect=failed), \
                         patch.object(console_api, '_require_operator_in_transaction', side_effect=traced), \
                         patch.object(console_api, 'tenant_connection', observed), \
                         TestClient(app, cookies=dict(self.client.cookies), raise_server_exceptions=False) as client:
                        response = client.post(path, json={'reason': review['proposal']['reason'],
                            'review_commitment': review['commitment']})
                    self.assertEqual(response.status_code, 500, response.text)
                    self.assertEqual(errors, ['42883'])
                    self.assertEqual(calls, ['INTRANS'])
                    self.untouched(act, card, target, before)
                    self.clean(pool)
                    self.assertEqual(self._final(path, review).status_code, 200)
                    observations.append({'probe': 'SQL-after-real-mutation', 'act': act,
                        'sqlstates': errors, 'guard_states': calls, 'http': 500,
                        'rollback_state_event_delivery': True, 'recovery_http': 200})

    def test_domain_refusal_after_mutation_rolls_back_before_second_guard(self):
        with self.pooled() as pool:
            for act, name, before in ACTS:
                with self.subTest(act=act):
                    card, target, path = self._fixture(act)
                    if act == 'notice_resolve': self._delivery(target)
                    review = self._review(path)
                    original = getattr(console_api, name)
                    guard = console_api._require_operator_in_transaction
                    calls = []
                    def traced(conn, cookie):
                        with conn.cursor() as cur: assert_tenant_transaction(cur, base.TENANT)
                        count = conn.execute('SELECT count(*) FROM spine.event_staging WHERE card_id=%s',
                                             (card,)).fetchone()[0]
                        calls.append((conn.info.transaction_status.name, count))
                        return guard(conn, cookie)
                    def failed(conn, **kwargs):
                        original(conn, **kwargs)
                        raise ValueError('Fictional independent domain refusal.')
                    with patch.object(console_api, name, side_effect=failed), \
                         patch.object(console_api, '_require_operator_in_transaction', side_effect=traced):
                        response = self._final(path, review)
                    self.assertEqual(response.status_code, 409, response.text)
                    self.assertEqual(calls, [('INTRANS', 0), ('INTRANS', 0)])
                    self.untouched(act, card, target, before)
                    self.clean(pool)
                    self.assertEqual(self._final(path, review).status_code, 200)
                    observations.append({'probe': 'domain-after-real-mutation', 'act': act,
                        'guard_states_and_staged_count': calls, 'http': 409,
                        'recovery_http': 200})

    def test_disabled_and_changed_target_after_real_wait_is_flat_401(self):
        with self.pooled() as pool:
            for act, _, _ in ACTS:
                for prepare in (False, True):
                    with self.subTest(act=act, prepare=prepare):
                        card, target, path = self._fixture(act)
                        review = self._review(path)
                        operator = review['actor']['operator_id']
                        try:
                            with self._connection() as blocker:
                                blocker.execute('BEGIN')
                                if act == 'audience_discharge':
                                    blocker.execute("UPDATE spine.audiences SET status='served' WHERE card_id=%s", (card,))
                                elif act == 'notice_resolve':
                                    blocker.execute("UPDATE spine.notices SET state='expired' WHERE notice_id=%s", (target,))
                                else:
                                    blocker.execute("UPDATE spine.escalation_tasks SET resolved_at=now(), "
                                        "resolved_by='fictional-seat',resolution_note='Earlier answer.' WHERE task_id=%s", (target,))
                                def disable():
                                    self.conn.execute('UPDATE spine.operators SET active=false WHERE operator_id=%s', (operator,))
                                response = self._http_wait(path, review, blocker, change=disable, prepare=prepare)
                            self.assertEqual(response.status_code, 401, response.text)
                            self.assertEqual(response.json(), {'detail': session._UNWITNESSED.detail})
                            self.assertNotIn(target, response.text)
                            self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE card_id=%s',
                                (card,)).fetchone()[0], 0)
                            self.clean(pool)
                            observations.append({'probe': 'disabled-plus-target-change-real-wait',
                                'act': act, 'prepare': prepare, 'http': 401, 'flat': True, 'events': 0})
                        finally:
                            self.conn.execute('UPDATE spine.operators SET active=true WHERE operator_id=%s', (operator,))

    def test_actual_statement_timeout_preserves_sqlstate_and_recovers(self):
        with self.pooled() as pool:
            card, target, path = self._fixture('notice_resolve')
            self._delivery(target)
            review = self._review(path)
            owner = console_api.tenant_connection
            opened, errors = [], []
            entered = Event()
            @contextmanager
            def timeout(tenant):
                try:
                    with owner(tenant) as conn:
                        conn.execute("SET LOCAL statement_timeout='350ms'")
                        opened.append(conn); entered.set()
                        yield conn
                except psycopg.Error as exc:
                    errors.append(exc.sqlstate)
                    raise
            def send():
                with TestClient(app, cookies=dict(self.client.cookies), raise_server_exceptions=False) as client:
                    return client.post(path, json={'reason': review['proposal']['reason'],
                        'review_commitment': review['commitment']})
            with self._connection() as blocker:
                blocker.execute('BEGIN')
                blocker.execute('SELECT 1 FROM spine.notices WHERE notice_id=%s FOR UPDATE', (target,))
                with patch.object(console_api, 'tenant_connection', timeout), ThreadPoolExecutor(max_workers=1) as thread:
                    future = thread.submit(send)
                    try:
                        self.assertTrue(entered.wait(3))
                        self._wait_for_blocker(opened[0], blocker)
                        response = future.result(timeout=3)
                    finally:
                        blocker.rollback()
            self.assertEqual(response.status_code, 500, response.text)
            self.assertEqual(errors, ['57014'])
            self.untouched('notice_resolve', card, target, 'notice_active')
            self.clean(pool)
            self.assertEqual(self._final(path, review).status_code, 200)
            observations.append({'probe': 'actual-postgresql-statement-timeout', 'sqlstate': errors,
                'http': 500, 'real_blocker_observed': True, 'timeout_restored': '11s', 'recovery_http': 200})

    def test_unfamiliar_integrity_error_at_commit_keeps_existing_409_mapping(self):
        with self.pooled() as pool:
            card, target, path = self._fixture('notice_resolve')
            self._delivery(target)
            review = self._review(path)
            self.conn.execute("CREATE FUNCTION pg_temp.independent_hold_unique() RETURNS trigger "
                "LANGUAGE plpgsql AS $$ BEGIN IF NEW.literal='notice.resolved' THEN "
                "RAISE EXCEPTION 'fictional independent duplicate' USING ERRCODE='23505', "
                "CONSTRAINT='fictional_hold_unique'; END IF; RETURN NEW; END $$")
            self.conn.execute('CREATE CONSTRAINT TRIGGER independent_hold_unique AFTER INSERT '
                'ON spine.event_staging DEFERRABLE INITIALLY DEFERRED FOR EACH ROW '
                'EXECUTE FUNCTION pg_temp.independent_hold_unique()')
            owner = console_api.tenant_connection
            errors = []
            @contextmanager
            def observe(tenant):
                try:
                    with owner(tenant) as conn: yield conn
                except psycopg.Error as exc:
                    errors.append((exc.sqlstate, exc.diag.constraint_name))
                    raise
            try:
                with patch.object(console_api, 'tenant_connection', observe):
                    response = self._final(path, review)
                self.assertEqual(response.status_code, 409, response.text)
                self.assertEqual(errors, [('23505', 'fictional_hold_unique')])
                self.untouched('notice_resolve', card, target, 'notice_active')
                self.clean(pool)
            finally:
                self.conn.execute('DROP TRIGGER independent_hold_unique ON spine.event_staging')
            self.assertEqual(self._final(path, review).status_code, 200)
            observations.append({'probe': 'unfamiliar-integrity-at-commit', 'sqlstate_constraint': errors,
                'http': 409, 'rollback_state_event_delivery': True, 'recovery_http': 200})
