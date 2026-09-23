"""Independent bounded composition witnesses, fictional rows only.

Explicit runner selects only the three new methods; inherited fixture cases
are not discovered or counted. No inherited fixture/source is modified.
"""
from packages.spine.tests import test_quarantine_review as qfixture
from packages.spine.tests import test_console_quarantine as legacy
from packages.spine.tests.test_console_holds import Holds
from packages.spine.store.fold import fold_staging

T = qfixture.T
REASON = qfixture.REASON


class Combined(qfixture.QuarantineReview):
    def test_fixture_reset_preserves_real_card_and_folded_evidence_then_readmits(self):
        qid = self.quarantine()
        reviewed = self.prepared(qid)
        response = self.final(qid, reviewed)
        self.assertEqual(response.status_code, 200, response.text)
        card = response.json()['card_id']
        # A real admission and real fold, not a hand-inserted immutable event.
        fold_staging(self.conn, tenant_id=T)
        events_before = self.conn.execute(
            'SELECT event_id,payload FROM spine.events WHERE card_id=%s ORDER BY event_id',
            (card,)).fetchall()
        self.assertTrue(events_before)
        self.assertTrue(any(row[1].get('quarantine_id') == qid for row in events_before))
        # Explicit storage fixture makes the retained card a meaningful I1 hold.
        Holds._audience(self, card, tenant=T)
        cards_before = {row[0] for row in self.conn.execute('SELECT card_id FROM spine.cards')}
        self.assertTrue(cards_before)
        qfixture.QuarantineReview.setUp(self)
        self.assertEqual({row[0] for row in self.conn.execute('SELECT card_id FROM spine.cards')}, cards_before)
        self.assertEqual(self.conn.execute(
            'SELECT event_id,payload FROM spine.events WHERE card_id=%s ORDER BY event_id',
            (card,)).fetchall(), events_before)
        self.assertEqual(self.conn.execute('SELECT status FROM spine.audiences WHERE card_id=%s',
            (card,)).fetchall(), [('unserved',)])
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.reports').fetchone()[0], 0)
        next_id = self.quarantine()
        new_response = self.final(next_id, self.prepared(next_id))
        self.assertEqual(new_response.status_code, 200, new_response.text)
        self.assertNotEqual(new_response.json()['card_id'], card)
        self.assertEqual(self.conn.execute(
            'SELECT event_id,payload FROM spine.events WHERE card_id=%s ORDER BY event_id',
            (card,)).fetchall(), events_before)

    def test_quarantine_and_hold_commitments_cannot_cross_then_both_remain_usable(self):
        qid = self.quarantine()
        qreview = self.prepared(qid)
        card = Holds._card(self, tenant=T)
        Holds._audience(self, card, tenant=T)
        path = f'/api/console/cards/{card}/audiences/0/discharge'
        response = self.client.post(path + '-review', json={'reason': REASON})
        self.assertEqual(response.status_code, 200, response.text)
        hreview = response.json()
        self.assertEqual(hreview['actor'], qreview['actor'])
        before = self.snapshot()
        wrong_hold = self.client.post(path, json={'reason': REASON, 'review_commitment': qreview['commitment']})
        wrong_quarantine = self.final(qid, hreview)
        self.assertEqual(wrong_hold.status_code, 409, wrong_hold.text)
        self.assertEqual(wrong_quarantine.status_code, 409, wrong_quarantine.text)
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(self.conn.execute('SELECT status FROM spine.audiences WHERE card_id=%s', (card,)).fetchone()[0], 'unserved')
        correct_hold = self.client.post(path, json={'reason': REASON, 'review_commitment': hreview['commitment']})
        self.assertEqual(correct_hold.status_code, 200, correct_hold.text)
        correct_quarantine = self.final(qid, qreview)
        self.assertEqual(correct_quarantine.status_code, 200, correct_quarantine.text)
        self.assertEqual(correct_hold.json()['format'], 'holds-action-result/v1')
        self.assertEqual(correct_quarantine.json()['format'], 'quarantine-readmit-result/v1')
        self.assertEqual(self.conn.execute('SELECT status FROM spine.audiences WHERE card_id=%s', (card,)).fetchone()[0], 'discharged')


class NonemptyRollback(legacy.Quarantine):
    def _destroyed_lawful_report(self, **kwargs):
        # The legacy fixture itself admits its window-filling reports before
        # the failed reversal. Observe after that legitimate work, exactly at
        # the attempt boundary; do not mistake fixture cards for a leaked act.
        result = legacy.Quarantine._destroyed_lawful_report(self, **kwargs)
        self.before_attempt = {str(row[0]) for row in self.conn.execute('SELECT card_id FROM spine.cards')}
        return result

    def test_existing_card_ids_survive_the_unchanged_actual_failed_seal_witness(self):
        sentinels = {Holds._card(self, tenant=T) for _ in range(3)}
        Holds._audience(self, next(iter(sentinels)), tenant=T)
        before = {str(row[0]) for row in self.conn.execute('SELECT card_id FROM spine.cards')}
        self.assertTrue(sentinels.issubset(before))
        self.assertGreaterEqual(len(before), 3)
        # Run the exact maintained failure predicate and its actual production
        # path with deliberately nonempty prior cards; its source stays frozen.
        legacy.Quarantine.test_a_FAILING_SEAL_ROLLS_THE_WHOLE_REVERSAL_BACK(self)
        self.assertTrue(sentinels.issubset(self.before_attempt))
        self.assertGreater(len(self.before_attempt), len(before))
        self.assertEqual({str(row[0]) for row in self.conn.execute('SELECT card_id FROM spine.cards')}, self.before_attempt)
