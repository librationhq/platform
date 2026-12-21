"""Real HTTP refusal at an approval's outer commit and an old RR snapshot.

The wrapper supplies a competing SQL writer or an enclosing transaction;
it calls the real approval, never substitutes a database error or a lock.
"""
import json
import unittest
from unittest.mock import patch

import psycopg

from packages.spine.api import console_api
from packages.spine.tests import db_util, test_lifecycle as lifecycle


class StoreHoldAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        lifecycle.initialize_lifecycle(cls)
        cls.addClassCleanup(cls.conn.close)
        from fastapi.testclient import TestClient
        app = cls.client.app
        cls.client.close()
        cls.client = TestClient(app, raise_server_exceptions=False)
        cls.addClassCleanup(cls.client.close)

    _drafted = lifecycle.Lifecycle._drafted
    _sign_in = lifecycle.Lifecycle._sign_in

    def _snapshot(self, card):
        return self.conn.execute(
            "SELECT (SELECT count(*) FROM spine.approvals WHERE card_id=%s),"
            "(SELECT count(*) FROM spine.event_staging WHERE card_id=%s "
            "AND literal='notice.approved'),"
            "(SELECT base FROM spine.cards WHERE card_id=%s),"
            "(SELECT state FROM spine.notices WHERE card_id=%s)",
            (card, card, card, card)).fetchone()

    def _exercise(self, *, serial):
        notice, card, _ = self._drafted('race1' if serial else 'race0', routed=True)
        self.assertEqual(self._sign_in().status_code, 200)
        digest = self.client.get(
            f'/api/console/cards/{card}/notices').json()['notices'][0]['rendering_hash']
        before = self._snapshot(card)
        # #636 requires `record_approval` to refuse non-READ COMMITTED
        # transactions at entry (matching `roles.require_active_non_shield_operator`),
        # so the `serial=True` old-RR-snapshot 40001 proof drives the sibling
        # real notice route `POST /api/console/notices/{notice}/withdraw`
        # (`withdraw_from_approved_notice` -> `lock_notice_parent` -> `spine.cards
        # FOR NO KEY UPDATE`) through the same `console_api._conn()` handler.
        target_attr = 'withdraw_from_approved_notice' if serial else 'record_approval'
        real_act = getattr(console_api, target_attr)
        observations = []
        calls = []

        def enclosing_act(conn, **kwargs):
            calls.append(kwargs['notice_id'])
            try:
                with conn.transaction():
                    if serial:
                        conn.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ')
                        conn.execute('SELECT protect FROM spine.cards WHERE card_id=%s',
                                     (card,)).fetchone()
                        # A separate real connection commits a relevant child
                        # change after the route's transaction took its snapshot.
                        self.conn.execute("UPDATE spine.audiences SET status='discharged',"
                                          "discharge_reason='fictional second writer',"
                                          "discharged_by='fixture-operator' WHERE card_id=%s",
                                          (card,))
                    result = real_act(conn, **kwargs)
                    if not serial:
                        self.assertIsNotNone(result)
                        self.assertEqual(conn.execute(
                            'SELECT count(*) FROM spine.approvals WHERE card_id=%s',
                            (card,)).fetchone()[0], before[0] + 1)
                        # The nested real approval has returned. Only the outer
                        # commit can reject this subsequent contradictory writer.
                        conn.execute("UPDATE spine.cards SET base='closed_not_campus' "
                                     'WHERE card_id=%s', (card,))
                    return result
            except psycopg.Error as exc:
                observations.append({'sqlstate': exc.sqlstate,
                                     'constraint': exc.diag.constraint_name})
                raise

        with patch.object(console_api, target_attr, enclosing_act):
            if serial:
                response = self.client.post(f'/api/console/notices/{notice}/withdraw',
                                            json={'reason': 'fictional private reason'})
            else:
                response = self.client.post(f'/api/console/notices/{notice}/approve',
                                            json={'reason': 'fictional private reason',
                                                  'rendering_hash': digest})
        after = self._snapshot(card)
        print('STORE_API', json.dumps({'serial': serial, 'status': response.status_code,
              'body': response.text, 'database_errors': observations,
              'before': before, 'after': after, 'calls': len(calls)}), flush=True)
        self.assertEqual(observations, [{'sqlstate': '40001' if serial else '23514',
                                        'constraint': None if serial else 'card_hold_consistency'}])
        self.assertEqual(after, before, 'the refused API act left approval/state/seal residue')
        self.assertEqual(len(calls), 1, 'an aborted act must not be blindly retried')
        self.assertEqual(response.status_code, 409, response.text)
        self.assertIn('current step', response.json()['detail'])
        self.assertNotIn('Nothing was written', response.json()['detail'])
        for secret in (card, notice, 'fictional private reason', 'CONTEXT', 'UPDATE spine'):
            self.assertNotIn(secret, response.text)

    def test_outer_commit_refuses_after_real_nested_approval_returned(self):
        self._exercise(serial=False)

    def test_real_old_snapshot_40001_is_a_safe_http_refusal_without_retry(self):
        self._exercise(serial=True)

    def _prefix_commit_then_refusal(self, *, serial):
        from fastapi import FastAPI
        from fastapi.testclient import TestClient

        notice, card, _ = self._drafted('apprv' if serial else 'guard', routed=True)
        before = self._snapshot(card)
        errors, calls = [], []
        app = FastAPI()

        @app.post('/boundary-witness')
        def boundary_witness():
            # A test-only HTTP entry to the REAL shared connection context.
            # This demonstrates its scope; it is not an organic confession race.
            with console_api._conn() as conn:
                calls.append('entered')
                conn.execute("INSERT INTO spine.event_staging (tenant_id,card_id,literal,payload) "
                             "VALUES (%s,%s,'notice.drafted',%s::jsonb)",
                             (db_util.TENANT, card, json.dumps({
                                 'fixture': 'durable prefix',
                                 '_actor': {'type': 'system_job', 'ref': 'store-fixture'}})))
                try:
                    with conn.transaction():
                        if serial:
                            conn.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ')
                            conn.execute('SELECT protect FROM spine.cards WHERE card_id=%s',
                                         (card,)).fetchone()
                            self.conn.execute("UPDATE spine.audiences SET status='discharged',"
                                              "discharge_reason='fictional second writer',"
                                              "discharged_by='fixture-operator' WHERE card_id=%s",
                                              (card,))
                            conn.execute('UPDATE spine.cards SET protect=protect WHERE card_id=%s',
                                         (card,))
                        else:
                            conn.execute("UPDATE spine.cards SET base='closed_not_campus' "
                                         'WHERE card_id=%s', (card,))
                except psycopg.Error as exc:
                    errors.append({'sqlstate': exc.sqlstate,
                                   'constraint': exc.diag.constraint_name})
                    raise
            return {'completed': True}

        with TestClient(app) as client:
            response = client.post('/boundary-witness')
        durable = self.conn.execute("SELECT count(*) FROM spine.event_staging WHERE card_id=%s "
                                    "AND payload->>'fixture'='durable prefix'", (card,)).fetchone()[0]
        print('STORE_API_PREFIX', json.dumps({'serial': serial, 'status': response.status_code,
              'body': response.text, 'database_errors': errors,
              'durable_earlier_rows': durable, 'before': before,
              'after': self._snapshot(card), 'calls': len(calls)}), flush=True)
        self.assertEqual(errors, [{'sqlstate': '40001' if serial else '23514',
                                   'constraint': None if serial else 'card_hold_consistency'}])
        self.assertEqual(durable, 1, 'the earlier real commit must remain')
        self.assertEqual(self._snapshot(card), before, 'the later step must roll back')
        self.assertEqual(len(calls), 1)
        self.assertEqual(response.status_code, 409)
        for secret in (card, notice, 'durable prefix', 'CONTEXT', 'UPDATE spine'):
            self.assertNotIn(secret, response.text)
        self.assertNotIn('Nothing was written', response.json()['detail'])
        self.assertIn('current step', response.json()['detail'])

    def test_named_hold_refusal_does_not_deny_an_earlier_real_commit(self):
        self._prefix_commit_then_refusal(serial=False)

    def test_serialization_refusal_does_not_deny_an_earlier_real_commit(self):
        self._prefix_commit_then_refusal(serial=True)
