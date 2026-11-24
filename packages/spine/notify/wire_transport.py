"""THE LOOPBACK TRANSPORT under the provider adapters (#502 slice 1): one request, one answer, and an honest
line between "never left" and "nobody knows".

UNWIRED. Nothing in the product constructs an adapter over this transport yet; slice 2 wires it into the worker
(after #512's SMS-1), with the "not attempted" handling its callers need. Until then every send in a started
product stays `unconfigured`, as `worker.main()` says.

**THE HOST IS A CONSTANT, AND THE CONFIGURATION IS A PORT.** `LOOPBACK` below is the only address this module can
connect to, and no URL is ever parsed: a configured string such as `http://127.0.0.1:8080@<elsewhere>/` cannot
smuggle a host in, because there is nothing to put it in (the attacker's P7). Raw sockets, never `urllib`, so no
proxy variable is honoured (P1: `urllib` sent a loopback request to `HTTP_PROXY`). No library here retries or
follows a redirect: there is no library here. A real provider's host, TLS context and bounded name resolution are
an act of activation (#550), not a change to make here quietly.

**THE LINE THAT DECIDES EVERYTHING: THE FIRST BYTE WRITTEN.** The caller builds the whole request as bytes before
this module is called, so a request that cannot be built never reaches a socket. Then `connect()`, which writes no
application byte; then one `sendall`. A failure before that `sendall` begins is `NotSent`: the request provably
never left. From the `sendall` on, any failure is `Unknown`, because the provider may have read it all. (A connect
that succeeds proves nothing about the far process; that is why a refused connect, not a quiet one, is the only
"not reached" this module believes.)

**TWO DEADLINES.** `connect_seconds` bounds the connect; `total_seconds` bounds the whole call, measured from its
start, and a watchdog thread shuts the socket down when it passes. Each read also waits no longer than the time
left (plus a small margin, so the watchdog is the one that fires), and no read starts once the deadline has
passed: a provider that dribbles one byte at a time cannot outlive the deadline (a per-read timeout alone is
defeated by that: `understand/client.py`'s measurement).

**AN ANSWER IS FINAL WHEN IT IS COMPLETE BY ITS OWN FRAMING, WHATEVER THE WATCHDOG DOES AFTER.** Content-Length and
chunked answers are complete the moment their last byte is read, and reading stops there: a provider that holds
the socket open after a complete answer costs nothing (P6), and a second answer on the same connection is never
read (one request per connection, `Connection: close`). A close-delimited answer is complete only if the far end
closed BEFORE the watchdog fired, decided under one lock, because after the watchdog's shutdown a read returns an
end-of-file that looks exactly like the provider's (P4). Interim 1xx answers are skipped, never taken as final
(P3: `http.client` returned a 103 as the answer and left the 201 unread). 101 is not skipped.

**NOTHING THIS MODULE RAISES CARRIES WHAT IT WAS GIVEN.** `NotSent` and `Unknown` carry one of the fixed reasons
below and nothing else; the operating system's own exception is discarded. The adapter turns them into the seam's
public vocabulary outside any `except` block, so no library exception travels on as a chained context.
"""
from __future__ import annotations

import re
import socket
import threading
import time
from dataclasses import dataclass

#: The only address this transport connects to.
LOOPBACK = "127.0.0.1"

#: How long past the total deadline a single read may still wait. The watchdog enforces the deadline; this margin
#: keeps each read's own timeout a belt behind it, so the watchdog is the one that fires and its "fired" flag is
#: what decides a close-delimited answer (below). Should the watchdog thread be starved, no read outlives the
#: deadline by more than this.
READ_MARGIN = 0.25

#: The most a provider's answer may hold, head and body together. A larger one is ambiguous: something answered
#: that is not the provider's small JSON.
REPLY_LIMIT = 64 * 1024

# The closed vocabulary of reasons. Fixed words; never a value.
NOT_REACHED = "not attempted: the provider could not be reached"
NOT_BUILT = "not attempted: the request could not be built"
DEADLINE = "no complete answer within the deadline"
ENDED = "the connection ended without a complete answer"
WRITE_FAILED = "the connection failed while the request was being written"
MALFORMED = "the answer was not a well-formed HTTP reply"
TOO_LARGE = "the answer exceeded the size limit"


class SendNotAttempted(Exception):
    """The send PROVABLY never left: the provider could not be reached, or the request could not be built, and
    nothing was written to a socket. It is the third word of the seam's vocabulary, beside `SendRefused` (the
    provider said no) and `SendAmbiguous` (nobody knows). A caller may try it again without risking a duplicate.

    It is defined HERE, once, while nothing is wired. Slice 2 moves it into `provider.py` beside the other two
    and re-exports it here (the move `sms.py` already made for those two), and teaches the callers what it means:
    the row stays queued, the page stays owed, the ask stays approved. Until then no caller catches it, and no
    caller can meet it, because no caller holds an adapter."""


class NotSent(Exception):
    """Internal: nothing was written. Carries one fixed reason."""

    def __init__(self, reason: str):
        super().__init__(reason)
        self.reason = reason


class Unknown(Exception):
    """Internal: bytes may have left and no complete answer came. Carries one fixed reason."""

    def __init__(self, reason: str):
        super().__init__(reason)
        self.reason = reason


@dataclass(frozen=True)
class Reply:
    """A complete, final answer: its status and its body (the head is read and checked, then dropped)."""
    status: int
    body: bytes


class _Watchdog:
    """Shuts the socket down when the total deadline passes, unless the answer was marked complete first."""

    def __init__(self, sock: socket.socket, seconds: float):
        self._sock = sock
        self._lock = threading.Lock()
        self._done = False
        self.fired = False
        self._timer = threading.Timer(max(0.0, seconds), self._fire)
        self._timer.daemon = True

    def start(self) -> None:
        self._timer.start()

    def _fire(self) -> None:
        with self._lock:
            if self._done:
                return
            self.fired = True
        try:
            self._sock.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass

    def finish(self) -> bool:
        """Mark the answer complete. False if the watchdog fired first."""
        with self._lock:
            if self.fired:
                return False
            self._done = True
            return True

    def cancel(self) -> None:
        self.finish()
        self._timer.cancel()


class _Reader:
    def __init__(self, sock: socket.socket, dog: _Watchdog, deadline: float):
        self.sock, self.dog, self.deadline = sock, dog, deadline
        self.buf = bytearray()

    def cut(self) -> str:
        """Why the answer is incomplete: the deadline, if the watchdog fired; otherwise the far end."""
        return DEADLINE if self.dog.fired else ENDED

    def more(self) -> bool:
        """Read once more within the time left. False at end of file."""
        left = self.deadline - time.monotonic()
        if left <= 0:
            raise Unknown(DEADLINE)
        try:
            self.sock.settimeout(left + READ_MARGIN)
            chunk = self.sock.recv(65536)
        except TimeoutError:
            raise Unknown(DEADLINE) from None
        except OSError:
            raise Unknown(self.cut()) from None
        if not chunk:
            return False
        if len(self.buf) + len(chunk) > REPLY_LIMIT:
            raise Unknown(TOO_LARGE)
        self.buf += chunk
        return True

    def find(self, marker: bytes, start: int) -> int:
        """The index of `marker` at or after `start`, reading as needed."""
        while True:
            i = self.buf.find(marker, start)
            if i >= 0:
                return i
            if not self.more():
                raise Unknown(self.cut())

    def need(self, end: int) -> None:
        """Read until the buffer holds `end` bytes."""
        while len(self.buf) < end:
            if not self.more():
                raise Unknown(self.cut())


_STATUS = re.compile(rb"\AHTTP/1\.[01] ([1-9]\d\d)(?: [^\r\n]*)?\Z")
_FIELD = re.compile(rb"\A([!#$%&'*+.^_`|~0-9A-Za-z-]+):[ \t]*([^\r\n]*?)[ \t]*\Z")
_HEX = re.compile(rb"\A[0-9A-Fa-f]{1,8}\Z")
_DIGITS = re.compile(rb"\A\d{1,9}\Z")


def _head(raw: bytes) -> tuple[int, dict[bytes, list[bytes]]]:
    lines = raw.split(b"\r\n")
    status = _STATUS.match(lines[0])
    if status is None:
        raise Unknown(MALFORMED)
    fields: dict[bytes, list[bytes]] = {}
    for line in lines[1:]:
        field = _FIELD.match(line)
        if field is None:
            raise Unknown(MALFORMED)
        fields.setdefault(field.group(1).lower(), []).append(field.group(2))
    return int(status.group(1)), fields


def _body(r: _Reader, status: int, fields: dict, pos: int) -> bytes:
    if status in (204, 304) or 100 <= status < 200:
        return b""
    encodings = fields.get(b"transfer-encoding")
    lengths = fields.get(b"content-length")
    if encodings is not None:
        if lengths is not None or [e.lower() for e in encodings] != [b"chunked"]:
            raise Unknown(MALFORMED)
        return _chunked(r, pos)
    if lengths is not None:
        if len(set(lengths)) != 1 or not _DIGITS.match(lengths[0]):
            raise Unknown(MALFORMED)
        end = pos + int(lengths[0])
        r.need(end)
        return bytes(r.buf[pos:end])  # complete by its framing: final
    # Close-delimited: complete only if the far end closed before the watchdog fired.
    while r.more():
        pass
    if not r.dog.finish():
        raise Unknown(DEADLINE)
    return bytes(r.buf[pos:])


def _chunked(r: _Reader, pos: int) -> bytes:
    body = bytearray()
    while True:
        eol = r.find(b"\r\n", pos)
        size_field = bytes(r.buf[pos:eol]).split(b";", 1)[0].strip()
        if not _HEX.match(size_field):
            raise Unknown(MALFORMED)
        size = int(size_field, 16)
        pos = eol + 2
        if size == 0:
            while True:  # trailers, up to the empty line
                eol = r.find(b"\r\n", pos)
                line = bytes(r.buf[pos:eol])
                pos = eol + 2
                if not line:
                    return bytes(body)
        r.need(pos + size + 2)
        if r.buf[pos + size:pos + size + 2] != b"\r\n":
            raise Unknown(MALFORMED)
        body += r.buf[pos:pos + size]
        pos += size + 2


def _reply(r: _Reader) -> Reply:
    pos = 0
    while True:
        end = r.find(b"\r\n\r\n", pos)
        status, fields = _head(bytes(r.buf[pos:end]))
        pos = end + 4
        if 100 <= status < 200 and status != 101:
            continue  # interim: the final answer follows
        return Reply(status, _body(r, status, fields, pos))


def exchange(port: int, request: bytes, *, connect_seconds: float, total_seconds: float) -> Reply:
    """Send `request` (complete bytes) to `LOOPBACK:port` and return the one final answer, or raise `NotSent`
    (nothing written) or `Unknown` (bytes may have left; no complete answer)."""
    deadline = time.monotonic() + total_seconds
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        try:
            sock.settimeout(min(connect_seconds, total_seconds))
            sock.connect((LOOPBACK, port))
        except OSError:
            raise NotSent(NOT_REACHED) from None
        left = deadline - time.monotonic()
        if left <= 0:
            raise NotSent(NOT_REACHED)  # connected too late to write: still nothing written
        dog = _Watchdog(sock, left)
        dog.start()
        try:
            try:
                sock.settimeout(left)
                sock.sendall(request)
            except OSError:
                raise Unknown(DEADLINE if dog.fired else WRITE_FAILED) from None
            return _reply(_Reader(sock, dog, deadline))
        finally:
            dog.cancel()
    finally:
        sock.close()
