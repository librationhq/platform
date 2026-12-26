"""The database is ALIVE but takes 25 s, or 60 s, to open each connection.

The slowness is held by construction, never by this machine's speed: `psycopg.connect` is wrapped so that a caller who gives up
sooner gets what psycopg gives it (`ConnectionTimeout`), and one who waits gets a real connection to a real Postgres. psycopg
says how long a caller waits: the keyword, the connection string and the environment together. With a limit of 20 s on what an
operator sends no number of presses ever got through, because each try starts from nothing."""
import importlib
import os
import unittest
from unittest.mock import patch

import psycopg
from fastapi.testclient import TestClient
from psycopg.conninfo import conninfo_to_dict, timeout_from_conninfo

from packages.spine.api import session
from packages.spine.notify.freeze import set_freeze
from packages.spine.tests import db_util

OPENS_AFTER = 25, 60    # seconds
PRESSES = 5


class SlowButLiveDatabase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.app = importlib.import_module("packages.spine.api.app").app

    def setUp(self):
        env = patch.dict(os.environ, SPINE_DATABASE_URL=db_util.DSN, SPINE_TENANT_ID=db_util.TENANT,
                         SPINE_SESSION_SECRET="fictional-secret")
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop("PGCONNECT_TIMEOUT", None)
        self.client = TestClient(self.app, raise_server_exceptions=False)
        self.real = psycopg.connect

    def _slow(self, opens_after):
        def connect(dsn, *args, **kw):
            waits = {name: kw.pop(name) for name in ("connect_timeout",) if name in kw}
            if timeout_from_conninfo(conninfo_to_dict(dsn, **waits)) < opens_after:
                raise psycopg.errors.ConnectionTimeout("connection timeout expired")
            return self.real(dsn, *args, **kw)
        return patch.object(psycopg, "connect", connect)

    def _sign_in(self):
        return self.client.post("/api/console/session/login", json={"handle": "dean-rivera", "password": "meridian-sandbox"})

    def test_a_seated_operator_gets_in_on_a_slow_database(self):
        for opens_after in OPENS_AFTER:
            with self.subTest(opens_after=opens_after):
                with self._slow(opens_after):
                    got = [self._sign_in().status_code for _ in range(PRESSES)]
                self.assertIn(200, got, "refused at every press, although the database is alive")

    def test_an_operator_who_is_signed_in_can_stop_all_sends_on_a_slow_database(self):
        self.assertEqual(self._sign_in().status_code, 200)
        self.assertIn(session.SESSION_COOKIE, self.client.cookies)
        for opens_after in OPENS_AFTER:
            with self.subTest(opens_after=opens_after):
                with self._slow(opens_after):
                    # What her browser reads first: without the first answer the console shows no switch and no
                    # sign-in, and without the second it does not draw the switch.
                    before = [self.client.get(path) for path in ("/api/console/session/whoami", "/api/console/send-posture")]
                    got = [self.client.post("/api/console/send-posture/freeze", json={"reason": "Fictional: the wrong building."}).status_code
                           for _ in range(PRESSES)]
                frozen = self.client.get("/api/console/send-posture").json()["frozen_for_campus"]
                self.assertTrue(frozen, f"sends were never stopped; the presses answered {got}")
                self.assertEqual([reply.status_code for reply in before], [200, 200], "the switch was never drawn")
                self.assertFalse(before[1].json()["frozen_for_campus"])
                with psycopg.connect(db_util.DSN, autocommit=True) as conn:         # open again, for the next delay
                    conn.execute("SELECT set_config('app.tenant_id',%s,false)", (db_util.TENANT,))
                    set_freeze(conn, actor_ref="fixture", reason="Fictional: open again.", frozen=False, tenant_id=db_util.TENANT)


if __name__ == "__main__":
    unittest.main()
