"""A text whose database connection opens later than any door's bound is recorded.

Nobody watches a screen for an inbound text, and nothing in this repository shows
that a carrier sends it again. So on a slow but live database a safety report or
a STOP must be written late, never dropped: no bound belongs on the webhooks.

"Later than the bound" is an order of events, not a clock: the text's connection
is held at a switch, unanswered, until a member door's own connection to the same
switch, opened AFTER it, has run out of its wait. Then the switch lets it through
to a real database.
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
from psycopg.conninfo import make_conninfo

from packages.spine.api.connect_bound import SEND_SECONDS, connect_wait
from packages.spine.tests import db_util

BOUND = 110             # a failure bound, under psycopg's 130 s
REPORTER, STOPPER = "+15555550142", "+15555550143"


def _pass_through(near):
    far = socket.create_connection(("127.0.0.1", db_util.PORT))

    def pump(a, b):
        try:
            while data := a.recv(65536):
                b.sendall(data)
        except OSError:
            pass
        for end in (a, b):
            try:
                end.shutdown(socket.SHUT_RDWR)      # wakes the other direction's recv
            except OSError:
                pass
        a.close()
    for ends in ((near, far), (far, near)):
        threading.Thread(target=pump, args=ends, daemon=True).start()


class LateConnectionStillRecordsAText(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")

    def _count(self, sql, *args):
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            conn.execute("SELECT set_config('app.tenant_id',%s,false)", (db_util.TENANT,))
            return conn.execute("SELECT count(*) FROM spine." + sql, args).fetchone()[0]

    def test_a_report_and_a_stop_that_connect_after_every_bound_has_run_out_are_recorded(self):
        listener = socket.create_server(("127.0.0.1", 0))
        self.addCleanup(listener.close)
        env = patch.dict(os.environ, SPINE_TENANT_ID=db_util.TENANT, SPINE_SESSION_SECRET="fictional-secret",
                         SPINE_DATABASE_URL=make_conninfo(
                             db_util.DSN, host="127.0.0.1", port=listener.getsockname()[1]))
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop("PGCONNECT_TIMEOUT", None)
        texts = {
            "report": {"from_number": REPORTER, "body": "A fictional lamp is out by the library."},
            "report, identified": {"from_number": REPORTER, "body": "A fictional gate is stuck open.",
                                   "carrier_message_id": "fictional-late-1"},
            "STOP": {"from_number": STOPPER, "body": "STOP"},
        }
        pool = ThreadPoolExecutor(len(texts))
        self.addCleanup(pool.shutdown, wait=False)
        reports = "reports WHERE source_channel='member_sms'"
        stops = "channel_suppressions WHERE endpoint=%s"
        before = self._count(reports), self._count(stops, STOPPER)

        client = TestClient(self.api.app, raise_server_exceptions=False)
        sent = {name: pool.submit(client.post, "/webhooks/sms/inbound", json=text)
                for name, text in texts.items()}
        held = [listener.accept()[0] for _ in texts]        # every text's connection, unanswered
        with self.assertRaises(psycopg.errors.ConnectionTimeout), connect_wait(SEND_SECONDS):
            with self.api._conn():                          # opened after them, and out of its wait
                self.fail("the switch answered")
        self.assertEqual((self._count(reports), self._count(stops, STOPPER)), before)
        for near in held:
            _pass_through(near)

        got = {name: reply.result(BOUND) for name, reply in sent.items()}
        self.assertEqual({name: reply.status_code for name, reply in got.items()}, dict.fromkeys(texts, 200))
        self.assertEqual({name: reply.json()["disposition"] for name, reply in got.items()},
                         {"report": "admitted", "report, identified": "admitted", "STOP": "consent"})
        self.assertEqual((self._count(reports), self._count(stops, STOPPER)), (before[0] + 2, before[1] + 1))


if __name__ == "__main__":
    unittest.main()
