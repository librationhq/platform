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
"""
from __future__ import annotations

import http.client
import json
import socket
import threading
import time

#: The socket's own timeout. NOT the deadline — see the module
#: docstring. Small enough that a dead connection is noticed promptly
#: and never so large that it masks the watchdog.
SOCKET_TIMEOUT_SECONDS = 5.0


class CallAborted(Exception):
    """We ended the call. Carries WHICH budget ran out.

    A distinct type because the runner must be able to tell "we stopped
    it" from "the provider failed" — sealing the wrong one into an
    immutable `ai_runs` row is the lie class this slice keeps finding.
    """

    def __init__(self, cause: str):
        super().__init__(cause)
        self.cause = cause          # "first_progress" | "hard_timeout"


class _Watchdog:
    """Enforces both deadlines against ELAPSED time, and aborts for real.

    Its own object, not an inline timer, because `first_progress` stops
    mattering the moment a first token arrives and the deadline it
    enforces has to change at that instant — a one-shot timer armed at
    call time would either abort a healthy long stream or never fire.
    """

    def __init__(self, sock, first_progress: float, hard_timeout: float,
                 clock=time.monotonic):
        self._sock = sock
        self._clock = clock
        self._started = clock()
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


def stream_call(*, host: str, port: int, path: str, headers: dict,
                body: dict, on_progress, first_progress_seconds: float,
                hard_timeout_seconds: float, tls: bool = False) -> dict:
    """POST a streaming request; return the assembled JSON payload.

    `on_progress` is called ONCE, on the first streamed event — which is
    what makes §5.1's first-progress budget a statement about the
    PROVIDER rather than about total latency.
    """
    cls = http.client.HTTPSConnection if tls else http.client.HTTPConnection
    conn = cls(host, port, timeout=SOCKET_TIMEOUT_SECONDS)
    dog = None
    try:
        conn.connect()
        dog = _Watchdog(conn.sock, first_progress_seconds,
                        hard_timeout_seconds)
        dog.start()
        conn.request("POST", path, body=json.dumps(body),
                     headers={**headers, "accept": "text/event-stream"})
        resp = conn.getresponse()
        if resp.status >= 400:
            # A refusal the provider MADE, distinct from one we made.
            raise RuntimeError(f"provider returned HTTP {resp.status}")
        chunks: list[str] = []
        first = True
        while True:
            line = resp.readline()
            if not line:
                break
            line = line.strip()
            if not line.startswith(b"data:"):
                continue
            if first:
                first = False
                dog.progressed()
                on_progress()
            data = line[5:].strip()
            if data == b"[DONE]":
                break
            chunks.append(data.decode("utf-8", "replace"))
        # DID WE END THIS? `shutdown(SHUT_RDWR)` makes the pending recv
        # return EOF — b"" — rather than raise, so the read loop above
        # exits NORMALLY on an abort and a truncated stream would be
        # returned as a complete answer. Red-first caught it here; in
        # production it would have sealed half a model's reply into an
        # immutable `ai_runs` row under a `step_completed` literal.
        if dog.cause is not None:
            raise CallAborted(dog.cause)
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
