"""MAKER 4717 — W1p, the organ's own race of residual E-27, kept as EVIDENCE,
not a committed test (plan v2 A3; PR-156 A2; brief modification 2).

Usage: SPINE_TEST_WORKER=4717 python3 -B e27_w1p_evidence.py <label> <tree>

Ten trials, each on a fresh fictional campus (the races module's own fixture,
one test method per trial). A trial is E27-W1's schedule (`_claim_race`, the
committed apparatus of `GovernedHandoffCutCPerformerCure` in <tree>) with the
ORGAN'S OWN `_uncertain(conn, t, attempt, 'callback_error')` as the waiter.

A trial RAN only when the waiter was observed waiting on the paused claim's
lock, the claim committed, and the waiter did not get 55P03; otherwise it is
NOT RUN and is counted as neither a false nor a true. For a trial that ran,
`false_clock_uncertain` is true when the episode ends manual_required /
clock_uncertain. One JSON line per trial goes to w1p_<label>.jsonl beside this
file; the last line printed is `W1p <label>: false clock_uncertain k of n run,
m not run`.
"""
import json, os, sys, unittest

S = os.path.dirname(os.path.abspath(__file__))
LABEL, TREE = sys.argv[1], os.path.abspath(sys.argv[2])
assert os.environ.get('SPINE_TEST_WORKER') == '4719'
os.chdir(TREE)
sys.path.insert(0, TREE)
from packages.spine.tests import db_util
assert (db_util.CONTAINER, db_util.PORT) == ('spine-intake-test-pg-4719', 10220)
from packages.spine.tests import test_governed_handoff as gh
from packages.spine.tests import test_governed_handoff_races as gr
from packages.spine.triage import handoff as H

OUT = os.path.join(S, f'w1p_{LABEL}.jsonl')
open(OUT, 'w').close()
C = gr.GovernedHandoffCutCPerformerCure.__dict__
BORROWED = ('_row', '_prepare', '_claim', '_permit', '_app', '_discover', '_distinct_owner_artifact',
            '_E27_CLAIM_WRITE', '_at', '_refusal', '_watching', '_thread', '_observed', '_claimant',
            '_paused_claim', '_claim_race')


class W1p(unittest.TestCase):
    setUpClass = C['setUpClass']  # the classmethod descriptor: its cleanup (stop_db) binds to W1p
    setUp = C['setUp']


for name in BORROWED:
    setattr(W1p, name, C[name])  # the descriptor itself, so staticmethods stay static


def trial(i):
    def test(self):
        seen, claim, res, card, attempt, facts = self._claim_race(
            lambda conn, attempt: H._uncertain(conn, db_util.TENANT, attempt, 'callback_error'))
        waiter = self._refusal(res.get('error'))
        ran = bool(seen) and 'error' not in claim and not (waiter and waiter[0] == '55P03')
        ep = gh.cutc_episode(self, card)
        store_false = (ep['phase'], ep['manual_reason']) == ('manual_required', 'clock_uncertain')
        row = {'trial': i, 'tree': LABEL, 'ran': ran, 'false_clock_uncertain': store_false if ran else None,
               'seen': bool(seen), 'claim_error': self._refusal(claim.get('error')), 'waiter_error': waiter,
               'episode': [ep['phase'], ep['manual_reason'], ep['recovery_pending'], ep['revision']],
               'cause': self._row('emergency_handoff_attempts', 'attempt_id', attempt)['uncertainty_cause'],
               'facts': [(f['operation'], f['reason_code'], f['observed_at']) for f in facts]}
        with open(OUT, 'a') as f:
            f.write(json.dumps(row, default=str, sort_keys=True) + '\n')
    return test


for i in range(10):
    setattr(W1p, f'test_trial_{i:02d}', trial(i))

if __name__ == '__main__':
    result = unittest.main(argv=[sys.argv[0], '-v'], exit=False).result
    rows = [json.loads(l) for l in open(OUT)]
    ran = [r for r in rows if r['ran']]
    k = sum(r['false_clock_uncertain'] for r in ran)
    print(f'trials recorded {len(rows)} of 10; unittest errors {len(result.errors)} failures {len(result.failures)}')
    print(f'W1p {LABEL}: false clock_uncertain {k} of {len(ran)} run, {10 - len(ran)} not run')
