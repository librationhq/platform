"""A web report, and a freeze of all sends, on a database that is alive but opens every connection after 25 s.

The first press must be performed. While what a person sends had a limit of 20 s, every
press was refused before the database could answer it, however often the person pressed,
and each press started again at the back. 25 s is an injected wait, not this machine's
speed: live databases short of CPU needed that long (pull request 3903).
"""
import importlib
import os
import socket
import threading
import time
import unittest
from unittest.mock import patch

import psycopg
from fastapi.testclient import TestClient
from psycopg.conninfo import make_conninfo

from packages.spine.tests import db_util
from packages.spine.tests.test_receipt_every_contest import PW, SEAT

OPENS_AFTER = 25
PRESSES = 3
WORDS = "A fictional gate is stuck open by the fictional library."


def _pass_through(near, stop):
    """Leaves one connection unanswered for OPENS_AFTER seconds, then joins it to the real database."""
    if stop.wait(OPENS_AFTER):
        near.close()
        return
    far = socket.create_connection(("127.0.0.1", db_util.PORT))

    def pump(a, b):
        try:
            while data := a.recv(65536):
                b.sendall(data)
        except OSError:
            pass
        for end in (a, b):
            try:
                end.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
        a.close()
    for ends in ((near, far), (far, near)):
        threading.Thread(target=pump, args=ends, daemon=True).start()


class LateReport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")

    def _rows(self, sql, *args):
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            conn.execute("SELECT set_config('app.tenant_id',%s,false)", (db_util.TENANT,))
            return conn.execute(sql, args).fetchone()[0]

    def setUp(self):
        env = patch.dict(os.environ, SPINE_TENANT_ID=db_util.TENANT, SPINE_SESSION_SECRET="fictional-secret",
                         SPINE_DATABASE_URL=db_util.DSN)
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop("PGCONNECT_TIMEOUT", None)
        self.client = TestClient(self.api.app, base_url="https://testserver", raise_server_exceptions=False)

    def _from_now_on_every_connection_opens_late(self):
        listener, stop = socket.create_server(("127.0.0.1", 0)), threading.Event()
        self.addCleanup(listener.close)
        self.addCleanup(stop.set)

        def accept():
            while True:
                try:
                    near, _ = listener.accept()
                except OSError:
                    return
                threading.Thread(target=_pass_through, args=(near, stop), daemon=True).start()
        threading.Thread(target=accept, daemon=True).start()
        os.environ["SPINE_DATABASE_URL"] = make_conninfo(db_util.DSN, host="127.0.0.1", port=listener.getsockname()[1])

    def _press(self, path, body):
        """Presses until it is taken, PRESSES times at most: (answer, seconds) of each press."""
        answers = []
        while len(answers) < PRESSES and 200 not in [status for status, _ in answers]:
            began = time.monotonic()
            answers.append((self.client.post(path, json=body).status_code, round(time.monotonic() - began)))
        return answers

    def test_a_web_report_is_taken(self):
        self._from_now_on_every_connection_opens_late()
        answers = self._press("/api/reports", {"content_text": WORDS})
        self.assertEqual(self._rows("SELECT count(*) FROM spine.reports WHERE content_text=%s", WORDS), 1,
                         f"nothing was stored; (answer, seconds) of each press: {answers}")
        self.assertEqual(answers[-1][0], 200)

    def test_an_operator_can_stop_every_send(self):
        signed_in = self.client.post("/api/console/session/login", json={"handle": SEAT, "password": PW})
        self.assertEqual(signed_in.status_code, 200, signed_in.text)
        self._from_now_on_every_connection_opens_late()
        answers = self._press("/api/console/send-posture/freeze", {"reason": "Fictional: a wrong notice is going out."})
        self.assertTrue(self._rows("SELECT coalesce(bool_or(frozen), false) FROM spine.tenant_send_freeze WHERE tenant_id=%s", db_util.TENANT),
                        f"sends go on; (answer, seconds) of each press: {answers}")
        self.assertEqual(answers[-1][0], 200)


if __name__ == "__main__":
    unittest.main()
