"""Ratify, revoke and claim leave the event loop while they wait on the database.

The three emergency-handoff POSTs are `async def` for one reason, the bounded
body read, and called blocking psycopg on the loop: one act waiting on the
database stopped every request in the process, `/healthz` included. The loop
also queued the acts behind one another, so giving them threads of their own makes
two acts in one process truly parallel for the first time; the database's own
locks must then pick the winner, and the other must be told the truth.

One real uvicorn in this process: one loop and real sockets, as deployed
(`TestClient` gives each concurrent call a loop of its own and cannot see any of
this). Every wait is a HELD lock: the time limits below are failure bounds and
no assertion depends on how long anything took.
"""
import http.client
import importlib
import json
import socket
import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from unittest.mock import patch
from uuid import uuid4

import uvicorn

from packages.spine.api.console_api import HANDOFF_ACT_THREADS
from packages.spine.tests import db_util
from packages.spine.tests.governed_handoff_common import (
    handoff_body, handoff_fold, handoff_isolated_store_fixture, handoff_login,
    handoff_ratify, handoff_web)
from packages.spine.triage import handoff

GATE = 62_5468          # this module's advisory lock: the test holds it, the acts wait on it
BOUND = 60              # a failure bound, never a measurement
UNCONFIRMED = {"code": "temporarily_unavailable", "message":
               "The result is not confirmed. Read or replay this request identifier."}
PERFORMERS = {"ratify": "ratify_artifact", "revoke": "revoke_artifact", "claim": "claim_handoff"}


class HandoffActsLeaveTheLoop(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")
        listener = socket.socket()
        listener.bind(("127.0.0.1", 0))
        cls.port = listener.getsockname()[1]
        server = uvicorn.Server(uvicorn.Config(cls.api.app, log_level="error", lifespan="off"))
        thread = threading.Thread(target=server.run, kwargs={"sockets": [listener]}, daemon=True)
        thread.start()

        def stop():
            server.should_exit = True
            thread.join(BOUND)
            listener.close()
        cls.addClassCleanup(stop)

    def setUp(self):
        self.pool = ThreadPoolExecutor(HANDOFF_ACT_THREADS + 2)
        self.addCleanup(self.pool.shutdown)

    # ── the apparatus ──────────────────────────────────────────────────────
    def _seat(self, handle="dean-rivera"):
        self.client.cookies.clear()
        reply = self.client.post("/api/console/session/login",
                                 json={"handle": handle, "password": "meridian-sandbox"})
        self.assertEqual(reply.status_code, 200, reply.text)
        return "; ".join(f"{c.name}={c.value}" for c in self.client.cookies.jar)

    def _second_seat(self):
        handle = "fictional-second-" + uuid4().hex[:8]
        self.conn.execute(
            "INSERT INTO spine.operators(tenant_id,handle,display_name,password_hash) "
            "VALUES(%s,%s,'Fictional Second',crypt('meridian-sandbox',gen_salt('bf')))",
            (db_util.TENANT, handle))
        return self._seat(handle)

    def _http(self, method, path, seat=None, body=None, timeout=BOUND):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=timeout)
        try:
            conn.request(method, path, None if body is None else json.dumps(body), {
                "content-type": "application/json", **({"cookie": seat} if seat else {})})
            reply = conn.getresponse()
            return reply.status, json.loads(reply.read())
        finally:
            conn.close()

    def _alive(self):
        try:
            return self._http("GET", "/healthz", timeout=10)
        except TimeoutError:
            return "no answer: the event loop is blocked"

    @contextmanager
    def _hold(self, act):
        """Hold the gate; `act` waits on it in the database, on its own
        connection. Yields the hand that opens it."""
        real = getattr(handoff, PERFORMERS[act])

        def held(conn, **kwargs):
            conn.execute("SELECT pg_advisory_lock_shared(%s)", (GATE,))
            conn.execute("SELECT pg_advisory_unlock_shared(%s)", (GATE,))
            return real(conn, **kwargs)
        with patch.object(handoff, PERFORMERS[act], held):
            self.conn.execute("SELECT pg_advisory_lock(%s)", (GATE,))
            try:
                yield lambda: self.conn.execute("SELECT pg_advisory_unlock(%s)", (GATE,))
            finally:
                self.conn.execute("SELECT pg_advisory_unlock_all()")

    def _until(self, what, sql, args):
        deadline = time.monotonic() + BOUND
        while time.monotonic() < deadline:
            got = self.conn.execute(sql, args).fetchone()[0]
            if got:
                return got
            time.sleep(0.02)
        self.fail(f"bound reached: {what}")

    def _waiting(self, count):
        """The backends of exactly `count` acts, all waiting on the held gate at one moment."""
        return self._until(
            f"{count} act(s) waiting in the database at once",
            "SELECT CASE WHEN count(*)=%s THEN array_agg(pid) END FROM pg_locks "
            "WHERE locktype='advisory' AND NOT granted AND objid=%s", (count, GATE))

    def _path_and_body(self, act):
        """A fresh lawful act: its path and body, the count of what it writes,
        and the refusal due to whoever comes second. On a campus of its own."""
        handoff_isolated_store_fixture(self)
        said = {"request_id": str(uuid4()), "reason": "Fictional safety exercise."}
        t = db_util.TENANT
        if act == "ratify":
            handoff_ratify(self)
            return ("/api/console/emergency-handoff/artifacts", handoff_body(self),
                    ("SELECT count(*) FROM spine.emergency_handoff_artifacts WHERE tenant_id=%s", (t,)),
                    "artifact_head_changed")
        if act == "revoke":
            _, artifact = handoff_ratify(self)
            return (f"/api/console/emergency-handoff/artifacts/{artifact['artifact_id']}/revoke", said,
                    ("SELECT count(*) FROM spine.emergency_handoff_revocations WHERE tenant_id=%s", (t,)),
                    "artifact_already_revoked")
        _, card = handoff_web(self)     # no standing artifact here, so no owner yet: anyone may claim
        handoff_fold(self)
        episode = self.conn.execute(
            "INSERT INTO spine.emergency_handoffs(tenant_id,card_id) VALUES(%s,%s) RETURNING episode_id",
            (t, card)).fetchone()[0]
        return (f"/api/console/emergency-handoffs/{episode}/claim", said,
                ("SELECT count(*) FROM spine.emergency_handoffs h, jsonb_object_keys(h.claim_requests) "
                 "WHERE h.tenant_id=%s AND h.episode_id=%s", (t, episode)), "already_owned")

    def _count(self, query):
        return self.conn.execute(*query).fetchone()[0]

    # ── the witnesses ──────────────────────────────────────────────────────
    def test_the_process_still_answers_while_an_act_waits_on_the_database(self):
        for act, ok in (("ratify", 201), ("revoke", 200), ("claim", 200)):
            with self.subTest(act=act):
                path, body, written, _ = self._path_and_body(act)
                seat, before = self._seat(), self._count(written)
                with self._hold(act) as release:
                    reply = self.pool.submit(self._http, "POST", path, seat, body)
                    self._waiting(1)
                    alive = self._alive()
                    self._waiting(1)            # and the act was still waiting when it answered
                    release()
                    self.assertEqual(alive, (200, {"status": "up"}))
                    self.assertEqual(reply.result()[0], ok, reply.result())
                    self.assertEqual(self._count(written), before + 1)

    def test_two_acts_at_the_same_moment_have_one_winner_and_the_other_is_told_the_truth(self):
        for act in PERFORMERS:
            with self.subTest(act=act):
                path, body, written, refusal = self._path_and_body(act)
                other, before = {**body, "request_id": str(uuid4())}, self._count(written)
                seats = self._seat(), self._second_seat()
                with self._hold(act) as release:
                    sent = [self.pool.submit(self._http, "POST", path, seat, said)
                            for seat, said in zip(seats, (body, other))]
                    self._waiting(2)            # truly parallel: the loop used to let in one
                    release()
                    got = [reply.result() for reply in sent]
                    won = [i for i, (status, _) in enumerate(got) if status in (200, 201)]
                    self.assertEqual(len(won), 1, got)
                    status, said = got[1 - won[0]]
                    # Refused for its own reason, or not confirmed (it met the
                    # winner's lock past the 250 ms bound): never told it succeeded.
                    self.assertIn((status, said["detail"]["code"]),
                                  {(409, refusal), (503, "temporarily_unavailable")})
                    self.assertEqual(self._count(written), before + 1)
                    # Replayed, as the 503 asks: the loser's is refused, the winner's its own.
                    replayed = [self._http("POST", path, seat, said)
                                for seat, said in zip(seats, (body, other))]
                    self.assertEqual(replayed[won[0]][0], 200)
                    self.assertEqual((replayed[1 - won[0]][0], replayed[1 - won[0]][1]["detail"]["code"]),
                                     (409, refusal))
                    self.assertEqual(self._count(written), before + 1)

    def test_a_claim_that_meets_the_winners_held_lock_is_told_it_is_not_confirmed(self):
        """The winner is stopped inside its transaction, holding the card's row
        lock, until the loser has been answered: no timing decides who meets whom."""
        path, body, written, refusal = self._path_and_body("claim")
        seats = self._seat(), self._second_seat()
        other = {**body, "request_id": str(uuid4())}
        holding, let_go, real = threading.Event(), threading.Event(), handoff._actor
        self.addCleanup(let_go.set)

        def stopped(cur, *args, **kwargs):
            holding.set()
            let_go.wait(BOUND)
            return real(cur, *args, **kwargs)
        with patch.object(handoff, "_actor", stopped):
            winner = self.pool.submit(self._http, "POST", path, seats[0], body)
            self.assertTrue(holding.wait(BOUND))
            try:
                loser = self._http("POST", path, seats[1], other, timeout=20)
            except TimeoutError:
                loser = "no answer: the event loop is blocked"
            still_open = not winner.done()
            let_go.set()
            won = winner.result()
        self.assertEqual(loser, (503, {"detail": UNCONFIRMED}))
        self.assertTrue(still_open)
        self.assertEqual(won[0], 200, won)
        self.assertEqual(self._count(written), 1)
        status, said = self._http("POST", path, seats[1], other)
        self.assertEqual((status, said["detail"]["code"]), (409, refusal))
        self.assertEqual(self._count(written), 1)

    def test_a_client_that_leaves_in_the_middle_leaves_one_finished_act_and_no_connection(self):
        for act in PERFORMERS:
            with self.subTest(act=act):
                path, body, written, _ = self._path_and_body(act)
                seat, before, raw = self._seat(), self._count(written), json.dumps(body).encode()
                with self._hold(act) as release:
                    gone = socket.create_connection(("127.0.0.1", self.port))
                    gone.sendall(f"POST {path} HTTP/1.1\r\nhost: fictional.example.edu\r\ncookie: {seat}\r\n"
                                 f"content-type: application/json\r\ncontent-length: {len(raw)}\r\n\r\n".encode() + raw)
                    backend = self._waiting(1)[0]
                    gone.close()
                    alive = self._alive()       # the loop has turned since: it has seen the client go
                    release()
                    self._until("the act's own connection closed",
                                "SELECT NOT EXISTS(SELECT 1 FROM pg_stat_activity WHERE pid=%s)", (backend,))
                    self.assertEqual(alive, (200, {"status": "up"}))
                    self.assertEqual(self._count(written), before + 1)
                    self.assertEqual(self._http("POST", path, seat, body)[0], 200)   # her replay reads it back
                    self.assertEqual(self._count(written), before + 1)

    def test_an_act_that_finds_no_thread_free_is_refused_at_once_and_its_replay_is_performed(self):
        """Every thread of the acts' own is held in the database, so an act that
        waited for one could not be answered before the test lets them go."""
        for act in PERFORMERS:
            with self.subTest(act=act):
                path, body, written, _ = self._path_and_body(act)
                seat, before = self._seat(), self._count(written)
                holder = "claim" if act != "claim" else "revoke"
                nothing = {"claim": f"/api/console/emergency-handoffs/{uuid4()}/claim",
                           "revoke": f"/api/console/emergency-handoff/artifacts/{uuid4()}/revoke"}[holder]
                with self._hold(holder) as release:
                    taken = [self.pool.submit(self._http, "POST", nothing, seat, {
                        "request_id": str(uuid4()), "reason": "Fictional safety exercise."})
                        for _ in range(HANDOFF_ACT_THREADS)]
                    self._waiting(HANDOFF_ACT_THREADS)
                    refused = self._http("POST", path, seat, body)
                    self._waiting(HANDOFF_ACT_THREADS)      # none had come free when it was answered
                    at_refusal = self._count(written)
                    release()
                    self.assertEqual(refused, (503, {"detail": UNCONFIRMED}))
                    self.assertEqual(at_refusal, before)
                    self.assertEqual({reply.result()[0] for reply in taken}, {404})
                self.assertEqual(self._count(written), before)      # and it was not performed later
                self.assertIn(self._http("POST", path, seat, body)[0], (200, 201))
                self.assertEqual(self._count(written), before + 1)


if __name__ == "__main__":
    unittest.main()
