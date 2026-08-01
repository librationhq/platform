"""The client seam — §5.1's budgets made REAL, on the socket.

A door named this as the root of every finding in the runner, and it was
right: **the pipeline awaits a call it cannot cancel and infers the
provider's state from a callback it cannot verify.** Everything fixable
inside the runner has been fixed — first-progress is a timestamp it
owns, a completed call counts as progress, a never-dispatched step has
its own cause. What is left cannot be fixed there at all. §5.1 says "no
first token/streaming progress within it ⇒ **the call aborts**", and a
runner can only stop WAITING. Only the layer holding the socket can
stop the call.

**THE MEASUREMENT THIS MODULE IS SHAPED BY: a socket timeout is per
socket OPERATION, not a call deadline.** With
`http.client.HTTPConnection(timeout=1.0)` against a server dribbling one
byte every 0.3s for 3.0s:

    read COMPLETED in 3.07s, 10 bytes

Every recv resets it. So a provider emitting a token every three seconds
forever satisfies any socket timeout while blowing every budget in §5.1
— and that is not an exotic failure, it is what a degraded streaming
endpoint looks like. A client that set only the socket timeout would
read as correct and guard nothing, exactly like the `Event.wait()` flag
that measured no lateness at all.

So there are TWO mechanisms and they do different jobs:

* the **socket timeout** catches a connection that is simply dead, fast,
  without waiting for the budget; and
* the **watchdog** enforces §5.1's actual deadlines against elapsed wall
  time, whatever the stream is dribbling.

**AND THE ABORT IS A SHUTDOWN, NOT A RETURN.** The watchdog calls
`shutdown(SHUT_RDWR)` on the socket, which UNBLOCKS the pending `recv`
in the calling thread. That is the whole point: a client that merely
returns leaves the worker parked on a socket forever, and the runner's
daemon threads are unbounded in LIFETIME precisely because nothing could
end them. This ends them.

**AND IT UNBLOCKS BY RETURNING EOF, NOT BY RAISING** — the first draft
of this docstring said "raise", and red-first proved otherwise within a
minute. It matters far more than a word: the read loop below exits
NORMALLY on an abort, so without the explicit check after it, a call we
killed mid-stream would return its partial events as a complete answer
— half a model's reply sealed into an immutable row under a
`step_completed` literal. Both the abort paths and the normal exit
therefore ask the watchdog whether IT ended the call.

CREDENTIAL-FREE BY CONSTRUCTION: `stream_call` is pure transport — host,
headers and body are arguments. Every law here is witnessed against a
local server that refuses, stalls, dribbles, half-answers or lies. The
credentialed half (which endpoint, which key, which pinned model) rides
Q-8 and Q-9 and is a thin factory over this.

**AND "PURE TRANSPORT" IS A CLAIM THIS MODULE ONCE BROKE IN ITS OWN
FIRST DRAFT.** It terminated a stream on `data: [DONE]` — which is the
**OpenAI** Chat Completions sentinel. The Anthropic Messages API never
emits it: its stream runs `message_start → content_block_start →
content_block_delta* → content_block_stop → message_delta →
message_stop`. A door measured what that would have cost the moment a
real provider was wired in: **every successful stream discarded as
truncated.** Through the real runner, a provider answering perfectly
gave 1 of 8 steps dispatched, U1 abstaining as `transport_error`, the
gate closing on the other seven — every card reaching a human with
NOTHING understood, the immutable row blaming the wire for our own
sentinel, and the breaker never opening because one sample per card
never signals a fault. Worse, this same slice had promoted
`transport_error` into §5.1a(iv)'s outage set, so every card in the
system would have been floored and the protected lane's scarcity would
have collapsed.

The lesson is the layering, not the token: a transport that asserts a
provider's protocol GUARANTEES this bug class. `is_terminal` is required
and has no default, so the question "how does this provider say it is
finished" must be answered by whoever knows.
"""
from __future__ import annotations

import http.client
import json
from collections import namedtuple
import socket
import threading
import time

#: The socket's own per-operation timeout. NOT the deadline — see the
#: module docstring.
#:
#: **IT WAS 5.0s, AND ITS OWN COMMENT ("never so large that it masks the
#: watchdog") WAS FALSE**: §5.1's first-progress budget is 4.0s, so 5.0
#: masked it exactly. Worse, the watchdog was armed AFTER `connect()`,
#: so the connect and TLS handshake ran with no watchdog at all and only
#: that oversized timeout to bound them — a door measured a blackholed
#: provider taking **5.01s** against a law that aborts at 4 and promises
#: the card lands raw in triage inside 5. This module's whole thesis,
#: unapplied to its own first ten lines.
#:
#: It is derived from the call's own budget now, and the watchdog's
#: clock starts BEFORE the connect, so the deadline covers every second
#: the call actually costs.
def _socket_timeout(first_progress: float, hard_timeout: float) -> float:
    return max(0.05, min(first_progress, hard_timeout))


#: What a client may hand back. ONE definition; `pipeline.py` imports
#: it rather than restating it.
ABORT_CAUSES = frozenset({"first_progress", "hard_timeout", "refusal"})


class CallAborted(Exception):
    """We ended the call. Carries WHICH budget ran out.

    A distinct type because the runner must be able to tell "we stopped
    it" from "the provider failed" — sealing the wrong one into an
    immutable `ai_runs` row is the lie class this slice keeps finding.
    """

    def __init__(self, cause: str):
        super().__init__(cause)
        # THE SET LIVES IN ONE PLACE. Three files stated three
        # different allowed sets (this comment: 2 · `_ABORT_CAUSES`: 3 ·
        # `contracts.Abstained`: 8), and a door measured what the
        # runner's clamp then did with the difference: `invalid_output`
        # and `low_confidence` — excluded BY NAME from §5.1a(iv)'s
        # outage set because "the model answered, just badly" — were
        # silently converted to `transport_error` and FLOORED into the
        # protected lane.
        if cause not in ABORT_CAUSES:
            raise ValueError(f"unmodelled abort cause {cause!r}")
        self.cause = cause


class ProviderHTTPError(RuntimeError):
    """The provider answered with a status, and it was a refusal."""


class StreamTruncated(RuntimeError):
    """The stream ended before the provider said it was done.

    Carries the frames it did receive: a documented mid-stream `error`
    event (`overloaded_error`, a 529) arrives IN BAND and ends the
    stream without a terminal frame, and discarding the payload threw
    away the one thing that said which failure it was — the exact
    flattening `ProviderHTTPError` exists to refuse out of band.
    """

    def __init__(self, message: str, events: list[str] | None = None):
        super().__init__(message)
        self.events = events or []


class _Watchdog:
    """Enforces both deadlines against ELAPSED time, and aborts for real.

    Its own object, not an inline timer, because `first_progress` stops
    mattering the moment a first token arrives and the deadline it
    enforces has to change at that instant — a one-shot timer armed at
    call time would either abort a healthy long stream or never fire.
    """

    def __init__(self, sock, first_progress: float, hard_timeout: float,
                 clock=time.monotonic, started: float | None = None):
        self._sock = sock
        self._clock = clock
        # `started` is passed in so the budget COVERS THE CONNECT. Taking
        # it here started the clock after the handshake, which is the
        # window a door measured running unguarded.
        self._started = clock() if started is None else started
        self._first_progress = first_progress
        self._hard_timeout = hard_timeout
        self._progressed = False
        self._lock = threading.Lock()
        self.cause: str | None = None
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._watch, daemon=True,
                                        name="u-client-watchdog")

    def start(self) -> None:
        self._thread.start()

    def progressed(self) -> None:
        with self._lock:
            self._progressed = True

    def _deadline(self) -> tuple[float, str]:
        with self._lock:
            if self._progressed:
                return self._started + self._hard_timeout, "hard_timeout"
            return (self._started + min(self._first_progress,
                                        self._hard_timeout),
                    "first_progress")

    def _watch(self) -> None:
        while not self._stop.is_set():
            deadline, cause = self._deadline()
            remaining = deadline - self._clock()
            if remaining <= 0:
                self.cause = cause
                # SHUTDOWN, not close: this is what makes the blocked
                # recv in the calling thread RAISE. Closing alone can
                # leave it parked on a file descriptor nobody will
                # feed.
                try:
                    self._sock.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass                    # already gone; nothing owed
                return
            # Re-check often enough that a first token arriving late in
            # the first-progress window still moves the deadline before
            # the old one fires.
            self._stop.wait(min(remaining, 0.05))

    def cancel(self) -> None:
        self._stop.set()


def anthropic_is_progress(data: str) -> bool:
    """Is this frame the MODEL answering, or the API keeping warm?

    **A `ping` is not progress**, and the Anthropic contract documents
    it appearing "any number of" times — including while a slow first
    token is still coming, which is precisely the case §5.1's 4.0s
    budget exists to catch. A door measured a provider producing ZERO
    model output riding **30.00s** on keep-alives against **4.01s**
    without them: 7.5x the law-quoted budget, and the immutable
    degradation row then names `hard_timeout` when the truth was that
    the first token never arrived.

    **AN ALLOWLIST, BECAUSE THE DENYLIST WAS INERT AGAINST THE REAL
    STREAM.** The first version filtered `ping` alone — but the
    documented sequence this module's own docstring quotes runs
    `message_start → content_block_start → content_block_delta*`, and
    the first two BOTH precede any ping and BOTH carry zero model text
    (`content_block_start` ships `"text":""`). A door measured the real
    contract riding **30.01s** against §5.1's 4.0s budget: 7.5x the law,
    the ≤5s raw-card promise blown six times over, and the immutable row
    naming `hard_timeout` when no token ever arrived — the exact harm
    the denylist was written to cure, reachable through the documented
    frame ORDER. My fixture had sent pings and nothing else: a stream
    shape the API never emits.

    Every one of the 17 adversarial inputs that `anthropic_is_terminal`
    refuses correctly ALSO returned True from the denylist twin —
    including `[DONE]`, the sentinel a whole commit removed from the
    transport. The adversarial suite was run against one twin and not
    the other, in the commit whose subject was the twin.

    Only a `content_block_delta` is the model answering. An empty answer
    is still safe: a stream that terminates with no delta returns
    normally, and `_await_round` already counts completion inside the
    budget as progress.
    """
    try:
        return json.loads(data).get("type") == "content_block_delta"
    except (ValueError, AttributeError):
        return False


def anthropic_is_terminal(data: str) -> bool:
    """The Anthropic Messages API's own terminal frame.

    `message_stop` — not `[DONE]`, which belongs to a different vendor's
    protocol and was in this file until a door caught it.
    """
    try:
        return json.loads(data).get("type") == "message_stop"
    except (ValueError, AttributeError):
        return False


#: ONE adapter, because two callables can be handed over inconsistently
#: — and the shipped pair ALREADY disagreed, giving opposite answers on
#: all 17 adversarial inputs with nothing comparing them. Not the
#: sentinel bug again (transport no longer asserts protocol) but its
#: successor in the same class: one provider's protocol answered in two
#: places.
Adapter = namedtuple("Adapter", "is_terminal is_progress")
ANTHROPIC = Adapter(anthropic_is_terminal, anthropic_is_progress)


def stream_call(*, host: str, port: int, path: str, headers: dict,
                body: dict, on_progress, first_progress_seconds: float,
                hard_timeout_seconds: float, adapter: Adapter,
                tls: bool = False) -> dict:
    """POST a streaming request; return the assembled JSON payload.

    `on_progress` is called ONCE, on the first streamed event — which is
    what makes §5.1's first-progress budget a statement about the
    PROVIDER rather than about total latency.
    """
    cls = http.client.HTTPSConnection if tls else http.client.HTTPConnection
    started = time.monotonic()
    conn = cls(host, port,
               timeout=_socket_timeout(first_progress_seconds,
                                       hard_timeout_seconds))
    dog = None
    try:
        # The connect is bounded by the SOCKET timeout, which is now at
        # most the first-progress budget; everything after it is bounded
        # by the watchdog, whose clock started before the connect.
        conn.connect()
        # THE READ PHASE GETS A GENEROUS SOCKET TIMEOUT, and that is not
        # a retreat — it is what makes the watchdog the only deadline.
        # A buffered socket reader CANNOT BE RESUMED after a timeout
        # ("cannot read from timed out object"), so a socket timeout
        # shorter than a legitimate inter-token gap does not poll, it
        # DESTROYS the stream. The budget therefore bounds the CONNECT
        # (above, where nothing else can) and the watchdog bounds
        # everything after it (where it can act on elapsed time whatever
        # the stream is dribbling).
        # CLAMPED, like its sibling. `hard = -5.0` gave
        # `settimeout(0.0)` — a NON-BLOCKING socket, every recv raising
        # `BlockingIOError` — and anything lower raised `ValueError`.
        conn.sock.settimeout(max(0.05, hard_timeout_seconds) + 5.0)
        dog = _Watchdog(conn.sock, first_progress_seconds,
                        hard_timeout_seconds, started=started)
        dog.start()
        conn.request("POST", path, body=json.dumps(body),
                     headers={**headers, "accept": "text/event-stream"})
        resp = conn.getresponse()
        if resp.status >= 400:
            # A refusal the provider MADE, distinct from one we made.
            # Its own type so the sealed `detail` says more than
            # "RuntimeError" — 429, 401 and 529 want different responses
            # and flattening them is docketed.
            raise ProviderHTTPError(f"provider returned HTTP {resp.status}")
        chunks: list[str] = []
        first = True
        done = False
        while True:
            # BOUNDED. `http.client` caps HEADER lines at 65 536 and the
            # body at none: a door fed one unterminated line and measured
            # RSS go from 20.9 MB to 4063.8 MB inside a 4.2s budget. At §5.1's
            # 30s backstop that is multi-gigabyte, and an OOM takes every
            # concurrent card with it.
            line = resp.readline(65536)
            if not line:
                break
            line = line.strip()
            if not line.startswith(b"data:"):
                continue
            data = line[5:].strip().decode("utf-8", "replace")
            chunks.append(data)
            # THE PROVIDER SAYS WHAT COUNTS AS PROGRESS, TOO. This fired
            # on the first `data:` line whatever it was — the same guess
            # the sentinel was, one field over. `is_terminal` moved to
            # the adapter in the commit that found it; `on_progress` did
            # not, and a documented keep-alive then bought a stalled
            # provider 7.5x §5.1's budget while the row named the wrong
            # one.
            if first and adapter.is_progress(data):
                first = False
                dog.progressed()
                on_progress()
            # THE PROVIDER SAYS WHEN IT IS FINISHED. This module does
            # not get to guess, and guessing is exactly what `[DONE]`
            # was.
            if adapter.is_terminal(data):
                done = True
                break
        # DID WE END THIS? `shutdown(SHUT_RDWR)` makes the pending recv
        # return EOF — b"" — rather than raise, so the read loop above
        # exits NORMALLY on an abort and a truncated stream would be
        # returned as a complete answer. Red-first caught it here; in
        # production it would have sealed half a model's reply into an
        # immutable `ai_runs` row under a `step_completed` literal.
        if dog.cause is not None:
            raise CallAborted(dog.cause)
        # AND A STREAM THE PROVIDER TRUNCATED IS NOT AN ANSWER EITHER.
        # Red-first caught this for OUR abort; the provider hanging up
        # mid-stream is the commoner case and the identical harm — a
        # door sent headers-then-close and got `{'events': []}` with no
        # error, and half a stream indistinguishable from a whole one.
        # The runner turns this into an abstention, so the card still
        # reaches an operator: degraded to a good inbox, never silence.
        if not done:
            raise StreamTruncated(
                f"stream ended after {len(chunks)} event(s) without the "
                "provider's terminal frame — a truncated answer is not a "
                "short one", events=chunks)
        return {"events": chunks}
    except OSError as exc:
        # The watchdog's shutdown surfaces here. Its cause is OURS and
        # must never be reported as the provider failing to answer.
        if dog is not None and dog.cause is not None:
            raise CallAborted(dog.cause) from exc
        raise
    finally:
        if dog is not None:
            dog.cancel()
        conn.close()
