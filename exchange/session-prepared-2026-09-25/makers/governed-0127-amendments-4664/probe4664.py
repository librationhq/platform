"""Maker 4664 scratch probes (never committed). Fictional data only.

P-CONFIRM: a claimed row, then the incumbent confirmation route -> the
confirmation mirror's outcome, measured before and after U3.
"""
import json
import unittest
from uuid import uuid4

from packages.spine.tests import test_governed_handoff as t
from packages.spine.tests import db_util


class Probe4664(t.GovernedHandoffCutBRemaining):
    def test_p_confirm_claimed(self):
        episode, card, attempt, claim, permit = self._prepared_claim()
        before = self._source_state(episode, card, attempt)
        r = self.client.post('/api/console/cards/'+card+'/handoff-confirmed',
                             json={'reason': 'Fictional named human completed the handoff.'})
        after = self._source_state(episode, card, attempt)
        print('PROBE4664_P_CONFIRM', json.dumps({
            'status': r.status_code,
            'outbox_state': after['outbox']['state'],
            'claimant_kept': after['outbox']['claimant'] == claim['claimant'],
            'episode': [after['episode']['phase'], after['episode']['manual_reason'],
                        after['episode']['recovery_pending']],
            'delta_ops': [p[1]['operation'] for p in after['progress'][len(before['progress']):]],
        }), flush=True)


def load_tests(loader, tests, pattern):
    return loader.loadTestsFromName('test_p_confirm_claimed', Probe4664)


if __name__ == '__main__':
    unittest.main(defaultTest='Probe4664.test_p_confirm_claimed', verbosity=2)
