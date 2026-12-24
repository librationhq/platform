"""A public page whose own connection opened and whose access record's does not.

`access.seal_page` writes who was shown what on a connection of its own, after
the page was read, and fails open. If the database falls silent between the two,
the page is still served, the record is LOST, and the log says so by exception
class and route template only. The database is a real one behind a switch that
passes the first connection through and holds the next without ever replying.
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

from packages.spine import access
from packages.spine.api import receipt_door
from packages.spine.tests import db_util

BOUND = 90              # a failure bound, under psycopg's 130 s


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
                end.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
    for ends in ((near, far), (far, near)):
        threading.Thread(target=pump, args=ends, daemon=True).start()


class PageWhoseRecordHangs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")

    def _records(self):
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            return conn.execute("SELECT count(*) FROM spine.event_staging WHERE literal='access.member_view'"
                                ).fetchone()[0]

    def test_the_page_is_served_the_record_is_lost_and_the_log_says_so(self):
        env = patch.dict(os.environ, SPINE_DATABASE_URL=db_util.DSN, SPINE_TENANT_ID=db_util.TENANT,
                         SPINE_SESSION_SECRET="fictional-secret")
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop("PGCONNECT_TIMEOUT", None)
        client = TestClient(self.api.app, raise_server_exceptions=False)
        filed = client.post("/api/reports", json={"content_text": "A fictional lamp is out."}).json()
        path = "/r/" + receipt_door.token(db_util.TENANT, filed["report_id"])
        before = self._records()
        whole = client.get(path)
        self.assertEqual((whole.status_code, self._records()), (200, before + 1))   # the switch off: recorded

        listener, held = socket.create_server(("127.0.0.1", 0)), []

        def switch():
            _pass_through(listener.accept()[0])
            held.append(listener.accept()[0])       # accepted, and never answered
        threading.Thread(target=switch, daemon=True).start()
        self.addCleanup(listener.close)
        self.addCleanup(lambda: [conn.close() for conn in held])
        os.environ["SPINE_DATABASE_URL"] = make_conninfo(
            db_util.DSN, host="127.0.0.1", port=listener.getsockname()[1])
        pool = ThreadPoolExecutor(1)
        self.addCleanup(pool.shutdown, wait=False)
        with self.assertLogs(access._log, "WARNING") as said:
            page = pool.submit(client.get, path).result(BOUND)
        self.assertEqual(len(held), 1)              # still held: only the bound can have ended the wait
        self.assertEqual((page.status_code, page.text), (200, whole.text))
        self.assertEqual([r.getMessage() for r in said.records],
                         ["access seal failed (ConnectionTimeout) on GET /r/{receipt}"])
        self.assertEqual(self._records(), before + 1)


if __name__ == "__main__":
    unittest.main()
