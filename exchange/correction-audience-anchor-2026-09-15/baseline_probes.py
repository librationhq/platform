"""Small actual C1 failures/controls on the complete reviewed 38-source base.

Terminal/reopened rows below are explicit state fixtures, not a claim that the
missing reopen/proof performer exists. The original obligation is ended only
by the actual lifecycle primitive, never by fabricating a served/discharged row.
"""
import unittest
from packages.spine.tests import test_confession as fixtures
from packages.spine.notify.confession import mint_correction_audience, compose_and_approve_confession, authorize_confession_send
from packages.spine.notify.lifecycle import resolve_notice
from datetime import datetime, timedelta, timezone

T = fixtures.T

class ExistingAnchorContract(unittest.TestCase):
    setUpClass = classmethod(fixtures.Confession.setUpClass.__func__)
    tearDownClass = classmethod(fixtures.Confession.tearDownClass.__func__)
    _n = 0
    _seed_member = fixtures.Confession._seed_member
    _a_signed_notice = fixtures.Confession._a_signed_notice
    _sealed_correction = fixtures.Confession._sealed_correction
    _mint_counts = fixtures.Confession._mint_counts

    def ended(self):
        card, notice, signed_snapshot, member = self._a_signed_notice(bystanders=1)
        self.conn.execute("UPDATE spine.notices SET state='notice_active',expiry=now()+interval '1 day' WHERE notice_id=%s", (notice,))
        resolve_notice(self.conn, tenant_id=T, notice_id=notice,
                       actor_ref='fictional-operator', reason='The original notice has ended.')
        self.assertEqual(self.conn.execute('SELECT status FROM spine.audiences WHERE card_id=%s', (card,)).fetchall(), [('served',)])
        return card, notice, signed_snapshot, member

    def test_reopened_completed_protect_can_bind_correction_on_ended_original_anchor(self):
        """Intended compatibility assertion: predecessor errors card_hold_i1."""
        card, notice, _, member = self.ended()
        self.conn.execute("UPDATE spine.cards SET base='resolved',resolve='verified_resolved',protect='protect_complete' WHERE card_id=%s", (card,))
        self.conn.execute("UPDATE spine.cards SET base='reopened_for_correction',prior_terminal='resolved' WHERE card_id=%s", (card,))
        snapshot = mint_correction_audience(self.conn, tenant_id=T, card_id=card,
                    corrected_notice_id=notice, harmed_recipients=[member])
        before = self._mint_counts(card)
        try:
            result = compose_and_approve_confession(self.conn, tenant_id=T, card_id=card,
                        confession_snapshot_id=snapshot, approver_ref='fictional-operator',
                        reason='Correct the guidance for the named harmed person.')
        except Exception:
            self.assertEqual(self._mint_counts(card), before, 'failed constructor did not roll back')
            self.assertEqual(self.conn.execute('SELECT status FROM spine.audiences WHERE card_id=%s', (card,)).fetchall(), [('served',)])
            raise
        self.assertEqual(self.conn.execute('SELECT audience_idx FROM spine.notices WHERE notice_id=%s', (result,)).fetchone(),
                         self.conn.execute('SELECT audience_idx FROM spine.notices WHERE notice_id=%s', (notice,)).fetchone())

    def test_direct_incomplete_protect_predecessor_control_is_permitted(self):
        card, notice, _, member = self._a_signed_notice()
        snapshot = mint_correction_audience(self.conn, tenant_id=T, card_id=card,
                    corrected_notice_id=notice, harmed_recipients=[member])
        result = compose_and_approve_confession(self.conn, tenant_id=T, card_id=card,
                    confession_snapshot_id=snapshot, approver_ref='fictional-operator',
                    reason='Correct the named guidance.')
        self.assertIsInstance(result, str)
        self.assertEqual(self.conn.execute('SELECT correction_event_id FROM spine.notices WHERE notice_id=%s', (result,)).fetchone(), (None,))

    def test_c1c_terminal_refusal_has_no_reopen_performer(self):
        card, notice, _, member = self.ended()
        event = self._sealed_correction(card, notice, [member], actor='fictional-operator')
        self.conn.execute("UPDATE spine.cards SET base='resolved',resolve='verified_resolved',protect='protect_complete' WHERE card_id=%s", (card,))
        before = self._mint_counts(card)
        with self.assertRaisesRegex(ValueError, 'TERMINAL'):
            authorize_confession_send(self.conn, tenant_id=T, card_id=card,
                correction_event_id=event, expiry=datetime.now(timezone.utc)+timedelta(hours=1))
        self.assertEqual(self._mint_counts(card), before)
        self.assertEqual(self.conn.execute('SELECT base,prior_terminal FROM spine.cards WHERE card_id=%s', (card,)).fetchone(), ('resolved', None))
