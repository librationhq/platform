"""Quarantine re-entry and verified receipts in one owned tenant transaction."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import os
import time
import unittest
from unittest.mock import patch

import psycopg
from psycopg_pool import ConnectionPool
from fastapi.testclient import TestClient

from packages.spine.api import console_api, db, session
from packages.spine.api.app import app
from packages.spine.tenancy import assert_tenant_transaction
from packages.spine.tests import db_util, test_quarantine_review as fixture

observations = []


class QuarantineTransactions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ['SPINE_DATABASE_URL'] = db_util.DSN
        os.environ['SPINE_TENANT_ID'] = db_util.TENANT
        os.environ['SPINE_SESSION_SECRET'] = 'quarantine-review-fictional-secret'
        cls.client = TestClient(app, raise_server_exceptions=False)
        cls.conn = cls.connection()

    tearDownClass = classmethod(fixture.QuarantineReview.tearDownClass.__func__)
    connection = classmethod(fixture.QuarantineReview.connection.__func__)
    setUp = fixture.QuarantineReview.setUp
    signin = fixture.QuarantineReview.signin
    quarantine = fixture.QuarantineReview.quarantine
    prepare = fixture.QuarantineReview.prepare
    prepared = fixture.QuarantineReview.prepared
    final = fixture.QuarantineReview.final
    snapshot = fixture.QuarantineReview.snapshot
    wait_for_lock = fixture.QuarantineReview.wait_for_lock
    backlog = fixture.QuarantineReview.backlog

    @contextmanager
    def pooled(self):
        backends = []
        original = console_api.locked_quarantine_review

        def checked(conn, **kwargs):
            with conn.cursor() as cur:
                assert_tenant_transaction(cur, kwargs['tenant_id'])
            backends.append(conn.info.backend_pid)
            return original(conn, **kwargs)

        def configure(conn):
            conn.execute('SET ROLE spine_app')

        with ConnectionPool(db_util.DSN, kwargs={'autocommit': True}, min_size=1,
                            max_size=1, timeout=0.5, configure=configure) as pool:
            pool.wait(timeout=5)
            with patch.object(db, '_connection', pool.connection), \
                    patch.object(console_api, 'locked_quarantine_review', checked):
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
            observations.append(dict(case=self.id(), review_calls=len(backends),
                                     physical_backends=1, idle_context_empty=True))

    def test_preparation_and_verified_admission_use_one_owned_backend(self):
        with self.pooled():
            fixture.QuarantineReview.test_admitted_result_is_exact_and_private_receipt_is_not_returned(self)
            qid = self.quarantine()
            self.backlog()
            before = self.snapshot()
            review = self.prepared(qid)
            self.assertEqual(self.snapshot(), before)
            out = self.final(qid, review)
            self.assertEqual(out.status_code, 200, out.text)
            self.assertEqual(out.json()['actor'], review['actor'])

    def test_overflow_receipt_and_failed_drain_rollback_preserve_existing_contracts(self):
        with self.pooled():
            fixture.QuarantineReview.test_overflow_is_verified_without_inventing_reversal_event(self)
            self.setUp()
            fixture.QuarantineReview.test_failed_receipt_verification_rolls_back_a_measured_drain(self)

    def test_actual_waits_refuse_expired_disabled_and_allow_current_sessions(self):
        with self.pooled():
            fixture.QuarantineReview.test_actual_cookie_expiry_after_each_wait_rolls_back_all_work(self)
            for final in (False, True):
                for state in ('expired', 'disabled', 'valid'):
                    with self.subTest(final=final, state=state):
                        self.signin()
                        qid = self.quarantine()
                        review = self.prepared(qid)
                        before = self.snapshot()
                        with self.connection() as blocker, ThreadPoolExecutor(max_workers=1) as threads:
                            blocker.execute('BEGIN')
                            blocker.execute('SELECT quarantine_id FROM spine.staging_quarantine '
                                            'WHERE quarantine_id=%s FOR UPDATE', (qid,))
                            pending = threads.submit(self.final, qid, review) if final else threads.submit(self.prepare, qid)
                            self.wait_for_lock(blocker)
                            if state == 'disabled':
                                self.conn.execute('UPDATE spine.operators SET active=false WHERE operator_id=%s',
                                                  (review['actor']['operator_id'],))
                            try:
                                if state == 'expired':
                                    with patch.object(session.time, 'time', return_value=time.time() + 100000):
                                        blocker.commit()
                                        out = pending.result(6)
                                else:
                                    blocker.commit()
                                    out = pending.result(6)
                            finally:
                                if state == 'disabled':
                                    self.conn.execute('UPDATE spine.operators SET active=true WHERE operator_id=%s',
                                                      (review['actor']['operator_id'],))
                        self.assertEqual(out.status_code, 200 if state == 'valid' else 401, out.text)
                        if state != 'valid' or not final:
                            self.assertEqual(self.snapshot(), before)
                        observations.append(dict(case='actual-quarantine-row-wait', final=final,
                                                 session=state, http=out.status_code))

    def test_failed_receipt_sql_rolls_back_before_same_connection_authentication(self):
        with self.pooled():
            for expire in (False, True):
                with self.subTest(expire=expire):
                    self.signin()
                    qid = self.quarantine()
                    review = self.prepared(qid)
                    self.backlog()
                    before = self.snapshot()
                    clock = [time.time()]
                    verify = session._verify_token
                    auth = console_api._require_operator_in_transaction
                    failure = []
                    auth_status = []

                    def token(raw):
                        with patch.object(session.time, 'time', return_value=clock[0]):
                            return verify(raw)

                    def fail_receipt(cur, **kwargs):
                        cur.execute('SELECT count(*) FROM spine.reports')
                        self.assertGreaterEqual(cur.fetchone()[0], 2)
                        if expire:
                            clock[0] += session.SESSION_TTL_SECONDS + 1
                        try:
                            cur.execute('SELECT 1 / 0')
                        except psycopg.errors.DivisionByZero as exc:
                            failure.append(exc.sqlstate)
                            raise

                    def fresh(conn, raw):
                        if failure:
                            auth_status.append(conn.info.transaction_status.name)
                        return auth(conn, raw)

                    with patch.object(session, '_verify_token', side_effect=token), \
                            patch.object(console_api, '_require_operator_in_transaction', side_effect=fresh), \
                            patch.object(console_api, 'verified_quarantine_result', side_effect=fail_receipt):
                        out = self.final(qid, review)
                    self.assertEqual(failure, ['22012'])
                    self.assertEqual(auth_status, ['INTRANS'])
                    self.assertEqual(out.status_code, 401 if expire else 500, out.text)
                    self.assertEqual(self.snapshot(), before)
                    recovered = self.final(qid, review)
                    self.assertEqual(recovered.status_code, 200, recovered.text)
                    observations.append(dict(case='receipt-sql-failure', sqlstate=failure,
                        expired=expire, fresh_auth_status=auth_status, http=out.status_code,
                        rollback=True, recovery_http=recovered.status_code))

    def test_unknown_deferred_commit_failure_keeps_reentry_retryable(self):
        with self.pooled():
            qid = self.quarantine()
            review = self.prepared(qid)
            self.backlog()
            before = self.snapshot()
            self.conn.execute("CREATE FUNCTION pg_temp.refuse_quarantine_commit() RETURNS trigger "
                "LANGUAGE plpgsql AS $$ BEGIN IF NEW.literal='quarantine.readmitted' THEN "
                "IF current_setting('app.tenant_id',true) IS DISTINCT FROM NEW.tenant_id::text "
                "THEN RAISE EXCEPTION 'tenant context missing at commit'; END IF; "
                "RAISE EXCEPTION 'fictional deferred quarantine refusal' USING "
                "ERRCODE='23514', CONSTRAINT='fictional_quarantine_deferred'; END IF; RETURN NEW; END $$")
            self.conn.execute('CREATE CONSTRAINT TRIGGER quarantine_commit_failure AFTER INSERT '
                'ON spine.event_staging DEFERRABLE INITIALLY DEFERRED FOR EACH ROW '
                'EXECUTE FUNCTION pg_temp.refuse_quarantine_commit()')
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
                with patch.object(console_api, 'tenant_connection', observe_commit):
                    out = self.final(qid, review)
                self.assertEqual(out.status_code, 500, out.text)
                self.assertEqual(caught, [('23514', 'fictional_quarantine_deferred')])
                self.assertEqual(self.snapshot(), before)
            finally:
                self.conn.execute('DROP TRIGGER quarantine_commit_failure ON spine.event_staging')
            out = self.final(qid, review)
            self.assertEqual(out.status_code, 200, out.text)
            self.assertEqual(self.conn.execute("SELECT count(*) FROM spine.event_staging "
                "WHERE literal='quarantine.readmitted'").fetchone()[0], 1)
            observations.append(dict(case='actual-deferred-quarantine', caught=caught,
                                     rollback=True, recovery_http=out.status_code))

    def test_owner_exit_refusal_rolls_back_and_preserves_existing_409_mapping(self):
        with self.pooled():
            qid = self.quarantine()
            review = self.prepared(qid)
            before = self.snapshot()
            original = console_api.authenticate_quarantine_result

            def corrupt_after_final_auth(review, key, reauthorize):
                original(review, key, reauthorize)
                # The callback closes over the action's actual connection.
                for cell in reauthorize.__closure__ or ():
                    conn = cell.cell_contents
                    if isinstance(conn, psycopg.Connection):
                        conn.execute("SELECT set_config('app.tenant_transaction','fictional-broken-owner',true)")
                        return
                self.fail('No owned action connection in its fresh-auth closure')

            with patch.object(console_api, 'authenticate_quarantine_result', side_effect=corrupt_after_final_auth):
                out = self.final(qid, review)
            self.assertEqual(out.status_code, 409, out.text)
            self.assertEqual(self.snapshot(), before)
            recovered = self.final(qid, review)
            self.assertEqual(recovered.status_code, 200, recovered.text)
            observations.append(dict(case='owner-exit-refusal', http=out.status_code,
                                     rollback=True, recovery_http=recovered.status_code))
