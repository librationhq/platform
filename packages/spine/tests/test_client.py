# G-14 piece 5 · THE CLIENT SEAM. RED-FIRST.
#
# §5.1: "no first token/streaming progress within it ⇒ THE CALL ABORTS".
# A runner can only stop WAITING; only the layer holding the socket can
# stop the call. Every law here is witnessed against a local server that
# refuses, stalls, dribbles, half-answers or answers — no credential,
# which is also the only honest way to witness an abort.
#
# `test_a_DRIBBLING_stream_is_aborted_at_the_hard_timeout` is the one to
# protect: it is the only witness that fails when the obvious
# implementation (socket timeout only) is chosen, and the measurement
# behind it is that `http.client(timeout=1.0)` let a 3.07s dribbling
# call COMPLETE, because every recv resets the socket timeout.
from collections import Counter
from contextlib import contextmanager
import contextvars
import errno
import gc
from http.client import HTTPConnection
import itertools
import json
import pathlib
import queue
import socket
import sys
import threading
import time
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests.local_wire import LocalWire  # noqa: E402
from packages.spine.understand import client  # noqa: E402
from packages.spine.understand.client import (  # noqa: E402
    ANTHROPIC, CallAborted, anthropic_is_progress,
    anthropic_is_terminal, stream_call)

_HEAD = (b"HTTP/1.1 200 OK\r\nContent-Type: text/event-stream\r\n"
         b"Transfer-Encoding: chunked\r\n\r\n")


def _chunk(payload: bytes) -> bytes:
    return b"%x\r\n%s\r\n" % (len(payload), payload)


def _a_port_that_refuses() -> int | None:
    """A 127.0.0.1 port that PROVABLY has no listener — the test's own
    precondition (founder ruling Q-21, 2026-08-06). Bind to claim a free
    port, close it WITHOUT ever calling `listen()`, then confirm a fresh
    connect is refused before returning it. A real `_Server` bound and
    closed for this purpose can lose a close/accept race on Linux and leave
    a listener up for one connection — which dressed a refused call as
    accepted and kept the CI gate red ~40 runs. No listener is ever created
    here, and the probe proves the refusal, so the precondition holds on
    each TCP-capable host. Return None only when the guard forbids the
    fixture's bind; a permission failure on connect is never a refusal."""
    deadline = time.monotonic() + 3.0
    while time.monotonic() < deadline:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        with s:
            try:
                s.bind(("127.0.0.1", 0))   # claim a free port
            except PermissionError:
                return None
            port = s.getsockname()[1]
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
            probe.settimeout(0.5)
            try:
                probe.connect(("127.0.0.1", port))
            except ConnectionRefusedError:
                return port                # refused → the precondition holds
        time.sleep(0.02)
    raise AssertionError(
        "could not obtain a refusing 127.0.0.1 port within 3s")


#: A guard against a hang, never a budget: no call below ends by it.
_HANG = 60.0


class _Clock:
    """The call's clock. It stands still until the test moves it, so no
    stall of the machine can spend a budget."""

    def __init__(self):
        self.now = self.start = 1000.0
        self._moved = threading.Condition()
        self._dog, self._looks = None, 0

    def __call__(self):
        with self._moved:
            if threading.current_thread().name == "u-client-watchdog":
                self._dog = threading.current_thread()
                self._looks += 1
                self._moved.notify_all()
            return self.now

    @property
    def elapsed(self):
        return self.now - self.start

    def step(self, seconds):
        """Move on, and return once the watchdog has judged the new time: it
        came round to read the clock a second time, or it has ended. A clock
        whose watchdog has ended stands still."""
        def judged():
            return self._looks >= seen + 2 or (
                self._dog is not None and not self._dog.is_alive())
        with self._moved:
            seen = self._looks + 2          # nothing is judged yet
            if judged():
                return
            seen, self.now = self._looks, self.now + seconds
            until = time.monotonic() + _HANG
            while not judged():
                if time.monotonic() > until:
                    raise AssertionError("the watchdog never read its clock")
                self._moved.wait(0.02)


@contextmanager
def _a_connect_that_takes(seconds, clock):
    """The connect takes so long on `clock`. Entered inside the wire's own
    binding, so it is the same with a listener and with a socket pair."""
    connect = HTTPConnection.connect

    def slow(connection):
        connect(connection)
        clock.now += seconds                    # no watchdog is there yet

    with patch.object(HTTPConnection, "connect", slow):
        yield


class _TellsWhoWaits:
    """A watchdog's lock that sets `waits` when a thread finds it taken."""

    def __init__(self, dog):
        self._lock, self.waits = dog._lock, threading.Event()
        dog._lock = self

    def __enter__(self):
        if not self._lock.acquire(blocking=False):
            self.waits.set()
            self._lock.acquire()

    def __exit__(self, *_exc):
        self._lock.release()

    def let(self, other):
        """Start the thread `other`; go on once it has ended or waits here."""
        other.start()
        while other.is_alive() and not self.waits.wait(0.01):
            pass


#: C functions by which a thread waits, or watches a clock until it may go on.
_CAN_WAIT = {"sleep", "acquire", "select", "poll", "control", "connect",
             "recv", "get", "join", "waitpid", "time", "monotonic",
             "perf_counter"}


@contextmanager
def _waits_of_this_thread(but_not_while=()):
    """How often it calls each of those, except while `but_not_while` holds
    something. THE COLLECTOR IS OFF meanwhile: it would run the finalizers of
    whatever an earlier test forgot, on this thread, and one that takes a lock
    would be counted as a wait of the client."""
    waits = Counter()

    def every_call(_frame, event, called):
        if event == "c_call" and called.__name__ in _CAN_WAIT \
                and not but_not_while \
                and not isinstance(getattr(called, "__self__", None),
                                   (str, bytes, dict)):     # their join, get
            waits[called.__name__] += 1

    before, collects = sys.getprofile(), gc.isenabled()
    gc.disable()
    sys.setprofile(every_call)
    try:
        yield waits
    finally:
        sys.setprofile(before)
        if collects:
            gc.enable()


class _Server:
    """A provider that misbehaves on request."""

    #: Bytes this server actually put on the wire. A door's mutant
    #: raised the stream cap 8 MB → 512 MB and NO TEST NOTICED: the
    #: witness asserted that a cap existed, never where it sat, so half
    #: a gigabyte per concurrent call read as cured. The cap's VALUE is
    #: the whole protection, so the witness has to weigh the wire.
    served = 0

    def __init__(self, mode):
        _Server.served = 0
        self.mode = mode
        self.clock = _Clock()
        #: the client took a progress frame / the test is over
        self.heard, self.over = threading.Event(), threading.Event()
        self.wire = LocalWire()
        self.port = self.wire.port
        self._t = threading.Thread(target=self._serve, daemon=True)
        self._t.start()

    def _stall(self):
        """Say nothing more while the clock passes the 0.4 s budget: the
        watchdog looks once just inside it, and once just past it."""
        self.clock.step(0.39)
        self.clock.step(0.02)
        self.over.wait()

    def _serve(self):
        try:
            c = self.wire.accept()
        except OSError:
            return
        try:
            c.recv(65536)
            if self.mode == "silent":
                self._stall()                       # accepted, never answers
                return
            c.sendall(_HEAD)
            if self.mode == "anthropic_complete":
                # THE DOCUMENTED ANTHROPIC FRAME SET. The fixtures used
                # to emit `data: [DONE]` — OpenAI's sentinel — so the
                # whole suite was green against a protocol this system
                # will never speak, and no witness in it could have
                # caught the P0.
                for frame in (
                    b'{"type":"message_start","message":{"id":"msg_1"}}',
                    b'{"type":"content_block_start","index":0}',
                    b'{"type":"content_block_delta","index":0,'
                    b'"delta":{"type":"text_delta","text":"{"}}',
                    b'{"type":"content_block_stop","index":0}',
                    b'{"type":"message_delta","delta":'
                    b'{"stop_reason":"end_turn"}}',
                    b'{"type":"message_stop"}',
                ):
                    c.sendall(_chunk(b"data: " + frame + b"\n\n"))
                c.sendall(b"0\r\n\r\n")
                return
            if self.mode == "anthropic_pinging":
                # **THE DOCUMENTED PRELUDE, IN ORDER, AND NO MODEL
                # TEXT.** The first version sent pings and nothing else —
                # a shape the API never emits — so the witness passed
                # against a stream that does not exist while the REAL
                # contract rode 30.01s. `message_start` and
                # `content_block_start` both precede any ping and both
                # carry zero text (`"text":""`).
                c.sendall(_chunk(
                    b'data: {"type":"message_start",'
                    b'"message":{"id":"msg_1"}}\n\n'))
                c.sendall(_chunk(
                    b'data: {"type":"content_block_start","index":0,'
                    b'"content_block":{"type":"text","text":""}}\n\n'))
                for _ in range(60):
                    c.sendall(_chunk(b'data: {"type":"ping"}\n\n'))
                self.over.wait()
                return
            if self.mode == "anthropic_garbage_then_pings":
                # An unparseable frame is not the model answering
                # either: the denylist counted it as progress, so a
                # garbage-spraying provider bought the same 30s.
                # It keeps coming: one such frame counted as progress would
                # only move the window by its own arrival.
                for _ in range(60):
                    c.sendall(_chunk(b"data: not json at all\n\n"))
                    c.sendall(_chunk(b'data: {"type":"ping"}\n\n'))
                self.over.wait()
                return
            if self.mode == "anthropic_delta_says_message_stop":
                # THE FIREWALL CASE: untrusted model TEXT containing the
                # terminal frame. `in data` would end the stream here and
                # seal a truncated answer as complete.
                c.sendall(_chunk(
                    b'data: {"type":"content_block_delta","index":0,'
                    b'"delta":{"type":"text_delta",'
                    b'"text":"{\\"type\\":\\"message_stop\\"}"}}\n\n'))
                c.sendall(_chunk(b'data: not json at all\n\n'))
                c.sendall(_chunk(b'data: [1,2,3]\n\n'))
                c.sendall(_chunk(b'data: {"type":"message_stop"}\n\n'))
                c.sendall(b"0\r\n\r\n")
                return
            if self.mode in _DELTA_FREE:
                # FOUR LEGITIMATE DOCUMENTED STREAMS WITH NO
                # `content_block_delta` BEFORE THEIR FIRST REAL WORK.
                # Each killed at 4.00s by the too-narrow allowlist while
                # the provider was answering perfectly.
                for frame in _DELTA_FREE[self.mode]:
                    c.sendall(_chunk(b"data: " + frame + b"\n\n"))
                c.sendall(_chunk(b'data: {"type":"message_stop"}\n\n'))
                c.sendall(b"0\r\n\r\n")
                return
            if self.mode in ("stall_MID_CHUNK", "hangup_MID_CHUNK"):
                # **THE SHAPE A REAL PROVIDER IS USUALLY IN**, and the
                # one no fixture had: a chunk header promising bytes
                # that never all arrive. Every abort fixture here
                # stopped at a clean boundary, so `IncompleteRead` — an
                # `HTTPException`, NOT an `OSError` — escaped the
                # translation and sealed `transport_error` /
                # "IncompleteRead" for OUR OWN deadline.
                # (`_HEAD` is already sent above — sending it twice made
                # http.client parse the second one as body.)
                c.sendall(b"200\r\n")             # promises 512 bytes
                if self.mode == "stall_MID_CHUNK":
                    # One whole line first: once the client has taken it, it
                    # is inside this chunk and wants the rest.
                    c.sendall(b'data: {"type":"content_block_stop",'
                              b'"index":0}\n')
                c.sendall(b'data: {"type":"content_block_delta","index":0,'
                          b'"delta":{"type":"text_delta","text":"partial')
                if self.mode == "stall_MID_CHUNK":
                    self.heard.wait(_HANG)
                    self._stall()                   # we abort it
                return                              # …or it hangs up
            if self.mode == "legal_large_frame":
                # ~300 KB in ONE frame, the shape the vendor's own
                # example uses for a `web_search_tool_result` — every
                # result with its `encrypted_content` blob. This MUST
                # survive: the 64 KB cap killed exactly the stream this
                # repo already fixtures as proof the allowlist was too
                # narrow.
                c.sendall(_chunk(
                    b'data: {"type":"content_block_start","index":0,'
                    b'"content_block":{"type":"web_search_tool_result",'
                    b'"encrypted_content":"' + b"E" * 300000 + b'"}}\n\n'))
                c.sendall(_chunk(b'data: {"type":"message_stop"}\n\n'))
                c.sendall(b"0\r\n\r\n")
                return
            if self.mode == "many_legal_frames":
                # EVERY FRAME LEGAL, and the total unbounded. A door
                # measured +417.9 MB in 2.01s this way — about 6.2 GB at
                # the 30s backstop, per concurrent call — through frames
                # that never trip the per-frame check.
                blob = b'data: {"type":"content_block_delta","index":0,'
                blob += b'"delta":{"type":"text_delta","text":"'
                blob += b"y" * 60000 + b'"}}\n\n'
                while True:
                    c.sendall(_chunk(blob))
                    _Server.served += len(blob)
            if self.mode == "one_giant_line":
                # 300 KB with no newline. The bound test used the
                # complete-stream fixture, whose frames are all small,
                # so removing the bound changed nothing — the witness
                # could not reach its own condition. Same trap, third
                # time; only a fixture that EXCEEDS the limit can prove
                # a limit.
                c.sendall(_chunk(b'data: {"type":"content_block_delta",'
                                 b'"index":0,"delta":{"type":"text_delta",'
                                 b'"text":"' + b"x" * 5_000_000 + b'"}}\n\n'))
                c.sendall(_chunk(b'data: {"type":"message_stop"}\n\n'))
                c.sendall(b"0\r\n\r\n")
                return
            if self.mode == "error_not_a_dict":
                # A real error frame whose `error` is a bare STRING. It
                # raised `AttributeError` inside `error_of`'s try and
                # was swallowed by the same `except` that handles
                # unparseable JSON — degrading SILENTLY to "an ordinary
                # frame", resetting liveness and riding the full cap.
                c.sendall(_chunk(
                    b'data: {"type":"error","error":"Overloaded"}\n\n'))
                self.over.wait()
                return
            if self.mode == "error_socket_warm":
                # The provider NAMES a 529 and keeps the connection
                # open. Before the adapter had an `error_of`, this rode
                # the whole 30s cap and the row said `hard_timeout`.
                c.sendall(_chunk(
                    b'data: {"type":"message_start","message":{"id":"m"}}\n\n'))
                c.sendall(_chunk(
                    b'data: {"type":"error","error":{"type":'
                    b'"overloaded_error","message":"Overloaded"}}\n\n'))
                self.over.wait()                    # socket stays warm
                return
            if self.mode == "anthropic_cut_short":
                # An ANONYMOUS hangup: no terminal frame and no error
                # frame either. A previous fix put the 529 in here, but
                # merging the two cases was wrong — a named failure and
                # a silent truncation are different facts and now seal
                # different details, so they need different fixtures.
                for frame in (
                    b'{"type":"message_start","message":{"id":"msg_1"}}',
                    b'{"type":"content_block_delta","index":0,'
                    b'"delta":{"type":"text_delta","text":"hi"}}',
                ):
                    c.sendall(_chunk(b"data: " + frame + b"\n\n"))
                return
            if self.mode == "never_ends":
                # Real `content_block_delta`s forever. Liveness is
                # satisfied every time, so ONLY the total cap can stop
                # this — which is what the hard timeout is for, and what
                # nothing witnessed once the window began resetting.
                while True:
                    c.sendall(_chunk(
                        b'data: {"type":"content_block_delta","index":0,'
                        b'"delta":{"type":"text_delta","text":"x"}}\n\n'))
            if self.mode == "dribble":
                # A first token ARRIVES — so first-progress is satisfied
                # and the budget under test is the HARD one — and then
                # the stream degrades to keepalive noise forever. This is
                # what a degraded streaming endpoint actually looks like,
                # and it satisfies any per-recv socket timeout.
                c.sendall(_chunk(b'data: {"type":"content_block_delta","index":0,'
                                b'"delta":{"type":"text_delta","text":"a"}}\n\n'))
                self.heard.wait(_HANG)
                while not self.over.is_set():
                    self.clock.step(0.1)
                    c.sendall(_chunk(b": keepalive\n"))
            if self.mode == "token_then_close":
                c.sendall(_chunk(b'data: {"type":"content_block_delta","index":0,'
                                b'"delta":{"type":"text_delta","text":"a"}}\n\n'))
                return                              # hangs up mid-stream
            if self.mode == "token_then_hang":
                c.sendall(_chunk(b'data: {"type":"content_block_delta","index":0,'
                                b'"delta":{"type":"text_delta","text":"a"}}\n\n'))
                self.heard.wait(_HANG)
                self._stall()
                return
            if self.mode == "slow_but_healthy":
                # Progresses INSIDE the first-progress budget and then
                # keeps working past it — a long, legitimate answer.
                c.sendall(_chunk(b'data: {"type":"content_block_delta","index":0,'
                                b'"delta":{"type":"text_delta","text":"a"}}\n\n'))
                c.sendall(_chunk(b'data: {"type":"content_block_delta","index":0,'
                                b'"delta":{"type":"text_delta","text":"b"}}\n\n'))
                c.sendall(_chunk(b'data: {"type":"message_stop"}\n\n'))
                c.sendall(b"0\r\n\r\n")
                return
            if self.mode == "good":
                c.sendall(_chunk(b'data: {"type":"content_block_delta","index":0,'
                                b'"delta":{"type":"text_delta","text":"a"}}\n\n'))
                c.sendall(_chunk(b'data: {"type":"content_block_delta","index":0,'
                                b'"delta":{"type":"text_delta","text":"b"}}\n\n'))
                c.sendall(_chunk(b'data: {"type":"message_stop"}\n\n'))
                c.sendall(b"0\r\n\r\n")
        except OSError:
            pass                                    # we hung up on it
        finally:
            # DRAIN BEFORE CLOSING. `http.client` sends headers and body
            # in TWO `send()` calls and this handler does ONE `recv`, so
            # the body often sits unread — and `close()` on a socket with
            # unread data sends **RST, not FIN**, which discards the
            # client's still-buffered response mid-read. That is the
            # `ConnectionResetError` I recorded as "unreproduced": a door
            # measured it at 5/35 paired runs (14.3%) and 1/12 full-suite
            # runs (8.3%), and located it correctly — it fires in the two
            # tests whose server closes CLEANLY, not in the aborted-call
            # test I had named, which merely runs next. Draining takes it
            # to 0/100. A harness bug, but the gate is the success
            # condition and it was nondeterministic at ~8%.
            try:
                c.shutdown(socket.SHUT_WR)
                while c.recv(65536):
                    pass
            except OSError:
                pass
            try:
                c.close()
            except OSError:
                pass

    def close(self):
        self.over.set()
        self.wire.close()


#: **THE VENDOR'S DOCUMENTED FRAME SET, CLASSIFIED — one row per type.**
#:
#: Three commits running shipped a provider-protocol cure witnessed
#: against a stream the provider never sends: first `[DONE]` (OpenAI's
#: sentinel), then a ping-only fixture, and both times the correct
#: sequence already sat one class away in this very file. Patching the
#: instances did not stop it, because the defect is not any one fixture
#: — it is that a fixture gets SHAPED UNTIL THE ASSERTION PASSES.
#:
#: **THE `is_progress` COLUMN CHANGED, AND THAT IS THE POINT.** A door
#: measured this table CEMENTING the defect it was meant to close: the
#: correct cure for the too-narrow allowlist was REJECTED by the
#: `message_delta` row, so a future hand curing it would first have had
#: to delete a row a commit message called law. §5.1 says "no first
#: token **/ streaming progress**" — so every documented frame except
#: the keep-alive IS the progress the law means, and only `ping` is not.
#:
#: A table closes the class. Every documented frame type has an asserted
#: classification, so an adapter cannot be inert against the real stream
#: without breaking a row, and any per-frame-type mutation breaks exactly
#: one. `ANTHROPIC_FRAMES` is also checked AGAINST the complete-stream
#: fixture below, so the two cannot drift apart.
ANTHROPIC_FRAMES = [
    # (type, a representative frame, is_progress, is_terminal)
    ("message_start",
     '{"type":"message_start","message":{"id":"msg_1"}}', True, False),
    ("content_block_start",
     '{"type":"content_block_start","index":0,'
     '"content_block":{"type":"text","text":""}}', True, False),
    ("ping", '{"type":"ping"}', False, False),
    ("content_block_delta",
     '{"type":"content_block_delta","index":0,'
     '"delta":{"type":"text_delta","text":"a"}}', True, False),
    ("content_block_stop",
     '{"type":"content_block_stop","index":0}', True, False),
    ("message_delta",
     '{"type":"message_delta","delta":{"stop_reason":"end_turn"}}',
     True, False),
    ("message_stop", '{"type":"message_stop"}', True, True),
    ("error", '{"type":"error","error":{"type":"overloaded_error",'
     '"message":"Overloaded"}}', True, False),
]


#: Streams whose first model-bearing frame is NOT a delta. Every frame
#: below is the vendor's documented shape, not one shaped to pass.
_DELTA_FREE = {
    # `display:"omitted"` thinking — the DEFAULT on Opus 5, where
    # thinking is also on by default. No `thinking_delta` is ever sent.
    "omitted_thinking": [
        b'{"type":"message_start","message":{"id":"m"}}',
        b'{"type":"content_block_start","index":0,'
        b'"content_block":{"type":"thinking","thinking":""}}',
        b'{"type":"content_block_stop","index":0}',
    ],
    # a web-search tool result: start -> stop, no delta between.
    "web_search_result": [
        b'{"type":"message_start","message":{"id":"m"}}',
        b'{"type":"content_block_start","index":0,'
        b'"content_block":{"type":"web_search_tool_result"}}',
        b'{"type":"content_block_stop","index":0}',
    ],
    # A PRE-OUTPUT REFUSAL: HTTP 200, empty content, zero deltas ever —
    # and `stop_reason:"refusal"` is the one thing §5.1a(iii) floors on
    # purpose. It was being sealed as OUR timeout.
    "pre_output_refusal": [
        b'{"type":"message_start","message":{"id":"m","content":[]}}',
        b'{"type":"message_delta","delta":{"stop_reason":"refusal"}}',
    ],
    # a server-side `fallback` block at a model boundary.
    "fallback_block": [
        b'{"type":"message_start","message":{"id":"m"}}',
        b'{"type":"content_block_start","index":0,'
        b'"content_block":{"type":"fallback"}}',
        b'{"type":"content_block_stop","index":0}',
    ],
}


class AnthropicAdapterTest(unittest.TestCase):
    """The adapter against the vendor's whole documented frame set."""

    def test_every_documented_frame_type_is_classified(self):
        for name, frame, progress, terminal in ANTHROPIC_FRAMES:
            with self.subTest(frame=name):
                self.assertEqual(
                    ANTHROPIC.is_progress(frame), progress,
                    f"{name}: is_progress should be {progress}. THIS "
                    "MESSAGE ONCE STATED THE OPPOSITE RULE — 'only a "
                    "content_block_delta is the model answering' — and "
                    "outlived the design it described by two cures, so "
                    "it was telling the next reader the reverse of the "
                    "code beside it. The rule in force is an ALLOWLIST: "
                    "every parseable frame with a string `type` counts "
                    "as the provider working, EXCEPT `ping`, which is "
                    "the keep-alive a dead model can also send. "
                    "Delta-only killed the vendor's own delta-free "
                    "streams (see the witness below); the ping carve-out "
                    "is what stops a zero-output provider riding 7.5x "
                    "the budget.")
                self.assertEqual(
                    ANTHROPIC.is_terminal(frame), terminal,
                    f"{name}: is_terminal should be {terminal}")

    def test_a_DELTA_FREE_documented_stream_is_not_killed(self):
        """THE P0, INVERTED — and the one I asked a door to hunt.

        Narrowing progress to `content_block_delta` killed four
        legitimate streams at 4.00s while the provider answered
        perfectly. `omitted_thinking` is not exotic: it is the DEFAULT
        on Opus 5. `pre_output_refusal` is worse than the rest — a
        genuine safety refusal, the one case §5.1a(iii) floors
        deliberately, sealed as our own timeout.
        """
        for mode in _DELTA_FREE:
            with self.subTest(stream=mode):
                # 0.6 of the window before every frame: no single gap spends
                # it, any two frames that do not count spend it together
                out = ClientSeamTest._call(self, mode, first=1.0,
                                           per_frame=0.6)
                self.assertTrue(out["events"],
                                f"{mode}: a documented stream carrying no "
                                "delta was killed as if the provider had "
                                "said nothing")

    def test_the_table_matches_the_complete_stream_FIXTURE(self):
        """So the two cannot drift. A table nobody's fixture agrees with
        is the same lie one level up."""
        out = ClientSeamTest._call(self, "anthropic_complete")
        emitted = {json.loads(f)["type"] for f in out["events"]}
        tabled = {name for name, _, _, _ in ANTHROPIC_FRAMES}
        self.assertTrue(emitted <= tabled,
                        f"the fixture emits {emitted - tabled}, which the "
                        "table does not classify")


def _out_for(exc):
    """What `_await_round` seals for a client exception — read from the
    runner itself, not restated here."""
    from packages.spine.understand import pipeline as P

    class _Slot:
        exc = None
    slot = _Slot()
    slot.exc = exc
    slot.started = slot.done_at = 0.0
    slot.progress_at = 0.0
    slot.done = threading.Event()
    slot.done.set()
    slot.result = None
    out, _abandoned = P._await_round({"u1": slot}, P.ProviderHealth(), 0.0, {})
    return out["u1"][0]


def _detail_for(exc):
    return _out_for(exc).detail


class ClientSeamTest(unittest.TestCase):
    def _call(self, mode, *, first=0.4, hard=300.0, connect=0.0,
              per_frame=0.0, on_progress=None):
        """One call, judged by the server's clock. `connect` moves that clock
        as the client connects, `per_frame` before each frame the client
        takes. The call must end by itself: its socket timeout (`hard` + 5 s,
        real) lies far past the guard here, so a watchdog that names a cause
        and leaves the socket open fails, whatever cause it named."""
        srv = _Server(mode)
        self.addCleanup(srv.close)
        self.clock = srv.clock
        out = []

        def error_of(data):
            if per_frame:
                srv.clock.step(per_frame)
            return ANTHROPIC.error_of(data)

        def progress():
            srv.heard.set()
            if on_progress is not None:
                on_progress()

        def work():
            try:
                out.append(stream_call(
                    host="127.0.0.1", port=srv.port, path="/v1/messages",
                    headers={"content-type": "application/json"},
                    body={"model": "test", "stream": True},
                    on_progress=progress, clock=srv.clock,
                    adapter=ANTHROPIC._replace(error_of=error_of),
                    first_progress_seconds=first, hard_timeout_seconds=hard))
            except BaseException as exc:            # noqa: BLE001 - re-raised
                out.append(exc)

        with srv.wire.client_connection(), \
                _a_connect_that_takes(connect, srv.clock):
            # In the caller's context: where the host allows no listener, the
            # wire is a socket pair bound to it, and a new thread has its own.
            call = threading.Thread(target=contextvars.copy_context().run,
                                    args=(work,), name="u-step-probe",
                                    daemon=True)
            call.start()
            call.join(_HANG)
            if call.is_alive():
                self.fail(f"{mode}: the call never ended "
                          f"({srv.clock.elapsed:.2f} s on its own clock)")
        [got] = out
        if isinstance(got, BaseException):
            raise got
        return got

    def test_the_call_reaches_its_provider_where_NO_LISTENER_is_allowed(self):
        """A sandbox may forbid `bind`. `LocalWire` then hands out a socket
        pair, and every witness here must still reach its provider by it."""
        def refuse(_socket, _address):
            raise PermissionError(errno.EPERM, "Operation not permitted")

        with patch.object(socket.socket, "bind", refuse):
            out = self._call("anthropic_complete")
        self.assertEqual(len(out["events"]), 6)

    def test_a_SILENT_provider_is_aborted_at_the_first_progress_budget(self):
        with self.assertRaises(CallAborted) as caught:
            self._call("silent")
        self.assertEqual(caught.exception.cause, "first_progress")
        self.assertGreater(self.clock.elapsed, 0.4,
                           "aborted a provider still inside its budget")

    def test_the_time_the_CONNECT_takes_is_spent_from_the_budget(self):
        """0.3 s of a 0.4 s budget go by in the connect, 0.39 s of silence
        more are past it. The provider moves on by another 0.02 s only if the
        call is still there: a budget that begins after the connect ends at
        0.70 s, between the two."""
        with self.assertRaises(CallAborted) as caught:
            self._call("silent", connect=0.3)
        self.assertEqual(caught.exception.cause, "first_progress")
        self.assertLess(self.clock.elapsed, 0.7,
                        "the budget began only after the connect")

    def test_a_SOCKET_WARM_but_PROTOCOL_SILENT_stream_is_aborted(self):
        """RE-AIMED. Its first token arrives, then it emits only SSE
        COMMENT keep-alives — bytes on the wire, nothing at the protocol
        layer. Every recv resets a socket timeout, so a client with only
        that would read it until the provider tired (measured 3.07s
        against a 1.0s socket timeout); and because a comment is not a
        documented frame, it does not reset LIVENESS either. The budget
        that fires is the liveness one, which is the honest answer."""
        with self.assertRaises(CallAborted) as caught:
            self._call("dribble", first=0.25)
        self.assertEqual(caught.exception.cause, "first_progress")
        self.assertLess(self.clock.elapsed, 0.35,
                        f"a protocol-silent stream ran {self.clock.elapsed:.2f}s"
                        " — the socket timeout is per RECV and bounds no call")

    def test_a_stream_that_NEVER_ENDS_is_capped_by_the_hard_timeout(self):
        """Once liveness RESETS on every real frame, a provider that
        keeps streaming can never trip it — so the total cap is the only
        thing left, and nothing witnessed it."""
        with self.assertRaises(CallAborted) as caught:
            self._call("never_ends", first=100.0, hard=300.0, per_frame=40.0)
        self.assertEqual(caught.exception.cause, "hard_timeout")
        self.assertEqual(self.clock.elapsed, 320.0,
                         "the total cap is 300 s, and the clock moves by 40: "
                         "the first look past the cap ends the call")

    def test_an_ABORTED_call_ENDS_ITS_THREAD(self):
        """The leak the runner structurally cannot fix. A client that
        merely returns leaves the worker parked on a socket for the life
        of the process."""
        with self.assertRaises(CallAborted):
            self._call("silent")
        # `_call` runs it on a thread of its own and fails if that outlives it.
        # Count ONLY the client's own watchdogs. The worker thread is
        # asserted directly above; the fake provider's handler is asleep
        # by design; and `test_pipeline` deliberately orphans `u-step-`
        # threads against a hung provider, so counting those measured
        # the rest of the suite rather than this client. This witness
        # has now read the harness instead of the code TWICE — the first
        # time it counted every thread in the process.
        def ours():
            return [x for x in threading.enumerate()
                    if x.name.startswith("u-client-")]
        until = time.monotonic() + _HANG        # for all of them together
        for thread in ours():
            thread.join(max(0.0, until - time.monotonic()))
        self.assertEqual(ours(), [],
                         f"threads left behind by an aborted call: {ours()}")

    def test_the_CALL_does_not_wait_once_its_socket_is_shut(self):
        """The watchdog may act in time and the caller still come back late.
        Counted on the caller's own thread, from the shutdown on, on each way
        out of an abort: before any answer, after a frame, inside a chunk,
        and at the total cap."""
        with _waits_of_this_thread() as one_cancel:
            threading.Event().set()             # all that `cancel` does
        shutdown = socket.socket.shutdown
        for mode, budgets, cause in (
                ("silent", {}, "first_progress"),
                ("token_then_hang", {}, "first_progress"),
                ("stall_MID_CHUNK", {}, "first_progress"),
                ("silent", {"first": 400.0, "connect": 299.7},
                 "hard_timeout")):
            with self.subTest(mode=mode, cause=cause):
                reading, counts = [True], []

                def shut(sock, how):
                    if threading.current_thread() is self.clock._dog:
                        reading.clear()         # the call sits in its read
                    return shutdown(sock, how)

                def counted(**kwargs):
                    with _waits_of_this_thread(reading) as waits:
                        counts.append(waits)
                        return client.stream_call(**kwargs)

                with patch.object(socket.socket, "shutdown", shut), \
                        patch.dict(globals(), stream_call=counted), \
                        self.assertRaises(CallAborted) as caught:
                    self._call(mode, **budgets)
                self.assertEqual(caught.exception.cause, cause)
                self.assertEqual(reading, [], "nobody shut the socket")
                self.assertEqual(counts, [one_cancel],
                                 "the call came back late from its abort")

    def test_the_FIRST_TOKEN_reports_progress_before_completion(self):
        """§5.1 puts the budget on PROGRESS, not on latency — a seam
        that only returned a finished response could not tell 'the
        provider is thinking' from 'the provider is dead'."""
        seen = []
        with self.assertRaises(CallAborted) as caught:
            self._call("token_then_hang", on_progress=lambda: seen.append(1))
        self.assertEqual(caught.exception.cause, "first_progress")
        self.assertEqual(len(seen), 1,
                         "one progress frame arrived, so exactly one report "
                         "must reach the runner (per-frame contract since "
                         "2026-08-20 — this stream simply HAS one frame; "
                         "the once-only reading died with the first live "
                         "wire)")

    def test_EVERY_progress_frame_reports_to_the_runner_not_only_the_first(self):
        """**THE FIRST THOUGHT'S OWN DEFECT (2026-08-20), at the layer that
        owned it.** On the first live wire (kimi-k3-us via the routed
        fireworks call), progress reached the runner ONCE at 0.92s and the
        stream completed honestly at 7.5s — and `run_pipeline` sealed
        `first_progress` and sent the card to a human, because ITS
        liveness window re-arms on the runner callback
        (`_wait_alive`, door-driven; the sentence lives in the docstring
        of the test_pipeline witness that defines `progresses_once_then_
        dies`: "a cure that bounds the wait without re-arming the window
        walks through the upper bound alone") while
        THIS module fired the callback only on the first frame ("the
        signal it actually wants" — a belief the live wire falsified).
        Loopback fakes finish in milliseconds, so no fake could ever see
        the contradiction; only the real wire could, which is why the
        rubric ran ONE case first.

        The law after the cure: `dog.progressed()` AND the runner's
        `on_progress` fire on EVERY progress-classified frame — the
        client's resetting socket window and the runner's resetting
        round window read the SAME liveness, and a once-then-silent
        provider still dies at the budget in BOTH layers
        (`progresses_once_then_dies` in test_pipeline pins that side).
        """
        seen = []
        self._call("slow_but_healthy", on_progress=lambda: seen.append(1))
        self.assertGreaterEqual(
            len(seen), 2,
            f"{len(seen)} progress report(s) reached the runner across a "
            "multi-frame stream — the callback is still first-frame-only, "
            "so any real stream outliving first-progress+budget dies as "
            "first_progress one layer up (the 2026-08-20 live finding)")

    def test_a_SLOW_but_HEALTHY_stream_is_NOT_aborted(self):
        """The converse: a legitimately slow answer that keeps emitting
        frames must not be killed. The window is 1.0s, each gap 0.6s and
        the stream 1.8s: only a window that RESETS on every frame lets it
        through, and the watchdog has looked after each gap."""
        out = self._call("slow_but_healthy", first=1.0, per_frame=0.6)
        # THREE frames now, not two: transport returns everything that
        # came over the wire, terminal frame included. It does not get to
        # decide which frames are "content" — that judgment belongs to
        # the provider adapter, and making it here is the same layering
        # mistake that put `[DONE]` in a transport.
        self.assertEqual(len(out["events"]), 3,
                         "a healthy answer was killed by a budget that "
                         "stopped applying the moment it began")

    def test_a_TRUNCATED_stream_is_NOT_an_answer(self):
        """Red-first cured this for OUR abort; the provider hanging up
        mid-stream is the commoner case and the identical harm — a door
        sent headers-then-close and got `{'events': []}` with no error,
        and half a stream indistinguishable from a whole one."""
        from packages.spine.understand.client import StreamTruncated
        with self.assertRaises(StreamTruncated):
            self._call("token_then_close")

    def test_the_CONNECT_is_bounded_by_the_call_s_own_budget(self):
        """The watchdog is armed after `connect()`, so the connect and
        TLS handshake are bounded by the SOCKET timeout alone — and it
        was 5.0s against a 4.0s law, its own comment claiming it was
        "never so large that it masks the watchdog"."""
        from packages.spine.understand.client import _socket_timeout
        self.assertEqual(_socket_timeout(4.0, 30.0), 4.0)
        self.assertEqual(_socket_timeout(0.2, 0.8), 0.2)
        # THE HARD CLAMP, which was unwitnessed: both assertions used to
        # be `<=`-shaped and no case had `hard < first`, so a mutation
        # dropping `min` entirely survived.
        self.assertEqual(_socket_timeout(30.0, 4.0), 4.0,
                         "a hard timeout below the first-progress budget "
                         "must bound the connect")
        self.assertGreater(_socket_timeout(0.0, 0.0), 0.0,
                           "a zero budget must not make a non-blocking "
                           "socket out of the connect")

    def test_the_watchdog_takes_the_EARLIER_of_the_two_deadlines(self):
        """Also unwitnessed: no test had `first > hard`, so a mutation
        dropping that `min` survived too."""
        from packages.spine.understand.client import _Watchdog
        clock = [100.0]
        dog = _Watchdog(None, first_progress=30.0, hard_timeout=1.0,
                        clock=lambda: clock[0], started=100.0)
        deadline, cause = dog._deadline()
        self.assertEqual(deadline, 101.0,
                         "a hard timeout earlier than the first-progress "
                         "budget must still bound the call")

    def test_a_frame_BETWEEN_the_watchdog_s_two_readings_does_not_end_the_call(self):
        """The watchdog reads its clock and its deadline, one after the other.
        A thread may be stopped between the two, and the stream goes on: here
        1.5 s of it, a frame every half second against a window of 1.0 s."""
        from packages.spine.understand.client import _Watchdog
        now, stream = [1000.0], [0.5, 0.5, 0.5]

        def and_the_stream_goes_on(got):
            while stream:
                now[0] += stream.pop()
                dog._last_progress = now[0]     # what `progressed` does
            return got

        dog = _Watchdog(MagicMock(), first_progress=1.0, hard_timeout=300.0,
                        clock=lambda: and_the_stream_goes_on(now[0]),
                        started=1000.0)
        deadline = dog._deadline
        dog._deadline = lambda: and_the_stream_goes_on(deadline())
        dog._stop.wait = lambda _seconds: dog.cancel()   # one look is enough
        dog._watch()
        self.assertEqual(stream, [], "nothing came between the readings")
        self.assertIsNone(dog.cause, "a live stream was cut off")
        dog._sock.shutdown.assert_not_called()

    def test_a_frame_STAMPED_inside_the_window_does_not_lose_to_the_watchdog(self):
        """`progressed` reads the clock, then writes the stamp down. The caller
        is stopped between the two: its frame came 0.9 s into a window of
        1.0 s, and the watchdog looks at 1.1 s, before the stamp is written."""
        from packages.spine.understand.client import _Watchdog
        now, looked = [1000.0], []
        caller = threading.current_thread()

        def clock():
            stamp = now[0]
            if threading.current_thread() is not caller:
                looked.append(stamp)
            elif look.ident is None:
                now[0] = 1001.1
                lock.let(look)      # it has looked, or it waits for the stamp
            return stamp

        dog = _Watchdog(MagicMock(), first_progress=1.0, hard_timeout=300.0,
                        clock=clock, started=1000.0)
        dog._stop.wait = lambda _seconds: dog.cancel()   # one look is enough
        look = threading.Thread(target=dog._watch, daemon=True)
        lock = _TellsWhoWaits(dog)
        now[0] = 1000.9
        dog.progressed()
        self.assertEqual(dog._last_progress, 1000.9)
        look.join(_HANG)
        self.assertFalse(look.is_alive(), "the look never got the lock")
        self.assertEqual(looked, [1001.1], "the watchdog did not look")
        self.assertIsNone(dog.cause,
                          "a stream whose frame came in time was cut off")
        dog._sock.shutdown.assert_not_called()

    def test_a_frame_TOO_LATE_does_not_slip_in_between_the_two_readings(self):
        """The converse, and why the watchdog too holds the lock over both.
        The budget ends at 1001.0 and the watchdog reads its clock at 1001.1;
        a frame comes at 1001.2, before the deadline is read."""
        from packages.spine.understand.client import _Watchdog
        now, watchdog = [1001.1], threading.current_thread()

        def clock():
            seen = now[0]
            if threading.current_thread() is watchdog and frame.ident is None:
                now[0] = 1001.2
                lock.let(frame)     # it is stamped, or it waits for the look
            return seen

        dog = _Watchdog(MagicMock(), first_progress=1.0, hard_timeout=300.0,
                        clock=clock, started=1000.0)
        dog._stop.wait = lambda _seconds: dog.cancel()   # one look is enough
        frame = threading.Thread(target=dog.progressed, daemon=True)
        lock = _TellsWhoWaits(dog)
        dog._watch()
        frame.join(_HANG)
        self.assertEqual(dog._last_progress, 1001.2, "no frame came")
        self.assertEqual(dog.cause, "first_progress",
                         "a frame that came too late saved the call")
        dog._sock.shutdown.assert_called_once()

    def test_a_REAL_ANTHROPIC_stream_is_not_discarded_as_truncated(self):
        """THE P0. `[DONE]` is OpenAI's sentinel; the Anthropic Messages
        API terminates on `message_stop`. A door measured the cost
        through the real runner: a provider answering perfectly gave 1
        of 8 steps dispatched, U1 abstaining as `transport_error`, the
        gate closing on the rest — every card reaching a human with
        nothing understood, and the breaker never opening to say so."""
        out = self._call("anthropic_complete")
        self.assertEqual(len(out["events"]), 6,
                         "a complete Anthropic stream was discarded")

    def test_a_stream_cut_short_of_message_stop_is_still_truncated(self):
        """The converse: moving the terminator must not make truncation
        invisible."""
        from packages.spine.understand.client import StreamTruncated
        with self.assertRaises(StreamTruncated):
            self._call("anthropic_cut_short")

    def test_the_DOCUMENTED_PRELUDE_is_not_the_model_answering(self):
        """`message_start` and `content_block_start` both precede any
        ping and both carry zero text, so filtering `ping` alone left
        the REAL contract riding 30.01s against a 4.0s budget. Third
        commit running that a protocol cure was witnessed against a
        stream the provider never sends."""
        with self.assertRaises(CallAborted) as caught:
            self._call("anthropic_pinging", first=0.4, per_frame=0.1)
        self.assertEqual(caught.exception.cause, "first_progress")
        self.assertLess(self.clock.elapsed, 0.8)

    def test_UNPARSEABLE_frames_are_not_the_model_answering_either(self):
        """The denylist counted them as progress, so a garbage-spraying
        provider bought the same 7.5x budget — including `[DONE]`, the
        sentinel a whole commit removed from the transport."""
        with self.assertRaises(CallAborted) as caught:
            self._call("anthropic_garbage_then_pings", first=0.4,
                       per_frame=0.1)
        self.assertEqual(caught.exception.cause, "first_progress")
        self.assertLess(self.clock.elapsed, 0.6)

    def test_a_KEEP_ALIVE_is_not_the_model_answering(self):
        """§5.1's 4.0s budget exists to catch a provider that has not
        produced a first token. A door measured a provider emitting ZERO
        model output riding 30.00s on documented `ping` frames against
        4.01s without them — 7.5x the law, and the immutable row then
        naming `hard_timeout` when the truth was that no token ever
        came. `is_terminal` moved to the adapter and this did not."""
        with self.assertRaises(CallAborted) as caught:
            self._call("anthropic_pinging", first=0.4, per_frame=0.1)
        self.assertEqual(caught.exception.cause, "first_progress",
                         "a keep-alive was counted as the model answering")
        self.assertLess(self.clock.elapsed, 0.8,
                        f"rode {self.clock.elapsed:.2f}s of keep-alives "
                        "against a 0.4s first-progress budget")

    def test_model_TEXT_containing_the_terminal_frame_does_not_end_it(self):
        """THE FIREWALL PROPERTY, and it had no witness in the commit
        whose whole subject was the terminator: `"message_stop" in data`
        passed all 235 tests, and it lets untrusted model text end the
        stream early and seal a truncated answer as complete."""
        out = self._call("anthropic_delta_says_message_stop")
        self.assertEqual(len(out["events"]), 4,
                         "the stream ended on model TEXT, not on the "
                         "provider's own terminal frame")

    def test_a_TRUNCATED_stream_carries_the_frames_it_did_receive(self):
        """An ANONYMOUS hangup — no terminal frame, no error frame. The
        frames that did arrive are the only record of how far the answer
        got, and the runner now seals that count. (A NAMED failure is a
        different fact and has its own witness.)"""
        from packages.spine.understand.client import StreamTruncated
        with self.assertRaises(StreamTruncated) as caught:
            self._call("anthropic_cut_short")
        # WHICH frames, not merely that some exist: a mutation setting
        # `events` to a constant satisfied `assertTrue` and survived.
        events = caught.exception.events
        self.assertEqual(len(events), 2)
        self.assertIn("message_start", events[0])
        self.assertIn("text_delta", events[-1],
                      "the frames received before the cut were lost")

    def test_an_IN_BAND_error_ends_the_call_and_keeps_its_name(self):
        """A 529 the provider named, on a socket it kept warm, rode the
        full 30s cap and sealed `hard_timeout` with the payload
        nowhere — the wrong cause AND the lost reason, on the one
        failure class a retry policy most wants to read."""
        from packages.spine.understand.client import ProviderStreamError
        # The socket stays warm and the clock stands still, so nothing but
        # the named error can end this call.
        with self.assertRaises(ProviderStreamError) as caught:
            self._call("error_socket_warm")
        self.assertEqual(caught.exception.kind, "overloaded_error")
        # …AND when `error` is not a dict. `err or {}` looked equivalent
        # and was not: a bare string raised inside the try and was
        # swallowed as if the frame were ordinary.
        with self.assertRaises(ProviderStreamError) as caught:
            self._call("error_not_a_dict")
        # AND WHAT IT SEALS. Asserting only that it raises let a mutant
        # invent a type for the malformed frame and survive. The record
        # must say the honest generic — the provider reported a failure
        # we could not name — never a kind nobody sent.
        self.assertEqual(caught.exception.kind, "error")

    def test_every_returned_frame_is_BOUNDED(self):
        """REPLACES A SOURCE-TEXT TRIPWIRE, and then caught the cure
        itself being false: `readline(65536)` returned a 130 851-byte
        line, because the argument caps the underlying READS, not the
        line. The bound is ours to enforce, and an oversized frame is a
        protocol violation — one unterminated line took RSS from 20.9 MB
        to 4063.8 MB."""
        from packages.spine.understand.client import ProviderStreamError
        # A LEGAL LARGE FRAME MUST SURVIVE. The 64 KB cap killed the
        # vendor's own documented `web_search_tool_result` shape — the
        # allowlist P0 inverted, inside its own cure.
        out = self._call("legal_large_frame")
        self.assertEqual(len(out["events"]), 2)
        # …an over-cap single frame aborts…
        with self.assertRaises(ProviderStreamError) as caught:
            self._call("one_giant_line")
        self.assertEqual(caught.exception.kind, "oversized_frame")

    def test_the_TOTAL_is_bounded_even_when_every_frame_is_legal(self):
        """`MAX_FRAME_BYTES` bounds ONE frame and never bounded
        accumulation: a provider sending only legal 65 088-byte frames
        reached +417.9 MB in 2.01s — about 6.2 GB at the 30s backstop,
        per concurrent call. That is the harm the previous commit said
        it had cured, at larger magnitude, through frames that never
        trip the per-frame check."""
        from packages.spine.understand.client import ProviderStreamError
        with self.assertRaises(ProviderStreamError) as caught:
            self._call("many_legal_frames")
        self.assertEqual(caught.exception.kind, "oversized_stream")
        # WHERE the cap sits, not merely that one exists. A LITERAL, not
        # `MAX_STREAM_BYTES` — a mutant moves the constant and any
        # assertion phrased in terms of it moves along quietly.
        self.assertLess(_Server.served, 16 * 1024 * 1024,
                        f"{_Server.served / 1e6:.1f} MB crossed the wire "
                        "before the stream cap fired — a cap this loose "
                        "is a memory exhaustion with extra steps")

    def test_the_PROVIDERS_error_kind_survives_INTO_THE_ROW(self):
        """The cure stopped one layer short of the table it was about.
        `detail` is in `runs._PROSE_FIELDS` and is WITHHELD before the
        INSERT, so a door measured the named 529, the silent hangup, the
        oversized stream and the PRE-CURE row all sealing byte-identical.
        `failure_kind` is closed machine vocabulary and survives.

        Two different kinds, because a witness that pins one value
        cannot tell the field from a constant — the trap the comment
        three tests above already warns about.
        """
        from packages.spine.understand.client import (
            ProviderStreamError, StreamTruncated)
        import json as _json
        from packages.spine.understand import runs as R

        def sealed(exc):
            out = _out_for(exc)
            body, withheld = R._withhold_prose(out.model_dump(mode="json"))
            return _json.dumps(body, sort_keys=True)

        a = sealed(ProviderStreamError("overloaded_error", "Overloaded"))
        b = sealed(ProviderStreamError("api_error", "Internal"))
        c = sealed(StreamTruncated("cut", events=["x", "y"]))
        self.assertIn("overloaded_error", a)
        self.assertIn("api_error", b)
        self.assertIn("truncated", c)
        self.assertEqual(len({a, b, c}), 3,
                         "the three failures seal identically — which is "
                         "exactly what the cure was for")

    def test_OUR_abort_MID_CHUNK_is_still_OURS(self):
        """`IncompleteRead` subclasses `HTTPException`, not `OSError`,
        so the watchdog's shutdown landing mid-chunk — the normal state
        of a streaming provider — escaped the translation entirely. The
        row then blamed the wire for our own deadline, floored the card
        into the protected lane, and opened the breaker against a
        healthy provider."""
        with self.assertRaises(CallAborted) as caught:
            self._call("stall_MID_CHUNK")
        self.assertEqual(caught.exception.cause, "first_progress")

    def test_a_provider_HANGUP_mid_chunk_is_a_TRUNCATION(self):
        """The same bug's second face: the commoner real hangup raised
        `IncompleteRead`, so `truncated after N frame(s)` was
        unreachable and the row sealed the very `type(exc).__name__` the
        cure had replaced."""
        from packages.spine.understand.client import StreamTruncated
        with self.assertRaises(StreamTruncated):
            self._call("hangup_MID_CHUNK")

    def test_a_REFUSED_connection_is_not_dressed_as_a_timeout(self):
        # The precondition is the harness's own now (founder ruling Q-21): a
        # port that provably never listened, so a refused call can never be
        # confused with an accepted one by a fixture race. Every assertion
        # below is UNCHANGED — a refusal must raise OSError, must NOT be our
        # own CallAborted, and must be prompt.
        # PROMPT IS COUNTED, not timed: one dial, no wait beside it, one look
        # at the clock. It was a limit of 1.0 s, and a machine that stopped
        # this thread as it dialled turned it red with nothing wrong.
        dialling = []
        ticks = itertools.count(1000.0)         # each look finds 1 s gone

        port = _a_port_that_refuses()
        if port is None:
            # The sandbox can't create TCP endpoints. Exercise the same
            # client error path with the precise error a TCP dial returns.
            # Hosts with loopback access and CI verify the real refusal above.
            port = 47123

            def refuse(address, timeout, source_address):
                self.assertEqual(address, ("127.0.0.1", port))
                raise ConnectionRefusedError(errno.ECONNREFUSED, "Connection refused")

        else:
            refuse = socket.create_connection   # the real one

        def dial(*args):
            dialling.append(args)
            try:
                return refuse(*args)
            finally:
                dialling.clear()

        with patch.object(socket, "create_connection", autospec=True,
                          side_effect=dial) as attempted, \
                self.assertRaises(ConnectionRefusedError) as caught, \
                _waits_of_this_thread(but_not_while=dialling) as waits:
            stream_call(host="127.0.0.1", port=port,
                        path="/v1/messages", headers={}, body={},
                        on_progress=lambda: None, adapter=ANTHROPIC,
                        first_progress_seconds=4.0,
                        hard_timeout_seconds=30.0,
                        clock=lambda: next(ticks))
        attempted.assert_called_once()
        self.assertEqual(waits, Counter(), "the client sat on a refusal")
        self.assertEqual(next(ticks), 1001.0,
                         "the client watched its clock after a refusal")
        self.assertEqual(caught.exception.errno, errno.ECONNREFUSED)
        self.assertNotIsInstance(caught.exception, CallAborted,
                                 "WE did not abort this — the provider "
                                 "refused, and the row must say so")

    def test_a_WELL_BEHAVED_stream_returns_its_events(self):
        out = self._call("good")
        self.assertEqual(len(out["events"]), 3)


class TheRealClockTest(unittest.TestCase):
    """No `clock=`: what every caller of the product gets. The other witnesses
    move a clock of their own, so none of them can see a wrong default."""

    def test_a_SILENT_provider_is_aborted_in_REAL_time(self):
        """No upper limit in seconds judges the call: a machine may stop a
        thread for any time. What can make an abort late is judged by itself:
        here the clock the budget runs on, in the next test every wait of the
        watchdog, in `..._CALL_does_not_wait_once_its_socket_is_shut` every
        wait of the caller after it. NOT SEEN by any of them: a watchdog that
        is started late, a clock that is right at first and slow later, and a
        delay that only computes or waits by a call `_CAN_WAIT` lacks."""
        srv = _Server("silent")
        srv._stall = srv.over.wait              # silent, and moves no clock
        dogs, out = queue.Queue(), []

        class Dog(client._Watchdog):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                dogs.put(self)

        def work():
            try:
                with srv.wire.client_connection():
                    out.append(stream_call(
                        host="127.0.0.1", port=srv.port, path="/v1/messages",
                        headers={}, body={}, on_progress=lambda: None,
                        adapter=ANTHROPIC, first_progress_seconds=0.5,
                        hard_timeout_seconds=300.0))
            except BaseException as exc:        # noqa: BLE001 - judged below
                out.append(exc)

        call = threading.Thread(target=work, daemon=True)
        self.addCleanup(srv.close)
        self.addCleanup(call.join, _HANG)
        self.addCleanup(srv.over.set)           # runs first: it ends the call
        with patch.object(client, "_Watchdog", Dog):
            started = time.monotonic()
            call.start()
            dog = dogs.get(timeout=_HANG)
            # Read inside the budget's clock: whatever stops this thread
            # between two lines makes the real time in the middle no longer
            # than what that clock has to show.
            seen, since = dog._clock(), time.monotonic()
            call.join(0.2)
            passed = time.monotonic() - since
            self.assertGreaterEqual(
                dog._clock() - seen, passed / 2,
                f"{passed:.2f} s passed, and the clock the budget runs on "
                "stands still or is slow: a real abort comes too late")
            call.join(_HANG)
        self.assertFalse(call.is_alive(),
                         "a silent provider still holds the call")
        self.assertIsInstance(out[0], CallAborted)
        self.assertEqual(out[0].cause, "first_progress")
        self.assertGreaterEqual(time.monotonic() - started, 0.5,
                                "aborted a provider still inside its budget")

    def test_the_watchdog_waits_only_BETWEEN_two_looks_and_briefly(self):
        """A budget of 6 s: the watchdog looks with 6 s, 0.5 s and 0.04 s left,
        and once more when it is spent. How late an abort can be is how long
        it waits on that way: one short pause after each of the first three
        looks, and nothing before the first or after the last. The same for
        either budget, before any frame and after one."""
        for cause, first, hard in (("first_progress", 6.0, 30.0),
                                   ("hard_timeout", 30.0, 6.0)):
            for frames in (0, 1):
                with self.subTest(cause=cause, frames=frames):
                    looks = iter([1000.0] * frames
                                 + [1000.0, 1005.5, 1005.96, 1006.1])
                    pauses, shut = [], []
                    dog = client._Watchdog(
                        SimpleNamespace(shutdown=shut.append),
                        first_progress=first, hard_timeout=hard,
                        clock=lambda: next(looks), started=1000.0)
                    dog._stop.wait = pauses.append
                    with _waits_of_this_thread() as waits:
                        for _ in range(frames):
                            dog.progressed()
                        dog._watch()
                    self.assertEqual(waits, Counter(),
                                     "the watchdog waits beside its pause: a "
                                     "real abort comes too late")
                    self.assertEqual(len(pauses), 3,
                                     "one pause between two looks")
                    self.assertLessEqual(max(pauses), 0.25)
                    self.assertEqual(shut, [socket.SHUT_RDWR])
                    self.assertEqual(dog.cause, cause)


if __name__ == "__main__":
    unittest.main()
