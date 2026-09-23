"""Independent successor controls; fixture helpers reused, no broad suite inheritance."""
from concurrent.futures import ThreadPoolExecutor
import json
import time
import unittest
from unittest import mock

from packages.spine.api import console_api, session
from packages.spine.tests import test_quarantine_review as fixture


class PrivacySuccessor(unittest.TestCase):
    setUpClass = classmethod(fixture.QuarantineReview.setUpClass.__func__)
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
    generic = ('This review cannot be used for this re-admission. This attempt '
               'did not re-admit the report. Review it again before confirming.')

    def test_all_json_classes_and_omitted_claims_stop_before_reflective_validator(self):
        values = [None, True, False, 0, 5550101, -5550199.125, [], {},
                  [{'private': ['private-sentinel@example.edu', 5550147]}]]
        for field, public in [('source_channel', 'claimed_channel'),
                              ('verification_tier', 'claimed_tier')]:
            for value in values:
                with self.subTest(field=field, value=value):
                    qid = self.quarantine(payload={field: value})
                    projected = next(r for r in self.client.get('/api/console/quarantine').json()['quarantined']
                                     if r['quarantine_id'] == qid)
                    self.assertIsNone(projected[public])
                    before = self.snapshot()
                    with mock.patch('packages.spine.intake.damper._validate',
                                    side_effect=AssertionError('reflective validator must not execute')) as validate:
                        response = self.prepare(qid)
                    self.assertEqual(response.status_code, 409, response.text)
                    self.assertEqual(response.json(), {'detail': self.generic})
                    validate.assert_not_called()
                    self.assertEqual(self.snapshot(), before)
            qid = self.quarantine()
            self.conn.execute('UPDATE spine.staging_quarantine SET staging_row=jsonb_set('
                'staging_row,\'{payload}\',(staging_row->\'payload\')-%s) WHERE quarantine_id=%s', (field, qid))
            response = self.prepare(qid)
            self.assertEqual(response.status_code, 409, response.text)
            self.assertEqual(response.json(), {'detail': self.generic})

    def test_final_type_mutation_cannot_call_performer_or_drain_backlog(self):
        self.backlog()
        qid = self.quarantine()
        review = self.prepared(qid)
        self.conn.execute('UPDATE spine.staging_quarantine SET staging_row=jsonb_set('
            'jsonb_set(staging_row,\'{payload,source_channel}\',%s::jsonb),'
            '\'{payload,verification_tier}\',%s::jsonb) WHERE quarantine_id=%s',
            (json.dumps({'hidden': 'private-sentinel@example.edu'}), json.dumps([5550147]), qid))
        before = self.snapshot()
        with mock.patch.object(console_api, 'readmit_quarantined',
                               side_effect=AssertionError('performer must not execute')) as performer:
            response = self.final(qid, review)
        self.assertEqual(response.status_code, 409, response.text)
        self.assertEqual(response.json(), {'detail': self.generic})
        performer.assert_not_called()
        self.assertEqual(self.snapshot(), before)

    def test_source_shapes_and_visible_strings_keep_projection_boundary(self):
        for source in [False, 5550161, [], {'hidden': 'private-sentinel@example.edu'}]:
            with self.subTest(source=source):
                qid = self.quarantine(source=source)
                projected = next(r for r in self.client.get('/api/console/quarantine').json()['quarantined']
                                 if r['quarantine_id'] == qid)
                self.assertIsNone(projected['source'])
                before = self.snapshot()
                response = self.prepare(qid)
                self.assertEqual(response.status_code, 409, response.text)
                self.assertEqual(response.json(), {'detail': self.generic})
                self.assertEqual(self.snapshot(), before)
        for field, public in [('source_channel', 'claimed_channel'),
                              ('verification_tier', 'claimed_tier')]:
            for value in ['', '5550199', 'unknown-"fictional"-\u2003']:
                with self.subTest(field=field, value=value):
                    qid = self.quarantine(payload={field: value})
                    projected = next(r for r in self.client.get('/api/console/quarantine').json()['quarantined']
                                     if r['quarantine_id'] == qid)
                    self.assertEqual(projected[public], value)
                    before = self.snapshot()
                    response = self.prepare(qid)
                    self.assertEqual(response.status_code, 409, response.text)
                    self.assertEqual(response.json(), {'detail': f'unknown {field} {value!r}'})
                    self.assertEqual(self.snapshot(), before)

    def test_expired_final_after_real_row_wait_precedes_private_type_refusal(self):
        self.backlog()
        qid = self.quarantine()
        review = self.prepared(qid)
        self.conn.execute('UPDATE spine.staging_quarantine SET staging_row=jsonb_set('
            'staging_row,\'{payload,verification_tier}\',\'5550199\') WHERE quarantine_id=%s', (qid,))
        before = self.snapshot()
        with self.connection() as owner, ThreadPoolExecutor(max_workers=1) as pool:
            owner.execute('BEGIN')
            owner.execute('SELECT quarantine_id FROM spine.staging_quarantine WHERE quarantine_id=%s FOR UPDATE', (qid,))
            response = pool.submit(self.final, qid, review)
            self.wait_for_lock(owner)
            with mock.patch.object(session.time, 'time', return_value=time.time() + 100000):
                owner.commit()
                result = response.result(6)
        self.assertEqual(result.status_code, 401, result.text)
        self.assertNotIn('5550199', result.text)
        self.assertNotIn(self.generic, result.text)
        self.assertEqual(self.snapshot(), before)

    def test_valid_wire_and_post_effect_rollback_are_unchanged(self):
        qid = self.quarantine()
        review = self.prepared(qid, '\u00a0 Corrected fictional intake. \u3000')
        response = self.final(qid, review, review['proposal']['reason'])
        self.assertEqual(response.status_code, 200, response.text)
        result = response.json()
        self.assertEqual(set(result), {'format', 'quarantine_id', 'actor', 'reason', 'recorded_reason',
            'readmitted_by', 'readmitted_at', 'disposition', 'card_id', 'report_id'})
        self.assertEqual(result['actor'], review['actor'])
        self.assertEqual(result['reason'], review['proposal']['reason'])
        self.assertEqual(result['recorded_reason'], 'Corrected fictional intake.')
        self.assertEqual(result['quarantine_id'], qid)
        self.assertEqual(result['disposition'], 'admitted')
        self.setUp()
        self.backlog()
        qid = self.quarantine()
        review = self.prepared(qid)
        before = self.snapshot()
        verify = console_api.verified_quarantine_result
        observed = []
        def fail_after_actual_verification(cur, **kw):
            answer = verify(cur, **kw)
            cur.execute('SELECT count(*) FROM spine.reports')
            observed.append(cur.fetchone()[0])
            self.assertEqual(answer['quarantine_id'], qid)
            raise RuntimeError('fictional post-effect verification fault')
        with mock.patch.object(console_api, 'verified_quarantine_result', side_effect=fail_after_actual_verification):
            response = self.final(qid, review)
        self.assertEqual(observed, [2])
        self.assertEqual(response.status_code, 500, response.text)
        self.assertNotIn('fictional post-effect', response.text)
        self.assertEqual(self.snapshot(), before)
