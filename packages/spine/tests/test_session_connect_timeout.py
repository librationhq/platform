"""The operator session against a silent database.

Every console request asks the session's own connection who is acting before it
does anything else, so with a database that accepts and never replies each one
waited psycopg's 130 s, whatever its route's own connection was given. The
database here is a socket that accepts and never replies: the hang is held by
construction, any answer at all is the bound's, and nothing asserts a duration.
No database is needed.
"""
import importlib
import os
import socket
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import MagicMock, patch

import psycopg
from fastapi.testclient import TestClient

from packages.spine.api import connect_bound as bound
from packages.spine.api import oidc, session

BOUND = 90              # a failure bound, under psycopg's 130 s
TENANT = "00000000-0000-4000-8000-000000000001"
SEAT = "00000000-0000-4000-8000-0000000000aa"


class SilentDatabase(unittest.TestCase):
    def setUp(self):
        self.api = importlib.import_module("packages.spine.api.app")
        self.listener = socket.create_server(("127.0.0.1", 0), backlog=64)
        self.held = []

        def accept():
            while True:
                try:
                    self.held.append(self.listener.accept()[0])
                except OSError:
                    return
        threading.Thread(target=accept, daemon=True).start()
        self.pool = ThreadPoolExecutor(8)
        self.addCleanup(self.pool.shutdown)
        self.addCleanup(self._let_go)       # first: a request still waiting is let go
        env = patch.dict(os.environ, SPINE_TENANT_ID=TENANT, SPINE_SESSION_SECRET="fictional-secret",
                         SPINE_DATABASE_URL=f"postgresql://fictional:x@127.0.0.1:{self.listener.getsockname()[1]}/x")
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop("PGCONNECT_TIMEOUT", None)

    def _let_go(self):
        self.listener.close()
        for conn in self.held:
            conn.close()

    def test_the_session_refuses_while_the_database_is_still_silent_and_as_a_refused_connection_does(self):
        cookie = {session.SESSION_COOKIE: session.mint_token(SEAT, TENANT)}
        doors = {
            "whoami": ("GET", "/api/console/session/whoami", None),
            "queue": ("GET", "/api/console/queue", None),
            "act": ("POST", "/api/console/send-posture/freeze", {"reason": "Fictional."}),
            "login": ("POST", "/api/console/session/login", {"handle": "dean-rivera", "password": "fictional"}),
            "logout": ("POST", "/api/console/session/logout", None),
        }

        def knock(method, path, body):
            client = TestClient(self.api.app, raise_server_exceptions=False, cookies=cookie)
            reply = client.request(method, path, json=body)
            return reply.status_code, reply.text, reply.headers.get("set-cookie")

        def ask():
            sent = {door: self.pool.submit(knock, *call) for door, call in doors.items()}
            return {door: reply.result(BOUND) for door, reply in sent.items()}
        got = ask()
        self.assertGreaterEqual(len(self.held), len(doors))     # each did reach the database
        # Nobody is let in, signed in, or told they are signed out.
        self.assertEqual(got, dict.fromkeys(doors, (500, "Internal Server Error", None)))
        self.listener.close()
        self.assertEqual(ask(), got)

    def test_the_connect_site_carries_the_bound_and_the_operators_own_bound_wins(self):
        plain = "postgresql://fictional@db.example.edu/fictional"
        for dsn, env, expected in ((plain, {}, {"connect_timeout": bound.SEND_SECONDS}),
                                   (plain + "?connect_timeout=30", {}, {}),
                                   (plain, {"PGCONNECT_TIMEOUT": "30"}, {})):
            with self.subTest(dsn=dsn, env=env), \
                    patch.dict(os.environ, SPINE_DATABASE_URL=dsn, **env), \
                    patch.object(psycopg, "connect") as connect:
                with session._conn():
                    pass
                connect.assert_called_once_with(dsn, autocommit=True, **expected)

    def test_the_end_of_the_earlier_session_is_recorded_however_late_its_connection_opens(self):
        """A sign-in through the campus provider ends the session this browser
        held before, on a second connection. It never breaks the sign-in, so
        nobody hears that it failed: given up on, that session stayed open."""
        state, seat, ends, opened = "fictional-state", (SEAT, "dean-rivera", "Dean Rivera", "Meridian Ridge"), [], []

        def connect(dsn, *, connect_timeout=130, **_):
            opened.append(connect_timeout)
            if len(opened) == 2 and connect_timeout < 60:       # the second one opens after 60 s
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
            reply = TestClient(self.api.app, cookies=cookies).get(
                f"/api/console/session/oidc/callback?code=fictional&state={state}", follow_redirects=False)
        self.assertEqual(reply.status_code, 303)
        self.assertEqual(ends, [session._verify_token(earlier)["sid"]])
        self.assertEqual(opened[0], bound.SEND_SECONDS)         # who signs in is watched: that wait is bounded


if __name__ == "__main__":
    unittest.main()
