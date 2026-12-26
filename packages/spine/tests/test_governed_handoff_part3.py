"""Governed handoff Cut C bounded ladder test (part 3 of 3).

Split from `test_governed_handoff.py` so `test_C_W2` (two 60-second
database cadences, stepped over) runs in its own shard. Shared helpers live in
`governed_handoff_common.py`.
"""
import importlib
import unittest

from packages.spine.tests import db_util, held_clock
from packages.spine.tests.governed_handoff_common import (
    CUTC_CONFIRM,
    CUTC_DESK,
    CUTC_SECOND,
    CutBHelpers,
    cutc_after_entry,
    cutc_attempts,
    cutc_beat,
    cutc_card,
    cutc_episode,
    cutc_facts,
    cutc_fake,
    cutc_governed,
    cutc_on,
    cutc_patient,
    cutc_post,
    cutc_ratify,
    cutc_store,
    handoff_isolated_store_fixture,
)


class GovernedHandoffCutCDiscoveryAndLadder(unittest.TestCase):
    """PR-117 Cut C, family 1: C-W2, C-W3, C-W4, C-W24; C-W23(e) folded into C-W2.

    Discovery by the worker's own beat, the fold boundary, and the finite
    ladder. Owner DSN throughout, as C-W1. Each method gets a fresh fictional
    campus (handoff_isolated_store_fixture); a second campus, where a method
    needs one, is B's own `_second_tenant` copy of the same real seed graph
    and operator. Written before the performer: on B each method is RED at
    the assertion its docstring names, and nothing else.
    """
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        handoff_isolated_store_fixture(self)
        cutc_patient(self.conn)  # uncontended: a stalled statement is not contention

    _second_tenant = CutBHelpers._second_tenant

    def test_C_W2_two_contact_ladder_advances_from_entry_then_exhausts(self):
        """C-W2 — the bounded ladder (plan v2 §6), through the worker's beat.

        Failure modes: the next contact is scheduled from the wrong instant
        (not contact 0's DB entry_at), the ladder never advances, or it does
        not end at its last index; Contract §8 family 1's "exact
        artifact+deadline pair" on the governed contact fact.
        σ (one hunk of the future performer): skip the advance branch, so an
        awaiting_human episode is exhausted after contact 0 → asserts on
        STATE (calls, the contact_advanced fact, the second attempt).
        Role: owner DSN, as C-W1. Stepped over: two 60-s cadences.
        First RED on B: `calls accepted == 1` after beat 1 (B makes 0).
        Folded, with NO σ of its own (door 4659 A8, as plan §8.4 does for
        F2/F3/R14): C-W23(e) — a second campus confirmed while awaiting_human
        never starts contact 1; this campus confirmed after ladder_exhausted
        becomes human_confirmed. Both hold by SQL (pass 4 never nominates a
        confirmed episode; `eh_current_epoch` refuses it), not by the
        performer, so no performer σ reddens them.
        """
        cutc_ratify(self, contacts=(CUTC_DESK, CUTC_SECOND))
        _, card = cutc_card(self)
        path, fake = cutc_fake(self)
        other = self._second_tenant()
        with cutc_on(self, other):
            cutc_ratify(self, contacts=(CUTC_DESK, CUTC_SECOND))
            _, other_card = cutc_card(self)
            other_path, other_fake = cutc_fake(self)
        first = cutc_beat(self, fake, 'fictional-cutc-w2')
        self.assertEqual(cutc_store(path, db_util.TENANT)[1].get('accepted', 0), 1, first)
        attempts = cutc_attempts(self, card)
        self.assertEqual([(a['contact_index'], a['status'], a['outcome']) for a in attempts],
                         [(0, 'observed', 'accepted')])
        episode = cutc_episode(self, card)
        self.assertEqual((episode['phase'], episode['contact_index']), ('awaiting_human', 0))
        governed = cutc_governed(self, card)
        due, seconds = self.conn.execute(
            'SELECT spine.eh_time(first_due_at),extract(epoch FROM first_due_at-origin_at) '
            'FROM spine.emergency_handoffs WHERE tenant_id=%s AND card_id=%s', (db_util.TENANT, card)).fetchone()
        self.assertEqual([(g['first_due_at'], g['first_deadline_met']) for g in governed], [(due, True)])
        self.assertEqual(float(seconds), 60.0)
        with cutc_on(self, other):  # folded C-W23(e): contact 0, then the human's confirmation
            cutc_beat(self, other_fake, 'fictional-cutc-w23e')
            response = cutc_post(self, '/cards/' + other_card + '/handoff-confirmed', CUTC_CONFIRM)
            self.assertEqual(response.status_code, 200, response.text)
            self.assertEqual(cutc_episode(self, other_card)['phase'], 'human_confirmed')
        # One microsecond before contact 0's entry_at + 60 s the ladder stands.
        held_clock.hold(self, self.conn)
        held_clock.move_to(self.conn.execute(
            "SELECT entry_at+interval '60 seconds'-interval '1 microsecond' FROM spine.emergency_handoff_attempts "
            'WHERE tenant_id=%s AND attempt_id=%s', (db_util.TENANT, attempts[0]['attempt_id'])).fetchone()[0], self.conn)
        early = cutc_beat(self, fake, 'fictional-cutc-w2')
        self.assertEqual((cutc_episode(self, card)['contact_index'], cutc_store(path, db_util.TENANT)[1]),
                         (0, {'accepted': 1}), early)
        cutc_after_entry(self, attempts[0]['attempt_id'])
        second = cutc_beat(self, fake, 'fictional-cutc-w2')
        self.assertEqual(cutc_store(path, db_util.TENANT)[1], {'accepted': 2}, second)
        entry_due = self.conn.execute("SELECT spine.eh_time(entry_at+interval '60 seconds') "
            'FROM spine.emergency_handoff_attempts WHERE tenant_id=%s AND attempt_id=%s',
            (db_util.TENANT, attempts[0]['attempt_id'])).fetchone()[0]
        advanced = [f['data'] for f in cutc_facts(self, card) if f['operation'] == 'contact_advanced']
        self.assertEqual([(d['new_index'], d['next_due_at']) for d in advanced], [(1, entry_due)])
        attempts = cutc_attempts(self, card)
        self.assertEqual([(a['contact_index'], a['outcome']) for a in attempts], [(0, 'accepted'), (1, 'accepted')])
        with cutc_on(self, other):
            cutc_beat(self, other_fake, 'fictional-cutc-w23e')
            self.assertEqual([a['contact_index'] for a in cutc_attempts(self, other_card)], [0])
            self.assertEqual(cutc_store(other_path, other)[1], {'accepted': 1})
        cutc_after_entry(self, attempts[1]['attempt_id'])
        third = cutc_beat(self, fake, 'fictional-cutc-w2')
        episode = cutc_episode(self, card)
        self.assertEqual((episode['phase'], episode['manual_reason']), ('manual_required', 'ladder_exhausted'), third)
        self.assertIn(episode['page_status'], ('unconfigured_contact', 'recorded_seam'))
        self.assertEqual(cutc_store(path, db_util.TENANT)[1], {'accepted': 2})
        response = cutc_post(self, '/cards/' + card + '/handoff-confirmed', CUTC_CONFIRM)
        self.assertEqual(response.status_code, 200, response.text)  # folded C-W23(e), second half
        self.assertEqual(cutc_episode(self, card)['phase'], 'human_confirmed')
