"""Which model calls without a usage report are counted with their whole prompt.

0117 names them: the provider had the request, and our clocks or a break in the stream ended it. A call that was refused
or never connected stays at one token. Otherwise calls nobody worked on use up the month's limit, and behind the limit no
report is read by the model.

The real client talks to a peer on loopback. The runner's clock and the client's clock both stand still until a scene
moves one of them at a named moment, so nothing here depends on how fast the computer is.
"""
from __future__ import annotations

from functools import partial
import http.client
from http.server import BaseHTTPRequestHandler
import json
import os
import pathlib
import socket
import socketserver
import struct
import sys
import threading
import unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from evals.tranche import probe_dag, u7_capture  # noqa: E402
from evals.tranche.run_tranche import route_in_force  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.test_pipeline import _claim  # noqa: E402
from packages.spine.understand import client, pipeline, router, spend  # noqa: E402
from packages.spine.understand.runs import Prompt  # noqa: E402

T = db_util.TENANT
PROMPT = Prompt("s" * 800, "u" * 4000)
WHOLE, ONE = (1200, 0, True), (1, 0, True)


class Clock:
    """Stands still until it is moved, and then far past every budget."""

    def __init__(self):
        self.now = 1000.0

    def monotonic(self):
        return self.now

    def move(self):
        self.now += 1000.0


class Provider(socketserver.ThreadingTCPServer):
    daemon_threads = True

    def __init__(self, handler, answer=None):
        super().__init__(("127.0.0.1", 0), handler)
        self.answer, self.requests, self.over = answer, [], threading.Event()
        threading.Thread(target=self.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True).start()

    def server_bind(self):
        if self.RequestHandlerClass is Mute:
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 4096)      # its buffer is soon full
        super().server_bind()

    def end(self):
        self.over.set()
        self.shutdown()
        self.server_close()


class Http(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        size = int(self.headers["content-length"])
        body = self.rfile.read(size)
        if len(body) == size:
            self.server.requests.append(json.loads(body))
            self.server.answer(self)


class Mute(socketserver.BaseRequestHandler):
    """Takes the connection, reads nothing and says nothing."""

    def handle(self):
        self.server.over.wait()


class NoTls(socketserver.BaseRequestHandler):
    def handle(self):
        self.request.recv(1)
        self.request.sendall(b"this is no TLS\r\n")


def silent(http_):
    http_.server.over.wait()


def hang_up(http_):
    pass


def says(status, *frames, then=hang_up):
    def answer(http_):
        http_.send_response(status)
        http_.end_headers()
        for frame in frames:
            http_.wfile.write(b"data: " + (frame if isinstance(frame, str) else json.dumps(frame)).encode() + b"\n\n")
        then(http_)
    return answer


def content(text):
    return {"choices": [{"index": 0, "delta": {"content": text}}]}


TEXT = content("x" * 400)
HANDSHAKE = {"choices": [{"index": 0, "delta": {"role": "assistant", "content": ""}}]}
OVERLOADED = {"type": "error", "error": {"type": "overloaded_error", "message": "fictional"}}
STARTED = {"type": "message_start", "message": {"usage": {"input_tokens": 9}}}


class Scene(unittest.TestCase):
    def setUp(self):
        db_util.start_db()
        self.addCleanup(db_util.stop_db)
        self.conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(self.conn.close)
        self.conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
        self.route = route_in_force(self.conn, None)
        self.enterContext(patch.dict(os.environ, {spec.key_env: "fictional" for spec in router.PROVIDERS.values()}))
        self.runner, self.client = Clock(), Clock()
        self.enterContext(patch.object(pipeline, "time", self.runner))
        self.enterContext(patch.object(client, "time", self.client))
        self.enterContext(patch.object(client, "_Watchdog", partial(client._Watchdog, clock=self.client.monotonic)))
        # The runner's clock stands still, so this is only how often it looks again.
        self.enterContext(patch.dict(pipeline.BUDGETS, first_progress_seconds=0.02))

    def provider(self, answer, handler=Http):
        provider = Provider(handler, answer)
        self.addCleanup(provider.end)
        return provider

    def before(self, owner, name, act):
        """`act` runs in the thread of the call, just before it does `name`."""
        original = getattr(owner, name)

        def wrapped(*args, **kwargs):
            act(*args)
            return original(*args, **kwargs)
        return patch.object(owner, name, wrapped)

    def when_asked(self, clock):
        """The whole request is out and the client begins to wait for the answer."""
        return self.before(http.client.HTTPConnection, "getresponse", lambda *_: clock.move())

    def real_call(self, port, *, name=None, tls=False):
        return router.build_call(
            provider=name or self.route.provider, model=self.route.model_id, first_progress_seconds=60.0,
            hard_timeout_seconds=60.0, max_tokens=64, host="127.0.0.1", port=port, tls=tls)

    def understand(self, call, prompt=PROMPT):
        self.card, = self.conn.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) RETURNING card_id", (T,)).fetchone()
        done = pipeline.run_pipeline(
            self.conn, tenant_id=T, card_id=str(self.card), call=call, prompts=lambda step, so_far: prompt,
            input_refs=["report:1"], taxonomy_release="issue-taxonomy/v0",
            model_for=lambda step: (self.route.model_id, self.route.model_version), provider=self.route.provider)
        # Why the client says it ended. The row withholds it, as it does all prose.
        self.detail = getattr(done["claims"]["u1"], "detail", None)
        return done

    def sealed(self):
        """What the first step of the last report sealed: tokens in, tokens out, estimated."""
        (*tokens, self.cause), = self.conn.execute(
            "SELECT tokens_in, tokens_out, tokens_estimated, output->>'cause' FROM spine.ai_runs "
            "WHERE card_id = %s AND step = 'u1'", (self.card,)).fetchall()
        return tuple(tokens)

    def ended(self):
        """The threads of the calls the runner gave up have ended too."""
        for thread in threading.enumerate():
            if thread.name.startswith("u-step-"):
                thread.join(60)
                self.assertFalse(thread.is_alive())


class OnlyCallsTheProviderTook(Scene):
    def test_a_call_that_NEVER_CONNECTED_stays_at_one_token(self):
        with socket.socket() as gone:
            gone.bind(("127.0.0.1", 0))
            closed = gone.getsockname()[1]
        no_name = patch.object(socket, "getaddrinfo", side_effect=socket.gaierror(8, "fictional: no such name"))
        no_tls = self.provider(None, NoTls).server_address[1]
        for name, port, tls, scene in (("connection refused", closed, False, patch.dict({}, {})),
                                       ("no such name", closed, False, no_name), ("no TLS", no_tls, True, patch.dict({}, {}))):
            with self.subTest(name), scene:
                self.understand(self.real_call(port, tls=tls))
                self.assertEqual((self.sealed(), self.cause), (ONE, "transport_error"), self.detail)

    def test_OUR_clock_ends_the_wait_while_the_client_still_CONNECTS(self):
        """No exception says so: the runner gives up while the thread still runs."""
        mute, release = self.provider(None, Mute).server_address[1], threading.Event()
        self.addCleanup(release.set)

        def slow_name(*_):
            self.runner.move()
            release.wait()

        with self.subTest("a slow name server"), self.before(socket, "getaddrinfo", slow_name):
            self.understand(self.real_call(mute))
            self.assertEqual((self.sealed(), self.cause), (ONE, "first_progress"))
        with self.subTest("the same through the evaluation's wrapper"), self.before(socket, "getaddrinfo", slow_name):
            self.understand(u7_capture.SourceCapture(self.real_call(mute), frozenset()))
            self.assertEqual((self.sealed(), self.cause), (ONE, "first_progress"))
        with (self.subTest("a TLS handshake nobody answers"),
              self.before(http.client.ssl.SSLContext, "wrap_socket", lambda *_: self.runner.move())):
            self.understand(self.real_call(mute, tls=True))
            self.assertEqual((self.sealed(), self.cause), (ONE, "first_progress"))

    def test_a_connection_that_comes_up_AFTER_we_gave_up(self):
        """The row keeps its one token, and the prompt is not sent any more: nobody waits for the answer."""
        provider, release = self.provider(says(200)), threading.Event()
        self.addCleanup(release.set)
        # A watchdog that is late must not matter: this one never fires.
        self.enterContext(patch.object(client, "_Watchdog", partial(client._Watchdog.func, clock=Clock().monotonic)))

        def slow_name(*_):
            self.runner.move()
            release.wait()
            self.client.move()

        with self.before(socket, "getaddrinfo", slow_name):
            self.understand(self.real_call(provider.server_address[1]))
            self.assertEqual((self.sealed(), self.cause), (ONE, "first_progress"))
            release.set()
            self.ended()
        provider.end()
        self.assertEqual(provider.requests, [])
        self.assertEqual(self.sealed(), ONE)

    def test_a_request_cut_in_the_middle_of_SENDING_stays_at_one_token(self):
        for whose in ("runner", "client"):
            provider = self.provider(None, Mute)

            def small_buffer(connection, *_):
                connection.sock.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 4096)
                getattr(self, whose).move()

            with self.subTest(whose), self.before(http.client.HTTPConnection, "request", small_buffer):
                # Far more than the buffers of both ends take.
                self.understand(self.real_call(provider.server_address[1]), Prompt("s", "u" * 1_000_000))
                self.assertEqual((self.sealed(), self.cause), (ONE, "first_progress" if whose == "runner" else "hard_timeout"))

    def test_a_REFUSED_call_stays_at_one_token_although_the_whole_prompt_had_left(self):
        for status in (400, 401, 429, 500, 529):
            with self.subTest(status=status):
                provider = self.provider(says(status))
                self.understand(self.real_call(provider.server_address[1]))
                request, = provider.requests
                self.assertEqual([m["content"] for m in request["messages"]], [PROMPT.system, PROMPT.user])
                self.assertEqual((self.sealed(), self.detail), (ONE, "ProviderHTTPError"))

    def test_an_answer_whose_stream_NEVER_BEGAN_stays_at_one_token(self):
        """Nothing tells such a refusal from a break, so an under-count stays where it was one."""
        def body(text):
            return says(200, then=lambda http_: http_.wfile.write(text))
        for name, answer in (("204", says(204)), ("302", says(302)), ("a 200 and nothing", says(200)),
                             ("a 200 with an error that is no stream", body(json.dumps(OVERLOADED).encode())),
                             ("a 200 with a page", body(b"<html>\n<p>fictional</p>\n</html>\n")),
                             ("a 200 with keep-alive comments only", body(b": keep-alive\n\n: keep-alive\n\n"))):
            with self.subTest(name):
                self.understand(self.real_call(self.provider(answer).server_address[1]))
                self.assertEqual((self.sealed(), self.detail), (ONE, "truncated after 0 frame(s)"))

    def test_an_error_BEFORE_any_part_of_an_answer_is_a_refusal_in_the_stream(self):
        for name, wire, frames in (("the first frame", None, [OVERLOADED]), ("after the bare role", None, [HANDSHAKE, OVERLOADED]),
                                   ("after a keep-alive", "anthropic", [{"type": "ping"}, OVERLOADED])):
            with self.subTest(name):
                self.understand(self.real_call(self.provider(says(200, *frames)).server_address[1], name=wire))
                self.assertEqual((self.sealed(), self.detail), (ONE, "provider:overloaded_error"))

    def test_closed_before_any_status_stays_at_one_token(self):
        """An under-count that stays: the provider may have worked on it, and nothing says so."""
        self.understand(self.real_call(self.provider(hang_up).server_address[1]))
        self.assertEqual((self.sealed(), self.detail), (ONE, "RemoteDisconnected"))


class CallsThatWereCutOff(Scene):
    def test_sent_and_SILENT_until_our_clock_ends_it(self):
        for whose in ("runner", "client"):
            with self.subTest(whose), self.when_asked(getattr(self, whose)):
                self.understand(self.real_call(self.provider(silent).server_address[1]))
                self.assertEqual((self.sealed(), self.cause), (WHOLE, "first_progress" if whose == "runner" else "hard_timeout"))

    def test_some_progress_and_then_our_HARD_TIMEOUT(self):
        self.enterContext(patch.dict(pipeline.BUDGETS, hard_timeout_seconds=0.02))
        for whose in ("runner", "client"):
            port = self.provider(says(200, TEXT, then=silent)).server_address[1]
            moved = self.before(client._Watchdog.func, "progressed", lambda *_: getattr(self, whose).move())
            with self.subTest(whose), moved:
                self.understand(self.real_call(port))
                self.assertEqual((self.sealed(), self.cause), (WHOLE, "hard_timeout"))

    def test_a_stream_that_BREAKS_OFF_after_a_200(self):
        for name, frames, out in (("after the bare role", [HANDSHAKE], 0), ("after 400 characters", [HANDSHAKE, TEXT], 100)):
            with self.subTest(name):
                self.understand(self.real_call(self.provider(says(200, *frames)).server_address[1]))
                self.assertEqual((self.sealed(), self.detail), ((1200, out, True), f"truncated after {len(frames)} frame(s)"))

    def test_an_error_AFTER_part_of_an_answer(self):
        for wire, first in ((None, TEXT), ("anthropic", STARTED)):
            with self.subTest(wire=wire):
                self.understand(self.real_call(self.provider(says(200, first, OVERLOADED)).server_address[1], name=wire))
                self.assertEqual((self.sealed(), self.detail), (WHOLE, "provider:overloaded_error"))

    def test_a_connection_RESET_after_part_of_an_answer(self):
        arrived = threading.Event()

        def reset(http_):
            arrived.wait()
            http_.connection.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0))
            os.close(http_.connection.detach())

        with self.before(client._Watchdog.func, "progressed", lambda *_: arrived.set()):
            self.understand(self.real_call(self.provider(says(200, TEXT, then=reset)).server_address[1]))
        self.assertEqual((self.sealed(), self.detail), (WHOLE, "ConnectionResetError"))

    def test_an_ANSWER_with_and_without_a_usage_report(self):
        answer, done = content(json.dumps(_claim("u1"))), "[DONE]"
        for usage, tokens in (([], WHOLE), ([{"choices": [], "usage": {"prompt_tokens": 1234, "completion_tokens": 56}}], (1234, 56, False))):
            with self.subTest(tokens=tokens):
                self.understand(self.real_call(self.provider(says(200, answer, *usage, done)).server_address[1]))
                self.assertEqual((self.sealed(), self.cause), (tokens, None))
        with self.subTest("the evaluation's probe, whose callback knows nothing of it"):
            row = probe_dag.one_call(self.real_call(self.provider(says(200, answer, *usage, done)).server_address[1]), "fictional")
            self.assertEqual((row["outcome"], row["tokens_in"], row["tokens_out"]), ("completed", 1234, 56))


class JustUnderTheMonthsLimit(Scene):
    def next_report(self):
        """The limit is 200; what is left of it is less than one whole prompt."""
        asked = []

        def answering(step, prompt, on_progress):
            asked.append(step)
            on_progress()
            return client.CallResult(_claim(step), 1200, 30, self.route.model_id)
        return asked, self.understand(answering)["causes"]

    def setUp(self):
        super().setUp()
        before, = self.conn.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) RETURNING card_id", (T,)).fetchone()
        self.conn.execute(
            "INSERT INTO spine.ai_runs (tenant_id, card_id, step, model_id, model_version, prompt_hash, input_refs, output, "
            "tokens_in, tokens_out, source_refs) VALUES (%s, %s, 'u1', 'm', 'v', %s, '[]', '{}', 0, %s, '[\"report:1\"]')",
            (T, before, b"\x00", int(199.998 / 15 * 1e6)))
        self.assertFalse(spend.spend_ceiling_reached(self.conn, tenant_id=T))

    def test_a_call_still_connecting_does_not_stop_the_next_report(self):
        release = threading.Event()
        self.addCleanup(release.set)

        def slow_name(*_):
            self.runner.move()
            release.wait()

        with self.before(socket, "getaddrinfo", slow_name):
            self.understand(self.real_call(self.provider(silent).server_address[1]))
        asked, causes = self.next_report()
        self.assertIn("u1", asked)
        self.assertNotIn("spend_ceiling", causes)

    def test_control_a_call_the_provider_took_and_left_silent_fills_the_limit(self):
        """The price of counting cut-off calls, stated in the pull request."""
        with self.when_asked(self.runner):
            self.understand(self.real_call(self.provider(silent).server_address[1]))
        self.assertEqual(self.next_report(), ([], ["spend_ceiling"]))


if __name__ == "__main__":
    unittest.main()
