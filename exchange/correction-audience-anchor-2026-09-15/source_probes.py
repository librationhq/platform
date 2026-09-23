"""Pre-implementation witnesses over the frozen 38-source predecessor.

These tests document current representations, not the proposed origin cure.
No TestCase class is imported or inherited from another suite.
"""
from copy import deepcopy
import unittest

from packages.spine.tests import test_confession as fixture
from packages.spine.notify.compose import artifact_hash, compose_notice, record_approval
from packages.spine.notify.confession import mint_correction_audience
from packages.spine.notify.lifecycle import withdraw_from_approved_notice
from packages.spine.notify.token import snapshot_commitment
from packages.spine.protect import discharge_audience

T = fixture.T


class OriginRepresentation(unittest.TestCase):
    setUpClass = classmethod(fixture.Confession.setUpClass.__func__)
    tearDownClass = classmethod(fixture.Confession.tearDownClass.__func__)
    _n = 0
    _seed_member = fixture.Confession._seed_member
    _a_signed_notice = fixture.Confession._a_signed_notice
    _mint_counts = fixture.Confession._mint_counts

    def approval(self, notice):
        return self.conn.execute(
            'SELECT a.approval_id,a.artifact,a.rendering_hash FROM spine.notices n '
            'JOIN spine.approvals a ON a.tenant_id=n.tenant_id AND a.approval_id=n.approval_id '
            'WHERE n.tenant_id=%s AND n.notice_id=%s', (T, notice)).fetchone()

    def test_two_distinct_source_anchors_leave_equal_originless_snapshot_evidence(self):
        card, first, _, person = self._a_signed_notice()
        self.conn.execute('INSERT INTO spine.audiences(tenant_id,card_id,audience_idx) '
                          'VALUES(%s,%s,-7)', (T, card))
        second = compose_notice(self.conn, tenant_id=T, card_id=card, audience_idx=-7,
            owner_ref='fictional-operator', entities=['space-corr-1'])
        record_approval(self.conn, tenant_id=T, notice_id=second,
            approver_ref='fictional-operator', reason='The second guidance is approved.')
        self.assertNotEqual(self.approval(first)[0], self.approval(second)[0])
        self.assertEqual(self.approval(first)[1]['snapshot_id'], self.approval(second)[1]['snapshot_id'])
        snapshots = [mint_correction_audience(self.conn, tenant_id=T, card_id=card,
            corrected_notice_id=notice, harmed_recipients=[person]) for notice in (first, second)]
        evidence = [self.conn.execute(
            "SELECT to_jsonb(s)-'snapshot_id'-'created_at' FROM spine.impact_snapshots s "
            'WHERE tenant_id=%s AND snapshot_id=%s', (T, snapshot)).fetchone()[0]
            for snapshot in snapshots]
        self.assertEqual(evidence[0], evidence[1])
        self.assertEqual(snapshot_commitment(self.conn, tenant_id=T, snapshot_id=snapshots[0]),
                         snapshot_commitment(self.conn, tenant_id=T, snapshot_id=snapshots[1]))
        self.assertFalse(any('origin' in key or 'source_notice' in key for key in evidence[0]))

    def test_added_artifact_origin_is_not_bound_by_predecessor_hash(self):
        _, notice, _, _ = self._a_signed_notice()
        _, artifact, sealed_hash = self.approval(notice)
        extended = deepcopy(artifact)
        extended['artifact_format'] = 'notice-rendering-artifact/correction-origin-v1'
        extended['correction_origin'] = {'source_notice_id': notice, 'source_audience_idx': -7}
        self.assertEqual(artifact_hash(extended), bytes(sealed_hash))
        extended['correction_origin']['source_audience_idx'] = 99
        self.assertEqual(artifact_hash(extended), bytes(sealed_hash))

    def test_withdrawal_keeps_exact_approval_history_but_clears_current_pointer(self):
        card, notice, source_snapshot, person = self._a_signed_notice()
        approval, artifact, sealed_hash = self.approval(notice)
        captured = mint_correction_audience(self.conn, tenant_id=T, card_id=card,
            corrected_notice_id=notice, harmed_recipients=[person])
        result = withdraw_from_approved_notice(self.conn, tenant_id=T, notice_id=notice,
            actor_ref='fictional-operator', reason='Withdraw the mistaken guidance.')
        discharge_audience(self.conn, tenant_id=T, card_id=card, audience_idx=0,
            actor_ref='fictional-operator', reason='The original obligation is discharged.')
        self.assertEqual(result['superseded_approval_id'], str(approval))
        self.assertEqual(self.conn.execute('SELECT state,approval_id FROM spine.notices '
            'WHERE tenant_id=%s AND notice_id=%s', (T, notice)).fetchone(), ('withdrawn', None))
        retained = self.conn.execute('SELECT artifact,rendering_hash FROM spine.approvals '
            'WHERE tenant_id=%s AND approval_id=%s', (T, approval)).fetchone()
        self.assertEqual(retained, (artifact, sealed_hash))
        self.assertEqual(artifact['snapshot_id'], source_snapshot)
        self.assertEqual(artifact_hash(artifact), bytes(sealed_hash))
        payload = self.conn.execute("SELECT payload FROM spine.event_staging WHERE tenant_id=%s "
            "AND card_id=%s AND literal='notice.withdrawn' AND payload->>'notice_id'=%s",
            (T, card, notice)).fetchone()[0]
        self.assertEqual(payload['superseded_approval_id'], str(approval))
        self.assertEqual(payload['from_state'], 'approved')
        self.assertIsNotNone(self.conn.execute('SELECT snapshot_id FROM spine.impact_snapshots '
            'WHERE tenant_id=%s AND snapshot_id=%s', (T, captured)).fetchone())

    def test_c1a_after_withdrawal_refuses_without_guessing_historical_approval(self):
        card, notice, _, person = self._a_signed_notice()
        withdraw_from_approved_notice(self.conn, tenant_id=T, notice_id=notice,
            actor_ref='fictional-operator', reason='Withdraw the mistaken guidance.')
        before = self._mint_counts(card)
        with self.assertRaisesRegex(ValueError, 'no approved impact snapshot'):
            mint_correction_audience(self.conn, tenant_id=T, card_id=card,
                corrected_notice_id=notice, harmed_recipients=[person])
        self.assertEqual(self._mint_counts(card), before)
