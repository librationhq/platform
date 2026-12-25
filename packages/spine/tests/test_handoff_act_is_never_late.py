"""An emergency-handoff act is never performed after its sender has given up.

An act begins at the moment its whole body has been read from a sender who is
still connected, or it does not happen: `read_bounded_body` raises
`ClientDisconnect` for one who has gone. An act that must then wait for a worker
thread breaks that. With all 40 shared threads busy its sender leaves, is told
nothing, and a ratification, a revocation or the ownership of an emergency is
performed later. The acts therefore have threads of their own and never wait for
one. Written by the attacker of the pull request that moved them off the loop.

One real uvicorn in this process, as in `test_handoff_off_loop`. Every wait is a
held lock: the 40 threads are held by 40 synchronous hand-off reads that wait on
an advisory lock this test holds, and are counted in `pg_locks`. The time limits
are failure bounds; no assertion depends on how long anything took.
"""
import http.client
import importlib
import json
import socket
import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
from uuid import uuid4

import uvicorn

from packages.spine.tests import db_util
from packages.spine.tests.governed_handoff_common import (
    handoff_body, handoff_fold, handoff_isolated_store_fixture, handoff_ratify, handoff_web)
from packages.spine.triage import handoff

GATE = 73_3898          # this module's advisory lock: the test holds it, 40 reads wait on it
BOUND = 90              # a failure bound, never a measurement
THREADS = 40            # anyio's default limiter, which the product does not change


class AnActThatWaitsForAThread(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")
        cls.console = importlib.import_module("packages.spine.api.console_api")
        listener = socket.socket()
        listener.bind(("127.0.0.1", 0))
        cls.port = listener.getsockname()[1]
        cls.server = uvicorn.Server(uvicorn.Config(cls.api.app, log_level="error", lifespan="off"))
        thread = threading.Thread(target=cls.server.run, kwargs={"sockets": [listener]}, daemon=True)
        thread.start()

        def stop():
            cls.server.should_exit = True
            thread.join(BOUND)
            listener.close()
        cls.addClassCleanup(stop)

    def setUp(self):
        self.pool = ThreadPoolExecutor(THREADS + 4)
        self.addCleanup(self.pool.shutdown)

    # ── the apparatus ──────────────────────────────────────────────────────
    def _seat(self):
        self.client.cookies.clear()
        reply = self.client.post("/api/console/session/login",
                                 json={"handle": "dean-rivera", "password": "meridian-sandbox"})
        self.assertEqual(reply.status_code, 200, reply.text)
        return "; ".join(f"{c.name}={c.value}" for c in self.client.cookies.jar)

    def _get(self, path, seat):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=BOUND)
        try:
            conn.request("GET", path, None, {"cookie": seat})
            reply = conn.getresponse()
            reply.read()
            return reply.status
        finally:
            conn.close()

    def _until(self, what, probe):
        deadline = time.monotonic() + BOUND
        while time.monotonic() < deadline:
            got = probe()
            if got:
                return got
            time.sleep(0.02)
        self.fail(f"bound reached: {what}")

    def _count(self, query):
        return self.conn.execute(*query).fetchone()[0]

    def _connections(self):
        for _ in range(100):
            try:
                return set(self.server.server_state.connections)
            except RuntimeError:        # the set changed while it was copied
                continue
        self.fail("the server's connections could not be read")

    def _act(self, act):
        """A fresh lawful act on a campus of its own: its path, its body, and the count of what it writes."""
        handoff_isolated_store_fixture(self)
        said = {"request_id": str(uuid4()), "reason": "Fictional safety exercise."}
        t = db_util.TENANT
        if act == "ratify":
            handoff_ratify(self)
            return ("/api/console/emergency-handoff/artifacts", handoff_body(self),
                    ("SELECT count(*) FROM spine.emergency_handoff_artifacts WHERE tenant_id=%s", (t,)))
        if act == "revoke":
            _, artifact = handoff_ratify(self)
            return (f"/api/console/emergency-handoff/artifacts/{artifact['artifact_id']}/revoke", said,
                    ("SELECT count(*) FROM spine.emergency_handoff_revocations WHERE tenant_id=%s", (t,)))
        _, card = handoff_web(self)     # no standing artifact here, so no owner yet: anyone may claim
        handoff_fold(self)
        episode = self.conn.execute(
            "INSERT INTO spine.emergency_handoffs(tenant_id,card_id) VALUES(%s,%s) RETURNING episode_id",
            (t, card)).fetchone()[0]
        return (f"/api/console/emergency-handoffs/{episode}/claim", said,
                ("SELECT count(*) FROM spine.emergency_handoffs WHERE tenant_id=%s AND episode_id=%s "
                 "AND owner_operator_id IS NOT NULL", (t, episode)))

    # ── the witness ────────────────────────────────────────────────────────
    def _sent_then_left(self, act):
        """Her act is read whole while she is connected and every thread is taken; she
        leaves; the threads come free. Returns what was written (before she sent it,
        when she left, at the end)."""
        path, body, written = self._act(act)
        seat, raw = self._seat(), json.dumps(body).encode()
        reading, read, handed = threading.Event(), threading.Event(), threading.Event()
        real_read, real_artifact = self.console.read_bounded_body, handoff.read_artifact

        async def watched_read(req, **kwargs):
            reading.set()
            try:
                return await real_read(req, **kwargs)
            finally:
                read.set()

        def held_read(conn, **kwargs):
            """A synchronous hand-off read that keeps its worker thread while the gate is held."""
            conn.execute("SELECT pg_advisory_lock_shared(%s)", (GATE,))
            conn.execute("SELECT pg_advisory_unlock_shared(%s)", (GATE,))
            return real_artifact(conn, **kwargs)

        patches = [patch.object(self.console, "read_bounded_body", watched_read),
                   patch.object(handoff, "read_artifact", held_read)]
        real_pool = getattr(self.console, "run_in_threadpool", None)
        if real_pool is not None:      # absent where the loop itself runs the act

            async def watched_pool(fn, *args, **kwargs):
                handed.set()
                return await real_pool(fn, *args, **kwargs)
            patches.append(patch.object(self.console, "run_in_threadpool", watched_pool))
        for p in patches:
            p.start()
        self.conn.execute("SELECT pg_advisory_lock(%s)", (GATE,))
        sender, reads = None, []
        try:
            before = self._count(written)

            # Her act arrives while threads are free: its session is witnessed, its seat
            # is checked, and the route waits for the last byte of its body.
            known = self._connections()
            sender = socket.create_connection(("127.0.0.1", self.port))
            sender.sendall(f"POST {path} HTTP/1.1\r\nhost: fictional.example.edu\r\ncookie: {seat}\r\n"
                           f"content-type: application/json\r\ncontent-length: {len(raw)}\r\n\r\n".encode()
                           + raw[:-1])
            self.assertTrue(reading.wait(BOUND), "the route never began to read its body")
            hers = self._until("her connection in the server", lambda: [
                c for c in self._connections() - known
                if c.transport.get_extra_info("peername")[1] == sender.getsockname()[1]])[0]

            # Every worker thread is then taken, and seen taken in the database.
            reads = [self.pool.submit(self._get, f"/api/console/emergency-handoff/artifacts/{uuid4()}", seat)
                     for _ in range(THREADS)]
            self._until("40 reads, each holding a worker thread", lambda: self.conn.execute(
                "SELECT count(*)=%s FROM pg_locks WHERE locktype='advisory' AND NOT granted AND objid=%s",
                (THREADS, GATE)).fetchone()[0])

            # The whole body is read from a sender who is still there.
            sender.sendall(raw[-1:])
            self.assertTrue(read.wait(BOUND), "the body was never read")
            if real_pool is not None:
                self.assertTrue(handed.wait(BOUND), "the act was never handed to the thread pool")
            else:
                sender.settimeout(BOUND)   # the loop performed it at once, and she is told
                self.assertIn(sender.recv(15)[9:12], (b"200", b"201"))

            # She leaves, and the server sees her go, while every thread is still held.
            at_leave = self._count(written)
            sender.close()
            self._until("the server saw her leave", lambda: hers not in self._connections())
            self.assertEqual(self._count(written), at_leave)

            # The threads come free: whatever was waiting for one can run now. The count
            # is read when the server has no request left in hand, so nothing that could
            # still perform her act is running.
            self.conn.execute("SELECT pg_advisory_unlock(%s)", (GATE,))
            for reply in reads:
                reply.result(BOUND)
            self._until("the server has no request left in hand", lambda: not self.server.server_state.tasks)
            return before, at_leave, self._count(written)
        finally:
            self.conn.execute("SELECT pg_advisory_unlock_all()")
            for reply in reads:
                try:
                    reply.result(BOUND)
                except Exception:
                    pass
            if sender is not None:
                sender.close()
            for p in patches:
                p.stop()

    def test_an_act_whose_sender_left_while_it_waited_for_a_thread_is_not_performed_later(self):
        for act in ("ratify", "revoke", "claim"):
            with self.subTest(act=act):
                before, at_leave, at_end = self._sent_then_left(act)
                # Nothing of hers may happen once she is gone: nobody is there to be told.
                self.assertEqual(
                    at_end - at_leave, 0,
                    f"the {act} was performed after its sender had left and been told nothing "
                    f"(records before she sent it: {before}; when she left: {at_leave}; at the end: {at_end})")


if __name__ == "__main__":
    unittest.main()
