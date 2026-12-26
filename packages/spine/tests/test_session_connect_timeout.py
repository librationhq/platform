"""A sign-in through the campus provider arrives as a GET and still signs a person in.

It also ends the session this browser held before, on a second connection. That never
breaks the sign-in, so nobody hears that it failed: given up on, that session stayed
open. So neither connection may be given up on sooner than psycopg alone would. No
database is needed.
"""
import importlib
import os
import unittest
from unittest.mock import MagicMock, patch

import psycopg
from fastapi.testclient import TestClient
from psycopg.conninfo import conninfo_to_dict, timeout_from_conninfo

from packages.spine.api import oidc, session

TENANT = "00000000-0000-4000-8000-000000000001"
SEAT = "00000000-0000-4000-8000-0000000000aa"
OPENS_AFTER = 60


class ProviderSignIn(unittest.TestCase):
    def test_a_person_is_signed_in_and_the_earlier_session_ended_however_late_the_connections_open(self):
        api = importlib.import_module("packages.spine.api.app")
        env = patch.dict(os.environ, SPINE_TENANT_ID=TENANT, SPINE_SESSION_SECRET="fictional-secret",
                         SPINE_DATABASE_URL="postgresql://fictional@db.example.edu/fictional")
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop("PGCONNECT_TIMEOUT", None)
        state, seat, ends, opened = "fictional-state", (SEAT, "dean-rivera", "Dean Rivera", "Meridian Ridge"), [], []

        def connect(dsn, *, autocommit, **waits):
            opened.append(timeout_from_conninfo(conninfo_to_dict(dsn, **waits)))
            if opened[-1] < OPENS_AFTER:
                raise psycopg.errors.ConnectionTimeout("connection timeout expired")
            conn = MagicMock()
            cur = conn.cursor.return_value.__enter__.return_value
            cur.execute.side_effect = lambda sql, params=None: "session_ends" in sql and ends.append(params[0])
            cur.fetchone.side_effect = lambda: seat if "oidc_subject" in cur.execute.call_args.args[0] else (TENANT,)
            return conn
        earlier = session.mint_token(SEAT, TENANT)
        cookies = {session.SESSION_COOKIE: earlier, session.OIDC_FLOW_COOKIE: session._mint_flow(state, "fictional-nonce")}
        provider = oidc.Provider(issuer="https://idp.example.edu", client_id="fictional", client_secret="fictional")
        with patch.multiple(oidc, provider=lambda: provider, discover=MagicMock(), exchange_code=MagicMock(),
                            fetch_jwks=MagicMock(), validate_id_token=lambda *_, **__: "fictional-subject"), \
                patch.object(psycopg, "connect", connect):
            reply = TestClient(api.app, cookies=cookies, raise_server_exceptions=False).get(
                f"/api/console/session/oidc/callback?code=fictional&state={state}", follow_redirects=False)
        self.assertEqual((reply.status_code, len(opened)), (303, 2))
        self.assertEqual(ends, [session._verify_token(earlier)["sid"]])
        self.assertGreaterEqual(min(opened), timeout_from_conninfo({}))


if __name__ == "__main__":
    unittest.main()
