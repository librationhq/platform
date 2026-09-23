"""Focused composition probes; explicitly selected, not new ordinary tests."""
import importlib.util
from pathlib import Path

import psycopg
from packages.spine.api import session
from packages.spine.tests import db_util, test_freeze_review as freeze_review
from packages.spine.tests import test_restore_reach_transactions as restore

prior_path = Path(__file__).resolve().parents[1] / 'holds-freeze-integration-2026-09-15/probes.py'
spec = importlib.util.spec_from_file_location('holds_freeze_probes', prior_path)
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
observations = []


class RestoreSignedURN(restore.RestoreReachTransactions):
    def _sign_in(self):
        super()._sign_in()
        prior.signed_urn_cookie(self)

    def test_claim_rollback_and_recovery_preserve_frozen_episode_then_lift(self):
        tenant = session._verify_token(self.client.cookies[session.SESSION_COOKIE])['tid']
        before = self.conn.execute('SELECT count(*) FROM spine.send_freeze_episodes '
                                  'WHERE tenant_id=%s', (tenant,)).fetchone()[0]
        with self._pooled() as (pool, timeout, backend):
            stop = freeze_review.FreezeReview._review(self, 'freeze')
            stopped = freeze_review.FreezeReview._confirm(self, stop)
            self.assertEqual(stopped.status_code, 200, stopped.text)
            episode = stopped.json()['episode']['episode_id']
            task = self._task()
            review = self._review(task)
            with psycopg.connect(db_util.DSN, autocommit=True) as blocker:
                blocker.execute('BEGIN')
                blocker.execute("SELECT literal FROM spine.event_literals "
                                "WHERE literal='restore_reach.resolved' FOR UPDATE")
                response = self._wait(task, review, blocker, expires=True,
                                     expected_query='INSERT INTO spine.event_staging')
            self.assertEqual(response.status_code, 401, response.text)
            self._unchanged(task)
            self._clean(pool, timeout, backend)
            self._sign_in()
            reviewed = self._review(task, review['reason'])
            result = self._close(task, reviewed)
            self.assertEqual(result.status_code, 200, result.text)
            self.assertEqual(self._close(task, reviewed).status_code, 409)
            self.assertEqual(len(self._staged(task)), 1)
            frozen = self.conn.execute('SELECT frozen,current_episode_id::text FROM '
                'spine.tenant_send_freeze WHERE tenant_id=%s', (tenant,)).fetchone()
            self.assertEqual(frozen, (True, episode))
            lift = freeze_review.FreezeReview._review(self, 'lift')
            lifted = freeze_review.FreezeReview._confirm(self, lift)
            self.assertEqual(lifted.status_code, 200, lifted.text)
            self.assertNotEqual(lifted.json()['episode']['episode_id'], episode)
            self.assertFalse(self.conn.execute('SELECT frozen FROM spine.tenant_send_freeze '
                'WHERE tenant_id=%s', (tenant,)).fetchone()[0])
            self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.send_freeze_episodes '
                'WHERE tenant_id=%s', (tenant,)).fetchone()[0] - before, 2)
            self._clean(pool, timeout, backend)
            with pool.connection() as conn:
                self.assertEqual(conn.execute("SELECT coalesce(current_setting('app.freeze_actor',true),''), "
                    "coalesce(current_setting('app.freeze_reason',true),'')").fetchone(), ('', ''))
                self.assertEqual(conn.execute("SELECT count(*) FROM pg_locks WHERE "
                    "pid=pg_backend_pid() AND locktype='advisory'").fetchone()[0], 0)
        observations.append({'case': self.id(), 'claim_refusal': 401,
            'claim_recovery': 200, 'duplicate': 409, 'claims': 1,
            'same_episode_until_lift': True, 'episodes_added': 2,
            'shared_backend': backend, 'signed_operator_claim': 'UUID URN'})
