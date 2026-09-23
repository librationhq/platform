"""Explicit integration selection, not additional ordinary gate methods."""
from packages.spine.api import session
from packages.spine.tests import test_holds_transactions as holds

observations = []


class HoldsSignedURN(holds.HoldsTransactions):
    def _sign_in(self):
        super()._sign_in()
        payload = session._verify_token(self.client.cookies[session.SESSION_COOKIE])
        self.assertIsNotNone(payload)
        self.assertFalse(payload['op'].startswith('urn:uuid:'))
        claim = 'urn:uuid:' + payload['op']
        token = session.mint_token(claim, payload['tid'])
        self.assertEqual(session._verify_token(token)['op'], claim)
        self.client.cookies.clear()
        self.client.cookies.set(session.SESSION_COOKIE, token)
        observations.append({'case': self.id(), 'operator_claim': 'signed UUID URN',
                             'base_login_canonical': True,
                             'cookie_count': len(self.client.cookies)})
