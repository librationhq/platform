"""A database that accepts connections and never replies, and how long each route
waits for it.

Two failures of one outage. `/healthz` was a plain `def`, so it needed one of
the process's worker threads: with every one of them waiting on the silent
database the load balancer was told a live process is dead. And each of those
waits lasted psycopg's own 130 s, so the threads did not come back. A limit also
turns away a slow but live database, at every press, so only reading has one: every
route of the app is walked here, and what a person or a carrier sends must wait at
least as long as psycopg alone would.

The database here is a SOCKET THAT ACCEPTS AND NEVER REPLIES: the hang is held by
construction, and "every thread is waiting" is a count of the connections it has
accepted. The limits below are failure bounds; nothing asserts how long a thing
took. No database is needed.
"""
import asyncio
import http.client
import importlib
import inspect
import json
import os
import re
import socket
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

import psycopg
import uvicorn
from fastapi.routing import iter_route_contexts
from fastapi.testclient import TestClient
from psycopg.conninfo import conninfo_to_dict, timeout_from_conninfo

from packages.spine.api import connect_bound as bound
from packages.spine.api import ask_door, console_api, receipt_door, session
from packages.spine.notify.send import email_stop_token

THREADS = 40            # anyio's worker threads; `setUpClass` checks the running loop's own number
BOUND = 90              # a failure bound, under psycopg's 130 s
TENANT = "00000000-0000-4000-8000-000000000001"
REPORT = "00000000-0000-4000-8000-0000000000aa"
COMMAND = "01890000-0000-7000-8000-0000000000aa"
FORM = "application/x-www-form-urlencoded"

#: GET, and still not limited: an act cannot be made without it.
IN_FRONT_OF_AN_ACT = {
    "/api/console/session/whoami", "/api/console/send-posture", "/api/console/send-posture/serious-event",
    "/stop-email/{token}", "/ask"}
#: GET, and no connection seen in this walk. The provider's callback has its own test:
#: `test_session_connect_timeout`.
NO_CONNECTION = {
    "/openapi.json", "/docs", "/docs/oauth2-redirect", "/redoc", "/healthz",
    "/api/console/session/oidc/start", "/api/console/session/oidc/callback"}
#: Bodies the schema alone does not give: (what is sent, its content type).
REASON = {"reason": "Fictional."}
SENT = {
    "/api/console/retention/policies/proposals": {**REASON, "policy_ref": "fictional-policy", "retention_seconds": 86400},
    "/api/console/retention/policies/proposals/{proposal_id}/co-sign": {**REASON, "expected_commitment": "0" * 64},
    "/api/console/retention/policies/proposals/{proposal_id}/refuse": REASON,
    "/api/console/retention/policies/proposals/{proposal_id}/revoke": REASON,
    "/api/console/retention/legal-holds": {**REASON, "scope": {"kind": "tenant"}},
    "/api/console/retention/legal-holds/{hold_id}/lift": REASON,
    "/api/console/retention/clocks/{clock_id}/pause": {**REASON, "cause": "discovery"},
    "/api/console/retention/clocks/{clock_id}/resume": REASON,
    "/ask": "words=What+is+held+about+me", "/ask/report": "words=A+fictional+lamp+is+out",
    "/r/{receipt}": "why=The+lamp+is+still+out", "/n/{token}/{word}": "", "/stop-email/{token}": "",
}
NAMED = {"assignee_ref": "dean-rivera", "primary_ref": "dean-rivera", "primary_endpoint": "+12015550142",
         "from_number": "+12015550142", "event": "delivery", "expiry": "2099-01-01T00:00:00Z"}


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

    def _http(self, method, path, body=None, kind="application/json", timeout=BOUND, **headers):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=timeout)
        try:
            conn.request(method, path, body, {
                "content-type": kind, "accept": "text/html, application/json", **headers})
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

    def _sent(self, path):
        """What a person or a carrier sends to a route, and its content type."""
        if path in SENT:
            body = SENT[path]
            return (body, FORM) if type(body) is str else (json.dumps(body), "application/json")
        doc = self.api.app.openapi()

        def value(schema, name=""):
            while "$ref" in schema:
                schema = doc["components"]["schemas"][schema["$ref"].rsplit("/", 1)[1]]
            if name in NAMED:
                return NAMED[name]
            if "enum" in schema:
                return schema["enum"][0]
            if "anyOf" in schema:
                return value(schema["anyOf"][0], name)
            if schema["type"] == "object":
                return {key: value(schema["properties"][key], key) for key in schema.get("required", ())}
            return {"array": [], "boolean": True, "integer": schema.get("minimum", 1), "string": (
                REPORT if schema.get("format") == "uuid" or name.endswith("_id") else "Fictional words.")}[schema["type"]]
        (act,) = (act for method, act in doc["paths"][path].items() if method != "get")
        if "requestBody" not in act:
            return "{}", "application/json"
        body = value(act["requestBody"]["content"]["application/json"]["schema"])
        if "render_token" in body:
            body["render_token"] = receipt_door.token(TENANT, REPORT, domain=self.api._RENDER_DOMAIN)
        return json.dumps(body), "application/json"

    def _walk(self):
        """The limit in force on every connection each route opens, by (method, path): an act
        opens up to three, one after the other. So each route is asked up to three times: as a
        browser sends it, where the first connection is the session's; with the session
        answered, where it is the seat check's; and with that answered too, where it is
        the route's own. psycopg says what is in force: the keyword, the connection
        string and the environment together."""
        waits = []

        def refused(dsn, **kwargs):
            waits.append(timeout_from_conninfo(conninfo_to_dict(dsn, **kwargs)))
            raise psycopg.OperationalError("fictional refusal")

        def guards(dependant):
            for part in dependant.dependencies:
                if part.call is session.require_operator or "operator" in inspect.signature(part.call).parameters:
                    yield part.call
                yield from guards(part)
        operator = session.WitnessedOperator(operator_id=REPORT, handle="dean-rivera", display_name="Dean Rivera",
                                             tenant_id=TENANT, campus="Meridian Ridge")
        cookie = f"{session.SESSION_COOKIE}={session.mint_token(REPORT, TENANT)}"
        values = {"receipt": receipt_door.token(TENANT, REPORT), "word": "yes", "audience_idx": "0"}
        seen = {}
        with patch.object(psycopg, "connect", refused), patch.dict(self.api.app.dependency_overrides):
            for route in iter_route_contexts(self.api.app.routes):
                known = values | ({"token": email_stop_token(TENANT, REPORT)} if route.path.startswith("/stop") else {})
                path = re.sub(r"{(\w+)}", lambda name: known.get(name[1], REPORT), route.path)
                checks = frozenset(guards(route.dependant)) if getattr(route, "dependant", None) else frozenset()
                for method in route.methods:
                    body, kind = (None, "application/json") if method in ("GET", "HEAD") else self._sent(route.path)
                    waits.clear()
                    for answered in dict.fromkeys((frozenset(), checks & {session.require_operator}, checks)):
                        self.api.app.dependency_overrides.clear()
                        self.api.app.dependency_overrides.update(dict.fromkeys(answered, lambda: operator))
                        reached = len(waits)
                        self._http(method, path, body, kind, cookie=cookie, **{"x-command-id": COMMAND})
                    seen[method, route.path] = list(waits), len(waits) > reached
        return seen

    def test_only_reading_has_a_limit_on_every_route(self):
        """A route that is not GET or HEAD sends something: a limit there refuses a slow
        but live database at every press. A new route is walked too, and fails here
        until the connection it opens itself was seen."""
        own = timeout_from_conninfo({})
        seen = self._walk()
        sent = {route: waits for route, waits in seen.items() if route[0] not in ("GET", "HEAD")}
        self.assertGreater(len(sent), 50)
        self.assertEqual([route for route, (_, itself) in sent.items() if not itself], [], "its own connection was never seen")
        self.assertEqual({route: waits for route, (waits, _) in sent.items()
                          if min(waits) < own}, {}, "waits shorter than psycopg alone")
        # A carrier's message cannot be pressed again: its one connection is tried twice.
        self.assertEqual({path: waits for (_, path), (waits, _) in sent.items() if path.startswith("/webhooks/")},
                         dict.fromkeys(("/webhooks/sms/inbound", "/webhooks/email/events"), [own, own]))
        self.assertEqual(sent["POST", "/api/reports"][0], [own])
        self.assertEqual({path: set(waits) for (method, path), (waits, _) in seen.items() if method in ("GET", "HEAD")}, {
            path: set() if path in NO_CONNECTION else {own} if path in IN_FRONT_OF_AN_ACT
            else {bound.CONSOLE_SECONDS if path.startswith("/api/console/") else bound.PAGE_SECONDS}
            for method, path in seen if method in ("GET", "HEAD")})

    def test_a_prefix_the_host_puts_before_every_path_shortens_no_wait(self):
        waits = []

        def refused(dsn, **kwargs):
            waits.append(timeout_from_conninfo(conninfo_to_dict(dsn, **kwargs)))
            raise psycopg.OperationalError("fictional refusal")
        client = TestClient(self.api.app, root_path="/fictional", raise_server_exceptions=False,
                            cookies={session.SESSION_COOKIE: session.mint_token(REPORT, TENANT)})
        with patch.object(psycopg, "connect", refused):
            for path in ("/api/console/session/whoami", f"/stop-email/{email_stop_token(TENANT, REPORT)}",
                         "/ask", "/api/console/queue"):
                client.get("/fictional" + path)
        own = timeout_from_conninfo({})
        self.assertEqual(waits, [own, own, own, bound.CONSOLE_SECONDS])

    def test_the_wait_ends_with_its_request_also_when_the_request_fails(self):
        """A server gives each request a context of its own. A caller that awaits the app
        in one context must not carry a page's limit into what it does next."""
        seen = []

        async def fails(scope, receive, send):
            seen.append(bound._WAIT.get())
            raise RuntimeError("fictional failure")

        async def caller():
            with self.assertRaises(RuntimeError):
                await bound.ConnectWait(fails)({"type": "http", "method": "GET", "path": "/r/fictional"}, None, None)
            seen.append(bound._WAIT.get())
        asyncio.run(caller())
        self.assertEqual(seen, [(bound.PAGE_SECONDS, 1), (None, 1)])

    def test_each_reading_door_answers_while_the_database_is_still_silent_and_claims_nothing(self):
        """The database never replies and is never let go, so any answer at all is the
        limit's. A wait that ran out reads, on every door, as a refused connection does."""
        cookie = {"cookie": f"{session.SESSION_COOKIE}={session.mint_token(REPORT, TENANT)}"}
        doors = {"receipt": f"/r/{receipt_door.token(TENANT, REPORT)}", "notice": f"/n/{REPORT}",
                 "asked": f"/ask/{REPORT}", "posture": "/api/intake/safety-posture", "queue": "/api/console/queue"}

        def ask():
            replies = {door: self.pool.submit(self._http, "GET", path, **cookie) for door, path in doors.items()}
            return {door: reply.result() for door, reply in replies.items()}
        shorter = patch.object(bound, "CONSOLE_SECONDS", bound.PAGE_SECONDS)       # only to keep the test short
        shorter.start()
        self.addCleanup(shorter.stop)
        got = ask()
        self.assertGreaterEqual(len(self.db.held), len(doors))      # each did reach the database
        self.assertEqual({door: status for door, (status, _) in got.items()},
                         {"receipt": 503, "notice": 500, "asked": 503, "posture": 200, "queue": 500})
        for door in ("receipt", "notice"):
            self.assertIn(receipt_door.UNAVAILABLE, got[door][1], door)
        # The posture read fails toward the emergency line, as for any outage.
        self.assertEqual(json.loads(got["posture"][1]), {"elevate_safety_line": True})
        self.db.listener.close()
        self.assertEqual(ask(), got)

    def test_every_connect_site_carries_the_chosen_wait_and_the_operators_own_bound_wins(self):
        sites = {"app": self.api._conn, "console": lambda: console_api._open_raw_conn(TENANT),
                 "ask": lambda: ask_door._conn(TENANT), "session": session._conn}
        plain = "postgresql://fictional@db.example.edu/fictional"
        cases = (
            ("nothing named", plain, None, {"connect_timeout": bound.PAGE_SECONDS}),
            ("the DSN, as a URL", plain + "?connect_timeout=30", None, {}),
            ("the DSN, as pairs", "host=db.example.edu connect_timeout=0", None, {}),
            ("the environment", plain, "30", {}),
        )
        for site, opened in sites.items():
            with self.subTest(site=site, named="outside a request"), patch.object(psycopg, "connect") as connect:
                with opened():
                    pass
                connect.assert_called_once_with(self.db.dsn, autocommit=True)
            for named, dsn, env, expected in cases:
                for chosen, carried in (((bound.PAGE_SECONDS, 1), expected), ((None, 1), {})):
                    with self.subTest(site=site, named=named, chosen=chosen), \
                            patch.dict(os.environ, SPINE_DATABASE_URL=dsn,
                                       **({"PGCONNECT_TIMEOUT": env} if env else {})), \
                            patch.object(psycopg, "connect") as connect:
                        chose = bound._WAIT.set(chosen)
                        self.addCleanup(bound._WAIT.reset, chose)
                        with opened():
                            pass
                        connect.assert_called_once_with(dsn, autocommit=True, **carried)


if __name__ == "__main__":
    unittest.main()
