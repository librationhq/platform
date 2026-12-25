"""A database that accepts connections and never replies.

Two failures of one outage. `/healthz` was a plain `def`, so it needed one of
the process's worker threads: with every one of them waiting on the silent
database the load balancer was told a live process is dead. And each of those
waits lasted psycopg's own 130 s, so the threads did not come back. A bound also
turns away a slow but live database, so which door has one, and how long, is held
here door by door.

The database here is a SOCKET THAT ACCEPTS AND NEVER REPLIES: the hang is held by
construction, and "every thread is waiting" is a count of the connections it has
accepted. The limits below are failure bounds; nothing asserts how long a thing
took. No database is needed.
"""
import http.client
import importlib
import json
import os
import socket
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

import psycopg
import uvicorn

from packages.spine.api import connect_bound as bound
from packages.spine.api import ask_door, console_api, receipt_door
from packages.spine.notify.send import email_stop_token

THREADS = 40            # anyio's worker threads; `setUpClass` checks the running loop's own number
BOUND = 90              # a failure bound, under psycopg's 130 s
TENANT = "00000000-0000-4000-8000-000000000001"
REPORT = "00000000-0000-4000-8000-0000000000aa"


class SilentDatabase:
    """Accepts every connection and never sends a byte."""

    def __init__(self):
        self.listener = socket.create_server(("127.0.0.1", 0), backlog=128)
        self.held, self.more = [], threading.Condition()
        self.dsn = f"postgresql://fictional:x@127.0.0.1:{self.listener.getsockname()[1]}/fictional"
        threading.Thread(target=self._accept, daemon=True).start()

    def _accept(self):
        while True:
            try:
                conn, _ = self.listener.accept()
            except OSError:
                return
            with self.more:
                self.held.append(conn)
                self.more.notify_all()

    def holding(self, count):
        with self.more:
            return self.more.wait_for(lambda: len(self.held) >= count, BOUND)

    def close(self):
        self.listener.close()
        with self.more:
            for conn in self.held:
                conn.close()


class HungDatabase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.api = importlib.import_module("packages.spine.api.app")
        listener = socket.create_server(("127.0.0.1", 0), backlog=128)
        cls.port = listener.getsockname()[1]
        server = uvicorn.Server(uvicorn.Config(cls.api.app, log_level="critical", lifespan="off"))
        thread = threading.Thread(target=server.run, kwargs={"sockets": [listener]}, daemon=True)
        thread.start()

        def stop():
            server.should_exit = True
            thread.join(BOUND)
            listener.close()
        cls.addClassCleanup(stop)

    def setUp(self):
        self.db = SilentDatabase()
        self.pool = ThreadPoolExecutor(THREADS + 8)
        self.addCleanup(self.pool.shutdown)
        self.addCleanup(self.db.close)      # first: a request still waiting is let go
        env = patch.dict(os.environ, SPINE_DATABASE_URL=self.db.dsn, SPINE_TENANT_ID=TENANT,
                         SPINE_SESSION_SECRET="fictional-secret")
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop("PGCONNECT_TIMEOUT", None)

    def _http(self, method, path, body=None, kind="application/json", timeout=BOUND):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=timeout)
        try:
            conn.request(method, path, body, {"content-type": kind, "accept": "text/html, application/json"})
            reply = conn.getresponse()
            return reply.status, reply.read().decode()
        except TimeoutError:
            return "no answer", ""
        finally:
            conn.close()

    def test_the_load_balancer_is_answered_while_every_thread_waits_on_the_database(self):
        os.environ["PGCONNECT_TIMEOUT"] = "3600"    # the operator's own bound wins: held until let go
        waiting = [self.pool.submit(self._http, "GET", "/api/intake/safety-posture") for _ in range(THREADS)]
        self.assertTrue(self.db.holding(THREADS), "not every worker thread reached the database")
        status, body = self._http("GET", "/healthz", timeout=10)
        self.assertFalse(any(reply.done() for reply in waiting))    # all of them, still waiting
        self.db.close()
        self.assertEqual((status, body), (200, '{"status":"up"}'))
        self.assertEqual({reply.result()[0] for reply in waiting}, {200})

    def _doors(self):
        receipt = receipt_door.token(TENANT, REPORT)
        form = "application/x-www-form-urlencoded"
        stop = f"/stop-email/{email_stop_token(TENANT, REPORT)}"
        read = {
            "receipt": ("GET", f"/r/{receipt}"),
            "notice": ("GET", f"/n/{REPORT}"),
            "ask": ("GET", "/ask"),
            "posture": ("GET", "/api/intake/safety-posture"),
        }
        sent = {
            "report": ("POST", "/api/reports", json.dumps({"content_text": "A fictional lamp is out."})),
            "appeal": ("POST", "/api/reports", json.dumps(
                {"content_text": "A fictional lamp is still out.", "reporter_ref": "fictional@example.test",
                 "appeal": {"where": "Fictional hall"}})),
            "contest": ("POST", f"/r/{receipt}", "why=The+lamp+is+still+out", form),
            "answer": ("POST", f"/n/{REPORT}/yes", "", form),
            "asked": ("POST", "/ask", "words=What+is+held+about+me", form),
            "asked, reported": ("POST", "/ask/report", "words=A+fictional+lamp+is+out", form),
            "stop email": ("POST", stop, "", form),
        }

        def text(words, **ids):
            return ("POST", "/webhooks/sms/inbound",
                    json.dumps({"from_number": "+15555550142", "body": words, **ids}))
        unwatched = {
            "text": text("A fictional lamp is out."),
            "text, identified": text("A fictional lamp is out.", carrier_message_id="fictional-1"),
            "text STOP": text("STOP"),
            "text STOP ALL": text("STOP ALL"),
            "email event": ("POST", "/webhooks/email/events",
                            json.dumps({"provider_ref": "fictional-1", "event": "delivery"})),
            "deflection seal": ("POST", f"/api/reports/{REPORT}/deflection-rendered", json.dumps(
                {"render_token": receipt_door.token(TENANT, REPORT, domain=self.api._RENDER_DOMAIN)})),
        }
        return read, sent, unwatched

    def test_each_door_waits_as_long_as_was_decided_for_it(self):
        """A bound refuses a slow but live database too, so it is given only
        where a person is told and can try again; what nobody is watching keeps
        psycopg's own wait. The text and email doors must never be bounded."""
        read, sent, unwatched = self._doors()
        waits = []

        def refused(_dsn, **kwargs):
            waits.append(kwargs.get("connect_timeout"))
            raise psycopg.OperationalError("fictional refusal")
        with patch.object(psycopg, "connect", refused):
            for expected, doors in ((bound.CONNECT_SECONDS, read), (bound.SEND_SECONDS, sent), (None, unwatched)):
                for door, call in doors.items():
                    with self.subTest(door=door):
                        waits.clear()
                        self._http(*call)
                        self.assertEqual(waits, [expected])

    def test_each_member_door_answers_while_the_database_is_still_silent_and_claims_nothing(self):
        """The database never replies and is never let go, so any answer at all
        is the bound's; and no answer says a thing was received or recorded."""
        read, sent, _ = self._doors()
        doors = {**read, **sent}

        def ask():
            replies = {door: self.pool.submit(self._http, *call) for door, call in doors.items()}
            return {door: reply.result() for door, reply in replies.items()}
        got = ask()
        self.assertGreaterEqual(len(self.db.held), len(doors))      # each did reach the database
        self.assertEqual({door: status for door, (status, _) in got.items()}, {
            "receipt": 503, "notice": 500, "ask": 503, "posture": 200,
            "report": 500, "appeal": 500, "contest": 503, "answer": 500, "asked": 503,
            "asked, reported": 503, "stop email": 500})
        self.assertEqual({got[door][1] for door in ("report", "appeal")}, {"Internal Server Error"})
        for door in ("receipt", "contest", "notice", "answer", "stop email"):
            self.assertIn(receipt_door.UNAVAILABLE, got[door][1], door)
        # The posture read fails toward the emergency line, as for any outage.
        self.assertEqual(json.loads(got["posture"][1]), {"elevate_safety_line": True})
        # A wait that ran out reads, on every door, as a refused connection does.
        self.db.listener.close()
        self.assertEqual(ask(), got)

    def test_the_three_connect_sites_carry_the_bound_and_the_operators_own_bound_wins(self):
        sites = {"app": (self.api._conn, bound.CONNECT_SECONDS),
                 "console": (lambda: console_api._open_raw_conn(TENANT), bound.SEND_SECONDS),
                 "ask": (lambda: ask_door._conn(TENANT), bound.CONNECT_SECONDS)}
        plain = "postgresql://fictional@db.example.edu/fictional"
        cases = (
            ("nothing named", plain, None, None),
            ("the DSN, as a URL", plain + "?connect_timeout=30", None, {}),
            ("the DSN, as pairs", "host=db.example.edu connect_timeout=0", None, {}),
            ("the environment", plain, "30", {}),
        )
        for site, (opened, seconds) in sites.items():
            for named, dsn, env, expected in cases:
                with self.subTest(site=site, named=named), \
                        patch.dict(os.environ, SPINE_DATABASE_URL=dsn,
                                   **({"PGCONNECT_TIMEOUT": env} if env else {})), \
                        patch.object(psycopg, "connect") as connect:
                    with opened():
                        pass
                    connect.assert_called_once_with(
                        dsn, autocommit=True, **({"connect_timeout": seconds} if expected is None else expected))


if __name__ == "__main__":
    unittest.main()
