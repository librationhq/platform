"""Independent reviewer probes; fictional test DB worker 24130 only."""
import hashlib
import json
import sys
import unittest
import uuid
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from unittest.mock import patch

sys.path.insert(0, '/Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform')
from packages.spine.tests.test_approval_review import ApprovalReview
from packages.spine.tests.test_approval_review import fixtures, compose
from packages.spine.notify.approval_review import read_approval_review


class IndependentApprovalReview(ApprovalReview):
    def test_independent_cross_tenant_review_is_flat(self):
        foreign = '00000000-0000-4000-8000-0000000000e3'
        self.conn.execute("INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                          "VALUES (%s,'reviewer-other','Reviewer Other College',true) "
                          "ON CONFLICT DO NOTHING", (foreign,))
        self.conn.execute("SELECT set_config('app.tenant_id',%s,false)", (foreign,))
        try:
            card = self.conn.execute("INSERT INTO spine.cards (tenant_id, base) "
                                     "VALUES (%s,'triaged') RETURNING card_id", (foreign,)).fetchone()[0]
            self.conn.execute('INSERT INTO spine.audiences (tenant_id, card_id, audience_idx) '
                              'VALUES (%s,%s,0)', (foreign, card))
            notice = self.conn.execute('INSERT INTO spine.notices (tenant_id, card_id, audience_idx, owner_ref) '
                                       "VALUES (%s,%s,0,'ops-lead') RETURNING notice_id",
                                       (foreign, card)).fetchone()[0]
        finally:
            self.conn.execute("SELECT set_config('app.tenant_id',%s,false)", (fixtures.T1,))
        self._sign_in()
        other = self.client.get(f'/api/console/notices/{notice}/approval-review')
        missing = self.client.get(f'/api/console/notices/{uuid.uuid4()}/approval-review')
        self.assertEqual(other.status_code, 404, other.text)
        self.assertEqual(other.json(), missing.json())

    def test_independent_mutable_terms_all_refuse(self):
        for column, value in [('owner_ref', 'dean-rivera'), ('urgency', 'critical'),
                              ('expiry', '2026-10-01T12:00:00+00:00'),
                              ('safety_adjacent', False), ('state', 'pending_approval')]:
            with self.subTest(column=column):
                card, notice = self._drafted()
                self._sign_in()
                review = self._review(notice)
                if column == 'safety_adjacent':
                    value = not review['safety_adjacent']
                # Fixed identifiers above, parameterized values.
                self.conn.execute('UPDATE spine.notices SET ' + column + '=%s '
                                  'WHERE tenant_id=%s AND notice_id=%s',
                                  (value, fixtures.T1, notice))
                response = self._approve(notice, review)
                self.assertEqual(response.status_code, 409, response.text)
                row = self.conn.execute('SELECT approval_id FROM spine.notices '
                                        'WHERE notice_id=%s', (notice,)).fetchone()
                self.assertEqual(row, (None,))

    def test_independent_proof_rederives_from_retained_rows(self):
        card, notice = self._drafted()
        self._sign_in()
        review = self._review(notice)
        self.assertEqual(self._approve(notice, review).status_code, 200)
        artifact, digest = self.conn.execute('SELECT artifact, snapshot_digest FROM '
                                             'spine.approvals WHERE card_id=%s',
                                             (card,)).fetchone()
        event = self.conn.execute("SELECT payload FROM spine.event_staging WHERE "
                                  "card_id=%s AND literal='notice.approved'",
                                  (card,)).fetchone()[0]
        self.assertNotIn('rendered_body', json.dumps(event))
        rederived = dict(event['review_terms'], artifact=artifact)
        self.assertEqual(rederived['snapshot_digest'], bytes(digest).hex())
        calculated = hashlib.sha256(json.dumps(rederived, sort_keys=True,
                                    separators=(',', ':'), ensure_ascii=True,
                                    allow_nan=False).encode()).hexdigest()
        self.assertEqual(calculated, review['commitment'])
        self.assertEqual(calculated, event['review_commitment'])

    def test_independent_two_approvals_have_one_permanent_winner(self):
        card, notice = self._drafted()
        self._sign_in()
        review = self._review(notice)
        entered, release = Event(), Event()
        real = compose.rendering_artifact

        def paused(connection, **kwargs):
            result = real(connection, **kwargs)
            entered.set()
            if not release.wait(8):
                raise RuntimeError('probe release missing')
            return result

        with self._connection() as first, self._connection() as second:
            with ThreadPoolExecutor(max_workers=2) as pool:
                with patch.object(compose, 'rendering_artifact', paused):
                    a = pool.submit(self._sign, first, notice, review)
                    try:
                        self.assertTrue(entered.wait(5))
                        b = pool.submit(self._sign, second, notice, review)
                        self._wait_for_blocker(second, first)
                    finally:
                        release.set()
                    a.result(timeout=5)
                    with self.assertRaises(ValueError):
                        b.result(timeout=5)
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.approvals '
                                          'WHERE card_id=%s', (card,)).fetchone()[0], 1)
        self.assertEqual(self.conn.execute("SELECT count(*) FROM spine.event_staging "
                                          "WHERE card_id=%s AND literal='notice.approved'",
                                          (card,)).fetchone()[0], 1)

    def test_independent_nested_rollback_removes_whole_approval(self):
        card, notice = self._drafted()
        self._sign_in()
        review = self._review(notice)
        with self.assertRaisesRegex(RuntimeError, 'outer failure'):
            with self.conn.transaction():
                self._sign(self.conn, notice, review)
                raise RuntimeError('outer failure')
        self._assert_unsigned(card, notice)

    def test_independent_instruction_writer_first_requires_review(self):
        card, notice = self._drafted()
        self._sign_in()
        review = self._review(notice)
        with self._connection() as writer, self._connection() as signer:
            with ThreadPoolExecutor(max_workers=1) as pool:
                with writer.transaction():
                    writer.execute('UPDATE spine.notices SET instruction=%s '
                                   'WHERE tenant_id=%s AND notice_id=%s',
                                   (fixtures.LINE, fixtures.T1, notice))
                    result = pool.submit(self._sign, signer, notice, review)
                    self._wait_for_blocker(signer, writer)
                with self.assertRaisesRegex(ValueError, 'Nothing was approved'):
                    result.result(timeout=5)
        self._assert_unsigned(card, notice)

    def test_independent_review_writes_no_business_rows(self):
        card, notice = self._drafted()
        self._sign_in()
        tables = ['cards', 'notices', 'approvals', 'audiences', 'impact_snapshots',
                  'event_staging']
        def counts():
            return [self.conn.execute('SELECT count(*) FROM spine.' + table).fetchone()[0]
                    for table in tables]
        before = counts()
        self._review(notice)
        self.assertEqual(counts(), before)
        public = self.client.get(f'/api/console/cards/{card}/notices').json()
        self.assertNotIn('sample_suppressed', json.dumps(public))
        self.assertNotIn('criteria_trace', json.dumps(public))


if __name__ == '__main__':
    # Deliberately one class: its inherited submitted tests plus our probes
    # share the one isolated DB setup/teardown instead of duplicating it.
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(IndependentApprovalReview)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    raise SystemExit(not result.wasSuccessful())
