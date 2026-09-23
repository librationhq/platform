"""Original refusal replay plus independently conceived key-rotation control."""
import os

import psycopg

from packages.spine.api import session
from packages.spine.tests import db_util
import probes02

observations = probes02.observations


class IndependentCure(probes02.IndependentRestoreReach):
    def test_key_rotation_after_claim_insert_wait_rolls_back_and_recovers(self):
        with self._pooled() as (pool, timeout, backend):
            task = self._task()
            review = self._review(task, '  Fictional desk follow-up claim.  ')
            with psycopg.connect(db_util.DSN, autocommit=True) as blocker:
                blocker.execute('BEGIN')
                blocker.execute("SELECT 1 FROM spine.event_literals WHERE literal='restore_reach.resolved' FOR UPDATE")
                response, record = self._observe_wait(task, review, blocker, rotate=True)
            self.assertIn('INSERT INTO spine.event_staging', record['blocked_query'])
            self.assertEqual(len(record['verified_before_wait']), 2)
            self.assertTrue(all(v['valid'] for v in record['verified_before_wait']))
            self.assertEqual(len(record['verified_total']), 3)
            self.assertFalse(record['verified_total'][-1]['valid'])
            self.assertEqual(response.status_code, 401, response.text)
            self.assertEqual(response.json(), {'detail': session._UNWITNESSED.detail})
            self._unchanged(task)
            self._clean(pool, timeout, backend)
            self._sign_in()
            # New key invalidates the old exact review; a new cookie alone
            # must not manufacture a newly approved artifact.
            self.assertEqual(self._close(task, review).status_code, 409)
            self._unchanged(task)
            renewed = self._review(task, review['reason'])
            self.assertNotEqual(renewed['commitment'], review['commitment'])
            success = self._close(task, renewed)
            self.assertEqual(success.status_code, 200, success.text)
            self.assertEqual(success.json()['resolved_by'], renewed['actor']['handle'])
            self.assertEqual(success.json()['task_id'], task)
            staged = self._staged(task)
            self.assertEqual(len(staged), 1)
            self.assertEqual(staged[0]['_actor'], {'type': 'human', 'ref': renewed['actor']['handle']})
            self.assertEqual(staged[0]['resolved_reason'], 'Fictional desk follow-up claim.')
            self.assertEqual(staged[0]['task_id'], task)
            self.assertEqual(self._close(task, renewed).status_code, 409)
            self.assertEqual(self._staged(task), staged)
            self._clean(pool, timeout, backend)
            observations.append({'case': self.id(), 'old_review_after_new_login': 409,
                                 'new_review_recovery': 200, 'replay': 409,
                                 'claim_count': 1, 'exact_actor_task_reason': True})
