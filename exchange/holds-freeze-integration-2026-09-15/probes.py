"""Cross-unit checks selected explicitly; no new ordinary gate method claim."""
from contextlib import contextmanager
from unittest.mock import patch

from packages.spine.api import console_api, session
from packages.spine.tenancy import assert_tenant_transaction
from packages.spine.tests import test_freeze_review as freeze_review
from packages.spine.tests import test_freeze_transactions as freeze
from packages.spine.tests import test_holds_transactions as holds

observations = []


def signed_urn_cookie(case):
    payload = session._verify_token(case.client.cookies[session.SESSION_COOKIE])
    case.assertIsNotNone(payload)
    case.assertFalse(payload['op'].startswith('urn:uuid:'))
    token = session.mint_token('urn:uuid:' + payload['op'], payload['tid'])
    case.assertEqual(session._verify_token(token)['op'], 'urn:uuid:' + payload['op'])
    case.client.cookies.clear()
    case.client.cookies.set(session.SESSION_COOKIE, token)


class FreezeSignedURN(freeze.FreezeTransactions):
    def _sign_in(self, *args, **kwargs):
        response = super()._sign_in(*args, **kwargs)
        self.assertEqual(response.status_code, 200)
        signed_urn_cookie(self)
        return response


class HoldsFreezeInteraction(holds.HoldsTransactions):
    def _sign_in(self):
        super()._sign_in()
        signed_urn_cookie(self)

    def test_freeze_holds_and_lift_share_one_clean_backend(self):
        original = console_api.locked_freeze_review
        freeze_backends = []

        @contextmanager
        def checked(conn, **kwargs):
            with conn.cursor() as cur:
                assert_tenant_transaction(cur, kwargs['tenant_id'])
            freeze_backends.append(conn.info.backend_pid)
            with original(conn, **kwargs) as review:
                yield review

        tenant = session._verify_token(self.client.cookies[session.SESSION_COOKIE])['tid']
        before = self.conn.execute('SELECT count(*) FROM spine.send_freeze_episodes '
                                  'WHERE tenant_id=%s', (tenant,)).fetchone()[0]
        with self._pooled() as pool, patch.object(console_api, 'locked_freeze_review', checked):
            stop = freeze_review.FreezeReview._review(self, 'freeze')
            response = freeze_review.FreezeReview._confirm(self, stop)
            self.assertEqual(response.status_code, 200, response.text)
            stop_episode = response.json()['episode']['episode_id']
            acts = []
            for act in ('audience_discharge', 'notice_resolve', 'stale_resolve'):
                card, target, path = self._fixture(act)
                review = self._review(path)
                response = self._final(path, review)
                self.assertEqual(response.status_code, 200, response.text)
                self.assertEqual(response.json()['act'], act)
                self.assertEqual(self._final(path, review).status_code, 409)
                row = self.conn.execute('SELECT frozen,current_episode_id FROM '
                    'spine.tenant_send_freeze WHERE tenant_id=%s', (tenant,)).fetchone()
                self.assertTrue(row[0])
                self.assertEqual(str(row[1]), stop_episode)
                acts.append(act)
            lift = freeze_review.FreezeReview._review(self, 'lift')
            response = freeze_review.FreezeReview._confirm(self, lift)
            self.assertEqual(response.status_code, 200, response.text)
            self.assertNotEqual(response.json()['episode']['episode_id'], stop_episode)
            self.assertFalse(self.conn.execute('SELECT frozen FROM spine.tenant_send_freeze '
                                              'WHERE tenant_id=%s', (tenant,)).fetchone()[0])
            self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.send_freeze_episodes '
                'WHERE tenant_id=%s', (tenant,)).fetchone()[0] - before, 2)
            with pool.connection() as conn:
                self.assertEqual(set(freeze_backends), {conn.info.backend_pid})
                self.assertEqual(conn.execute("SELECT coalesce(current_setting('app.freeze_actor',true),''), "
                    "coalesce(current_setting('app.freeze_reason',true),'')").fetchone(), ('', ''))
                self.assertEqual(conn.execute("SELECT count(*) FROM pg_locks WHERE "
                    "pid=pg_backend_pid() AND locktype='advisory'").fetchone()[0], 0)
        observations.append({'case': self.id(), 'signed_operator_claim': 'UUID URN',
            'holds_acts_while_frozen': acts, 'duplicate_finals_http': 409,
            'freeze_calls': len(freeze_backends), 'freeze_episodes_added': 2,
            'shared_physical_backends': 1, 'freeze_context_empty': True,
            'advisory_locks_after_actions': 0})
