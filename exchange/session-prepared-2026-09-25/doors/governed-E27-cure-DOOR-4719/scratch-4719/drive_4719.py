"""DOOR 4719 — what a person sees after the E-27 cure (plan v2 §"What a person sees").

Usage: SPINE_TEST_WORKER=4719 python3 -B drive_4719.py <tree>

Two trials on fresh fictional campuses, each E27-W1's schedule (`_claim_race`, the
committed apparatus in <tree>): (1) W1's own waiter, the fixture statement; (2) the
organ's own `_uncertain(conn, t, attempt, 'callback_error')`. After each, the episode is
read through the product's own route GET /api/console/cards/{card_id}/emergency-handoff
(logged in as the fictional dean-rivera); the attempt's cause and the staged progress
facts are read from the store beside it, because the route does not carry them.
Prints one JSON object per trial.
"""
import json, os, sys, unittest

TREE = os.path.abspath(sys.argv[1])
assert os.environ.get('SPINE_TEST_WORKER') == '4719'
os.chdir(TREE)
sys.path.insert(0, TREE)
from packages.spine.tests import db_util
assert (db_util.CONTAINER, db_util.PORT) == ('spine-intake-test-pg-4719', 10220)
from packages.spine.tests import test_governed_handoff as gh
from packages.spine.tests import test_governed_handoff_races as gr
from packages.spine.triage import handoff as H

C = gr.GovernedHandoffCutCPerformerCure.__dict__
BORROWED = ('_row', '_prepare', '_claim', '_permit', '_app', '_discover', '_distinct_owner_artifact',
            '_E27_CLAIM_WRITE', '_at', '_refusal', '_watching', '_thread', '_observed', '_claimant',
            '_paused_claim', '_claim_race')


class Drive(unittest.TestCase):
    setUpClass = C['setUpClass']
    setUp = C['setUp']


for name in BORROWED:
    setattr(Drive, name, C[name])


def fixture_write(conn, attempt):
    with conn.transaction():
        conn.execute('SET LOCAL ROLE spine_app')
        conn.execute("UPDATE spine.emergency_handoff_attempts SET uncertainty_cause='callback_error' "
                     'WHERE tenant_id=%s AND attempt_id=%s', (db_util.TENANT, attempt))


def organ_write(conn, attempt):
    H._uncertain(conn, db_util.TENANT, attempt, 'callback_error')


def trial(label, waiter):
    def test(self):
        seen, claim, res, card, attempt, facts = self._claim_race(waiter)
        gh.handoff_login(self)
        r = self.client.get(f'/api/console/cards/{card}/emergency-handoff')
        body = r.json()
        ep = body.get('episode') or {}
        out = {'trial': label, 'seen': bool(seen), 'claim_error': self._refusal(claim.get('error')),
               'waiter_error': self._refusal(res.get('error')), 'http': r.status_code,
               'GET.episode': {k: ep.get(k) for k in ('phase', 'manual_reason', 'recovery_pending', 'owner_handle',
                                                      'owner_status', 'last_observed_at')},
               'GET.attempts': [{k: a.get(k) for k in ('contact_index', 'status', 'outbox_state')}
                                for a in ep.get('attempts', [])],
               'GET.eligibility': body.get('eligibility'),
               'store.attempt.uncertainty_cause': self._row('emergency_handoff_attempts', 'attempt_id',
                                                            attempt)['uncertainty_cause'],
               'store.facts_after_start': [(f['operation'], f.get('reason_code'), f['observed_at']) for f in facts],
               'rising': all(self._at(b['observed_at']) >= self._at(a['observed_at']) for a, b in zip(facts, facts[1:]))}
        print('DRIVE ' + json.dumps(out, default=str, sort_keys=True), flush=True)
    return test


Drive.test_1_fixture_waiter = trial('W1 fixture waiter', fixture_write)
Drive.test_2_organ_uncertain = trial('organ _uncertain', organ_write)

if __name__ == '__main__':
    unittest.main(argv=[sys.argv[0], '-v'])
