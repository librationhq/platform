*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""Historical incompatibility witness only; not an incumbent regression.

The existing completed-assessment writer lawfully seals. The expected failure
shows why it cannot supply the new acquisition contract. No new API is loaded.
"""
import json
import sys
import unittest
from pathlib import Path

w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
sys.path.insert(0,str(w))
from packages.spine.tests.test_living_candidate import LivingCandidateAcquisition,T1,NOW
from packages.spine.notify.draft import _assess


class PredecessorCollision(LivingCandidateAcquisition):
    def test_completed_assessment_cannot_be_an_isolated_candidate(self):
        case=self._case()
        self._member(case,'candidate-predecessor-added')
        before=self._conserved(case)
        prior_time=self.conn.execute(
            'SELECT max(created_at) FROM spine.impact_snapshots WHERE tenant_id=%s AND card_id=%s',
            (T1,case['card'])).fetchone()[0]
        result=_assess(self.conn,tenant_id=T1,card_id=case['card'],entities=[case['space']],now=NOW)
        later_time=self.conn.execute(
            'SELECT created_at FROM spine.impact_snapshots WHERE tenant_id=%s AND snapshot_id=%s',
            (T1,result['snapshot_id'])).fetchone()[0]
        self.assertGreater(later_time,prior_time,'the later seal must have a strictly later transaction timestamp')
        after=self._conserved(case)
        measured={
            'before_snapshot_rows':len(before['impact_snapshots']),
            'after_snapshot_rows':len(after['impact_snapshots']),
            'before_staging_rows':len(before['event_staging']),
            'after_staging_rows':len(after['event_staging']),
            'before_newest':[str(v) for v in before['newest']],
            'after_newest':[str(v) for v in after['newest']],
            'console_changed':before['console']!=after['console'],
            'returned_people':result['recipient_count'],
            'strictly_later_snapshot_time':True,
            'scope':'Actual _assess seals legitimately; expected isolated-reader assertions below fail.'}
        print(json.dumps(measured),flush=True)
        for key in ('impact_snapshots','event_staging','newest','console'):
            with self.subTest(conservation=key):
                self.assertEqual(after[key],before[key],
                    'completed-assessment writer violates proposed isolated-reader conservation')


if __name__=='__main__':
    # Select only the historical contract witness, never inherited new-API tests.
    suite=unittest.TestSuite([PredecessorCollision('test_completed_assessment_cannot_be_an_isolated_candidate')])
    outcome=unittest.TextTestRunner(verbosity=2).run(suite)
    raise SystemExit(0 if outcome.wasSuccessful() else 1)
