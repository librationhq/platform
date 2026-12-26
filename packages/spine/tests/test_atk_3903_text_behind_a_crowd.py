"""A text that comes in while a crowd reads pages and the database is silent, and the database is back before the crowd's
wait and the text's own wait have both run out.

Before `connect_bound` the text waited for a worker thread until the pages gave up, and only then began its own wait: it was
recorded late. With it the pages give up after 10 s and the text's own wait begins sooner. With one try it also ends sooner,
and the text is lost: hence the second try of `connect_bound`.
psycopg's own wait is set to 30 s here instead of 130 s, only to keep the test short; the order of events is the same.
"""
import http.client
import importlib
import json
import os
import socket
import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

import psycopg
import uvicorn
from psycopg.conninfo import make_conninfo

from packages.spine.api import receipt_door
from packages.spine.tests import db_util

THREADS, OWN_WAIT, BACK_AFTER = 40, 30, 48      # the pages' wait (10 or 30 s), then the text's own 30 s: 40 s in all, or 60 s
WORDS = "A fictional gate is stuck open by the fictional pool."


class TextBehindACrowd(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")
        listener = socket.create_server(("127.0.0.1", 0), backlog=128)
        cls.port = listener.getsockname()[1]
        server = uvicorn.Server(uvicorn.Config(cls.api.app, log_level="critical", lifespan="off"))
        thread = threading.Thread(target=server.run, kwargs={"sockets": [listener]}, daemon=True)
        thread.start()

        def stop():
            server.should_exit = True
            thread.join(60)
            listener.close()
        cls.addClassCleanup(stop)

    def _http(self, method, path, body=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=120)
        try:
            conn.request(method, path, body, {"content-type": "application/json"})
            return conn.getresponse().status
        finally:
            conn.close()

    def test_a_text_is_recorded_when_the_database_comes_back(self):
        listener = socket.create_server(("127.0.0.1", 0), backlog=256)
        self.addCleanup(listener.close)
        held, more, back = [], threading.Condition(), threading.Event()

        def serve(near):
            back.wait()
            try:
                far = socket.create_connection(("127.0.0.1", db_util.PORT))
            except OSError:
                return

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

        def accept():
            while True:
                try:
                    near, _ = listener.accept()
                except OSError:
                    return
                with more:
                    held.append(near)
                    more.notify_all()
                threading.Thread(target=serve, args=(near,), daemon=True).start()
        threading.Thread(target=accept, daemon=True).start()
        env = patch.dict(os.environ, SPINE_TENANT_ID=db_util.TENANT, SPINE_SESSION_SECRET="fictional-secret",
                         SPINE_DATABASE_URL=make_conninfo(db_util.DSN, host="127.0.0.1", port=listener.getsockname()[1]))
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop("PGCONNECT_TIMEOUT", None)
        own = patch("psycopg.conninfo._DEFAULT_CONNECT_TIMEOUT", OWN_WAIT)
        own.start()
        self.addCleanup(own.stop)
        receipt = receipt_door.token(db_util.TENANT, "00000000-0000-4000-8000-0000000000aa")
        with ThreadPoolExecutor(THREADS + 1) as pool:
            began = time.monotonic()
            pages = [pool.submit(self._http, "GET", f"/r/{receipt}") for _ in range(THREADS)]
            with more:
                self.assertTrue(more.wait_for(lambda: len(held) >= THREADS, 60), "not every worker thread reached the database")
            text = pool.submit(self._http, "POST", "/webhooks/sms/inbound", json.dumps({"from_number": "+12015550142", "body": WORDS}))
            time.sleep(max(0, began + BACK_AFTER - time.monotonic()))
            back.set()
            answer = text.result()
            [page.result() for page in pages]
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            conn.execute("SELECT set_config('app.tenant_id',%s,false)", (db_util.TENANT,))
            stored = conn.execute("SELECT count(*) FROM spine.reports WHERE content_text=%s", (WORDS,)).fetchone()[0]
        self.assertEqual((answer, stored), (200, 1))


if __name__ == "__main__":
    unittest.main()
