"""A database that falls silent just AFTER it opened the connections of 40 readers, and is back at once for everybody new.

That is one of the two halves of a silent database (its host is gone while requests are in flight; a failover). Nothing ends those
40 waits: `connect_bound` limits only the opening, and no statement has a limit. So all 40 worker threads are gone for as long as
the operating system keeps the dead connections.

The host's own rule (`infra/apprunner.tf`: `/healthz`, 5 s to answer, three misses in a row) is then the only thing that brings
the process back. While `/healthz` needed a worker thread it did: three misses, a new process, and the next report was taken.
Answered on the event loop it says "up" for ever, and nobody can report, sign in or stop a send.

Either is enough here: the next person is served, or the host is told. The silence is held by construction: the switch below never
passes on a byte again once a session is ready for its first query. The second test holds the 40 with a lock instead.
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

from packages.spine.api import connect_bound, receipt_door
from packages.spine.tests import db_util

THREADS, PROBE_SECONDS, MISSES = 40, 5, 3       # anyio's worker threads; infra/apprunner.tf's timeout and unhealthy_threshold
PATIENCE = 12                                   # probes, 5 s apart
STUCK_SECONDS = 15                              # instead of the product's 60, only to keep the test short
READY = b"Z\x00\x00\x00\x05I"                   # Postgres: ready for the first query
WORDS = "A fictional gate is stuck open by the fictional pool, sent after the database was back."


class Switch:
    """Joins each connection to the real database. While `mute` is set, a connection falls silent once its session is ready."""

    def __init__(self):
        self.listener, self.mute = socket.create_server(("127.0.0.1", 0), backlog=256), True
        self.silent, self.more = [], threading.Condition()
        threading.Thread(target=self._accept, daemon=True).start()

    def _accept(self):
        while True:
            try:
                near, _ = self.listener.accept()
            except OSError:
                return
            threading.Thread(target=self._join, args=(near, self.mute), daemon=True).start()

    def _join(self, near, falls_silent):
        far = socket.create_connection(("127.0.0.1", db_util.PORT))

        def up():
            try:
                while data := near.recv(65536):
                    far.sendall(data)
            except OSError:
                pass
            far.close()
        threading.Thread(target=up, daemon=True).start()
        try:
            while data := far.recv(65536):
                near.sendall(data)
                if falls_silent and data.endswith(READY):
                    with self.more:
                        self.silent.append(near)
                        self.more.notify_all()
                    return
        except OSError:
            pass
        try:
            near.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass

    def let_go(self):
        self.listener.close()
        for near in self.silent:
            try:
                near.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass


class WedgedProcess(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")
        listener = socket.create_server(("127.0.0.1", 0), backlog=256)
        cls.port = listener.getsockname()[1]
        server = uvicorn.Server(uvicorn.Config(cls.api.app, log_level="critical", lifespan="off"))
        thread = threading.Thread(target=server.run, kwargs={"sockets": [listener]}, daemon=True)
        thread.start()

        def stop():
            server.should_exit = True
            thread.join(60)
            listener.close()
        cls.addClassCleanup(stop)

    def _http(self, method, path, body=None, timeout=300):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=timeout)
        try:
            conn.request(method, path, body, {"content-type": "application/json"})
            return conn.getresponse().status
        except (OSError, http.client.HTTPException):
            return "no answer"
        finally:
            conn.close()

    def _serve(self, port):
        env = patch.dict(os.environ, SPINE_TENANT_ID=db_util.TENANT, SPINE_SESSION_SECRET="fictional-secret",
                         SPINE_DATABASE_URL=make_conninfo(db_util.DSN, host="127.0.0.1", port=port))
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop("PGCONNECT_TIMEOUT", None)
        shorter = patch.object(connect_bound, "STUCK_SECONDS", STUCK_SECONDS)
        shorter.start()
        self.addCleanup(shorter.stop)
        pool = ThreadPoolExecutor(THREADS + 1)
        self.addCleanup(pool.shutdown)
        return pool

    def _taken_or_told(self, person, held):
        """The host asks as `infra/apprunner.tf` says, until the person is answered or it would replace the process."""
        probes = []

        def told():
            return len(probes) >= MISSES and 200 not in probes[-MISSES:]
        while len(probes) < PATIENCE and not person.done() and not told():
            probes.append(self._http("GET", "/healthz", timeout=PROBE_SECONDS))
            time.sleep(PROBE_SECONDS if probes[-1] == 200 else 0)
        self.assertTrue(
            person.done() or told(),
            f"the next person waits behind {sum(not h.done() for h in held)} requests that nothing ends, and /healthz says {probes}: "
            "the host never replaces this process, and nobody is served")

    def test_the_next_report_is_taken_or_the_host_is_told(self):
        switch = Switch()
        pool = self._serve(switch.listener.getsockname()[1])
        self.addCleanup(switch.let_go)
        receipt = receipt_door.token(db_util.TENANT, "00000000-0000-4000-8000-0000000000aa")
        readers = [pool.submit(self._http, "GET", f"/r/{receipt}") for _ in range(THREADS)]
        with switch.more:
            self.assertTrue(switch.more.wait_for(lambda: len(switch.silent) >= THREADS, 120), "not every reader's connection opened")
        switch.mute = False                                 # the database is back, for everybody new
        self._taken_or_told(pool.submit(self._http, "POST", "/api/reports", json.dumps({"content_text": WORDS})), readers)

    def test_an_operator_gets_in_or_the_host_is_told_while_one_lost_report_holds_the_lock_of_all(self):
        """The database answers everybody. One earlier report lost its connection inside its transaction, and its session still holds the
        campus's one lock for web reports (`damper.py`, `pg_advisory_xact_lock`, without a limit: issue #1355). 40 people report after it."""
        pool = self._serve(db_util.PORT)
        lost = psycopg.connect(db_util.DSN)
        self.addCleanup(lost.close)
        lost.execute("SELECT pg_advisory_xact_lock(hashtext(%s))", (f"{db_util.TENANT}:member_web",))
        reports = [pool.submit(self._http, "POST", "/api/reports", json.dumps({"content_text": f"A fictional lamp is out, {n}."})) for n in range(THREADS)]
        with psycopg.connect(db_util.DSN, autocommit=True) as watch:
            until = time.monotonic() + 120
            while watch.execute("SELECT count(*) FROM pg_locks WHERE locktype = 'advisory' AND NOT granted").fetchone()[0] < THREADS:
                self.assertLess(time.monotonic(), until, "not every report reached the lock")
                time.sleep(.2)
        self._taken_or_told(pool.submit(self._http, "POST", "/api/console/session/login",
                                        json.dumps({"handle": "dean-rivera", "password": "meridian-sandbox"})), reports)


if __name__ == "__main__":
    unittest.main()
