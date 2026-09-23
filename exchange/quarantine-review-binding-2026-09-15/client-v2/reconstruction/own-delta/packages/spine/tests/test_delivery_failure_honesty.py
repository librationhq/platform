"""Actual failure writers and the public read: failure is not non-receipt."""
import json
import os
import unittest
import uuid

from packages.spine.console.notice_read import _classify
from packages.spine.notify.send import record_dlr, run_send
from packages.spine.tests import test_console_notices as notices_cases
from packages.spine.tests import test_send_worker as send_cases
from packages.spine.tests import test_suppression_causes as cause_cases


class Classification(unittest.TestCase):
    def test_failure_does_not_claim_non_receipt_or_a_read(self):
        self.assertEqual(_classify('failed'), ('presumed', False))
        self.assertEqual(_classify('endpoint_suppressed'), ('did_not_go', False))
        self.assertEqual(_classify('confirmed_read'), ('confirmed', True))
        for state in ('queued', 'sending', 'dispatched', 'gateway_accepted',
                      'carrier_delivered', 'outcome_ambiguous', 'future_state'):
            with self.subTest(state=state):
                self.assertEqual(_classify(state), ('presumed', False))


def public_rows(case, tenant, card):
    os.environ['SPINE_TENANT_ID'] = tenant
    response = case.client.get(f'/api/console/cards/{card}/notices')
    case.assertEqual(response.status_code, 200, response.text)
    body = response.json()
    for marker in ('PRIVATE-', '+15550149', 'private@example.edu',
                   '"recipient_ref":', '"member_ref":', '"endpoint":', '"receipt_ref":'):
        case.assertNotIn(marker, json.dumps(body))
    return [row for notice in body['notices'] for row in notice['deliveries']]


def assert_failed(case, row, count=1):
    case.assertEqual((row['state'], row['honesty'], row['claims_read'], row['count']),
                     ('failed', 'presumed', False, count))
    case.assertEqual(row['suppression_causes'], [])


class FailureRead(unittest.TestCase):
    setUpClass = classmethod(notices_cases.ConsoleNoticesTest.setUpClass.__func__)
    tearDownClass = classmethod(notices_cases.ConsoleNoticesTest.tearDownClass.__func__)
    _card = notices_cases.ConsoleNoticesTest._card
    _drafted = notices_cases.ConsoleNoticesTest._drafted
    _approved = notices_cases.ConsoleNoticesTest._approved
    _row = cause_cases.CauseProjection._row
    _stage = cause_cases.CauseProjection._stage

    def test_bare_legacy_failed_row_has_no_invented_fate(self):
        card, notice = self._approved()
        self._row(notice, state='failed', channel='email', detail='PRIVATE-DETAIL')
        assert_failed(self, public_rows(self, notices_cases.TENANT, card)[0])

    def test_actual_failure_and_complaint_callbacks_keep_the_same_honesty_ceiling(self):
        for channel, before, status in (
            ('sms', 'gateway_accepted', 'failed'),
            ('email', 'dispatched', 'failed'),
            ('email', 'gateway_accepted', 'failed'),
            ('email', 'dispatched', 'complaint'),
            ('email', 'gateway_accepted', 'complaint'),
            ('email', 'failed', 'complaint'),
            ('email', 'failed', 'failed'),
        ):
            with self.subTest(channel=channel, before=before, status=status):
                card, notice = self._approved()
                receipt = 'fictional-failure-' + uuid.uuid4().hex
                self._row(notice, state=before, channel=channel,
                          receipt=receipt, detail='PRIVATE-DETAIL')
                record_dlr(self.conn, tenant_id=notices_cases.TENANT,
                           provider_ref=receipt, status=status)
                assert_failed(self, public_rows(self, notices_cases.TENANT, card)[0])

    def test_mixed_statuses_keep_counts_and_suppression_evidence_separate(self):
        card, notice = self._approved()
        for _ in range(2):
            _, member = self._row(notice, state='failed', channel='email')
            self._stage(card, notice, member, 'opted_out', channel='email')
        _, member = self._row(notice, channel='sms')
        self._stage(card, notice, member, 'no_endpoint')
        self._row(notice, state='gateway_accepted', channel='sms')
        self._row(notice, state='confirmed_read', channel='in_app')
        rows = {(r['channel'], r['state']): r for r in public_rows(self, notices_cases.TENANT, card)}
        assert_failed(self, rows['email', 'failed'], 2)
        self.assertEqual(rows['sms', 'endpoint_suppressed']['suppression_causes'],
                         [{'cause': 'no_endpoint', 'count': 1}])
        self.assertEqual(rows['sms', 'endpoint_suppressed']['honesty'], 'did_not_go')
        self.assertEqual(rows['sms', 'gateway_accepted']['honesty'], 'presumed')
        self.assertFalse(rows['sms', 'gateway_accepted']['claims_read'])
        self.assertEqual(rows['in_app', 'confirmed_read']['honesty'], 'confirmed')
        self.assertTrue(rows['in_app', 'confirmed_read']['claims_read'])
        self.assertEqual(sum(r['count'] for r in rows.values()), 5)


class CleanRefusal(unittest.TestCase):
    setUpClass = classmethod(send_cases.SendWorker.setUpClass.__func__)
    tearDownClass = classmethod(send_cases.SendWorker.tearDownClass.__func__)
    setUp = send_cases.SendWorker.setUp
    _authorized = send_cases.SendWorker._authorized

    def test_actual_clean_provider_refusal_does_not_generalize_to_every_failure(self):
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        self.client = TestClient(app)
        card, _, outbox = self._authorized('ref')
        adapter = send_cases.FakeAdapter(refuse={'+155501001'})
        outcome = run_send(self.conn, tenant_id=send_cases.T1, outbox_id=outbox,
                           claimant='fictional-failure-classification', adapter=adapter)
        self.assertEqual((outcome['accepted'], outcome['failed']), (2, 1))
        rows = public_rows(self, send_cases.T1, card)
        failures = [r for r in rows if r['state'] == 'failed']
        self.assertEqual(len(failures), 1)
        assert_failed(self, failures[0])
