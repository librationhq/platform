"""The reviewed HTTP act must not expose claims hidden by the queue read."""
from concurrent.futures import ThreadPoolExecutor
import json
import time
import unittest
from unittest import mock

from packages.spine.tests import test_quarantine_review as fixture
from packages.spine.api import session


class QuarantineReviewPrivacy(unittest.TestCase):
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

    # Literal expected wire wording, independent of the implementation constant.
    refused = ('This review cannot be used for this re-admission. This attempt '
               'did not re-admit the report. Review it again before confirming.')
    malformed = (None, True, False, 5550137, -5550149.25,
                 ['hidden-claim@example.edu'], {'hidden': 'claim@example.edu'})

    def test_non_string_claims_have_uniform_safe_refusal_and_no_effect(self):
        for field, projected in (('source_channel', 'claimed_channel'),
                                 ('verification_tier', 'claimed_tier')):
            for value in self.malformed:
                with self.subTest(field=field, value_type=type(value).__name__):
                    qid = self.quarantine(payload={field: value})
                    rows = self.client.get('/api/console/quarantine').json()['quarantined']
                    row = next(row for row in rows if row['quarantine_id'] == qid)
                    self.assertIsNone(row[projected])
                    before = self.snapshot()
                    response = self.prepare(qid)
                    self.assertEqual(response.status_code, 409, response.text)
                    self.assertEqual(response.json(), {'detail': self.refused})
                    self.assertEqual(self.snapshot(), before)

    def test_hidden_type_change_between_review_and_final_stays_private(self):
        for field in ('source_channel', 'verification_tier'):
            for value in self.malformed:
                with self.subTest(field=field, value_type=type(value).__name__):
                    qid = self.quarantine()
                    review = self.prepared(qid)
                    self.conn.execute(
                        'UPDATE spine.staging_quarantine SET staging_row='
                        'jsonb_set(staging_row,%s,%s::jsonb) WHERE quarantine_id=%s',
                        ('{payload,' + field + '}', json.dumps(value), qid))
                    before = self.snapshot()
                    response = self.final(qid, review)
                    self.assertEqual(response.status_code, 409, response.text)
                    self.assertEqual(response.json(), {'detail': self.refused})
                    self.assertEqual(self.snapshot(), before)

    def test_visible_string_diagnostics_and_valid_input_remain_unchanged(self):
        for field, projected in (('source_channel', 'claimed_channel'),
                                 ('verification_tier', 'claimed_tier')):
            for value in ('fictional-unknown-claim', ''):
                with self.subTest(field=field, value=value):
                    qid = self.quarantine(payload={field: value})
                    rows = self.client.get('/api/console/quarantine').json()['quarantined']
                    row = next(row for row in rows if row['quarantine_id'] == qid)
                    self.assertEqual(row[projected], value)
                    before = self.snapshot()
                    response = self.prepare(qid)
                    self.assertEqual(response.status_code, 409, response.text)
                    self.assertEqual(response.json(), {'detail': f'unknown {field} {value!r}'})
                    self.assertEqual(self.snapshot(), before)
        qid = self.quarantine()
        result = self.final(qid, self.prepared(qid))
        self.assertEqual(result.status_code, 200, result.text)
        self.assertEqual(result.json()['disposition'], 'admitted')

    def test_other_private_validation_values_are_not_reflected(self):
        marker = 'private-input@example.edu'
        cases = [
            ('content_text', {'private': marker}, 'content_text must be a non-empty string'),
            ('provenance', [marker], 'provenance must be an object (§5.0)'),
            ('provenance', {'private': marker}, "provenance must carry {source, chain, time} — missing 'source' (§5.0)"),
            ('occurred_at', marker, 'occurred_at must be an ISO-8601 timestamp'),
            ('occurred_at', {'private': marker}, 'occurred_at must be a timestamp or None'),
        ]
        for field, value, expected in cases:
            with self.subTest(field=field, value_type=type(value).__name__):
                qid = self.quarantine(payload={field: value})
                displayed = self.client.get('/api/console/quarantine')
                self.assertNotIn(marker, displayed.text)
                before = self.snapshot()
                result = self.prepare(qid)
                self.assertEqual(result.status_code, 409, result.text)
                self.assertEqual(result.json(), {'detail': expected})
                self.assertNotIn(marker, result.text)
                self.assertEqual(self.snapshot(), before)
        qid = self.quarantine(source={'private': marker})
        before = self.snapshot()
        result = self.prepare(qid)
        self.assertEqual(result.status_code, 409, result.text)
        self.assertEqual(result.json(), {'detail': self.refused})
        self.assertEqual(self.snapshot(), before)

    def test_expired_row_wait_still_precedes_private_type_refusal(self):
        qid = self.quarantine(payload={'source_channel': 5550163})
        before = self.snapshot()
        with self.connection() as owner, ThreadPoolExecutor(max_workers=1) as pool:
            owner.execute('BEGIN')
            owner.execute('SELECT quarantine_id FROM spine.staging_quarantine '
                          'WHERE quarantine_id=%s FOR UPDATE', (qid,))
            pending = pool.submit(self.prepare, qid)
            self.wait_for_lock(owner)
            with mock.patch.object(session.time, 'time', return_value=time.time() + 100000):
                owner.commit()
                response = pending.result(6)
        self.assertEqual(response.status_code, 401, response.text)
        self.assertNotIn('5550163', response.text)
        self.assertEqual(self.snapshot(), before)
