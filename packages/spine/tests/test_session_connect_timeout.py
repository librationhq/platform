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
from unittest.mock import patch

import psycopg
from fastapi.testclient import TestClient

from packages.spine.api import connect_bound as bound
from packages.spine.api import session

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
        for dsn, env, expected in ((plain, {}, {"connect_timeout": bound.CONNECT_SECONDS}),
                                   (plain + "?connect_timeout=30", {}, {}),
                                   (plain, {"PGCONNECT_TIMEOUT": "30"}, {})):
            with self.subTest(dsn=dsn, env=env), \
                    patch.dict(os.environ, SPINE_DATABASE_URL=dsn, **env), \
                    patch.object(psycopg, "connect") as connect:
                with session._conn():
                    pass
                connect.assert_called_once_with(dsn, autocommit=True, **expected)


if __name__ == "__main__":
    unittest.main()
