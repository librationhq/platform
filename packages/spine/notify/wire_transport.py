"""THE LOOPBACK TRANSPORT under the provider adapters (#502 slice 1): one request, one answer, and an honest
line between "never left" and "nobody knows".

WIRED BY A PORT (#502 slice 2): a started worker given the provider fake's port sends through it (`notify/wires.py`).
`connect` opens the connection writing nothing, and `Connection.exchange` writes the request, so a caller can move
its record between the two and leave a row owed when the provider cannot be reached (`provider.opened`).

**THE HOST IS A CONSTANT, AND THE CONFIGURATION IS A PORT.** `LOOPBACK` below is the only address this module can
connect to, and no URL is ever parsed: a configured string such as `http://127.0.0.1:8080@<elsewhere>/` cannot
smuggle a host in, because there is nothing to put it in (the attacker's P7). Raw sockets, never `urllib`, so no
proxy variable is honoured (P1). No library here retries or follows a redirect, and no name is resolved (the host
is a numeric literal). A real provider's host, TLS context and bounded name resolution are an act of activation
(#550), not a change to make here quietly.

**THE LINE THAT DECIDES EVERYTHING: THE FIRST BYTE WRITTEN.** The caller builds the whole request as bytes before
this module is called, so a request that cannot be built never reaches a socket. Then `connect()`, which writes no
application byte; then one `sendall`. A failure before that `sendall` begins is `NotSent`: the request provably
never left. From the `sendall` on, any failure is `Unknown`, because the provider may have read some or all of it.

**ONE DEADLINE, OVER WAITING AND OVER WORK.** Every blocking call (the connect, the write, each read) is given the
time left on a monotonic clock as its socket timeout, and the connect is also held to `connect_seconds`. Every read
past `deadline` performs at most one non-blocking drain (`_drain()`), and all parsing over already-buffered or
already-drained bytes is strictly bounded O(N) by `REPLY_LIMIT`, `HEAD_FIELDS`, `HEAD_LINE`, and `CHUNK_LINE` so a
complete answer already in hand is never dropped as ambiguous (#3321). There is no watchdog thread: a second mechanism
no test can tell from the first is not kept.

**EVERY PIECE OF PARSING IS LINEAR IN THE BYTES IT READS, AND NO PATTERN TOUCHES A REPLY BYTE.** Round one's
reviewer measured a lazy regular expression over a header value taking 11 s on one 64 KiB line, after the last read
and holding the interpreter (A1-QUADRATIC-HEAD). A cap on bytes is not a bound on work. So the reply is parsed with
plain splits, partitions, strips, slices and `bytes.translate`, each one pass; the search for a line's end resumes
where the last search stopped, so a reply that arrives a byte at a time is scanned once. And a head is held to at
most `HEAD_FIELDS` lines of at most `HEAD_LINE` bytes, and a chunk-size line to `CHUNK_LINE` bytes: anything beyond
them is "not a well-formed HTTP reply".

**WHEN THE TIME IS SPENT.** Nothing more is waited for and nothing more is read. Bytes that have ALREADY arrived
are taken once, without waiting: one non-blocking drain of the socket, up to `REPLY_LIMIT`, until it has nothing more
or the far end has closed. If those already-drained bytes complete an answer by its own framing (Content-Length,
chunked, or close-delimited whose close is among them), parsing finishes over that bounded buffer and that answer is
final, because nothing is guessed and no further read is made. Otherwise: no complete answer within the deadline
(ambiguous). Round one's side note was the close-delimited case: its close had arrived, and the answer was thrown
away unread.

**AN ANSWER IS FINAL WHEN IT IS COMPLETE BY ITS OWN FRAMING.** Content-Length and chunked answers are complete the
moment their last byte is read, and reading stops there: a provider that holds the socket open after a complete
answer costs nothing (P6), and a second answer on the same connection is never read (one request per connection,
`Connection: close`). A close-delimited answer is complete only at the far end's close; a reset is never a close.
Interim 1xx answers are skipped, never taken as final (P3). 101 is not skipped.

**NOTHING THIS MODULE RAISES CARRIES WHAT IT WAS GIVEN.** `NotSent` and `Unknown` carry one of the fixed reasons
below and nothing else; the operating system's own exception is discarded. The adapter turns them into the seam's
public vocabulary outside any `except` block, so no library exception travels on as a chained context.
"""
from __future__ import annotations

import math
import socket
import time
from dataclasses import dataclass

#: The only address this transport connects to.
LOOPBACK = "127.0.0.1"

#: Upper bound on socket timeouts (seconds): well below C `time_t` / `poll()`
#: overflow ceilings across all platforms while far above any real RPC deadline.
_MAX_TIMEOUT_SECONDS = 86_400


def _valid_timeout(value) -> bool:
    if type(value) is int:
        return 0 < value <= _MAX_TIMEOUT_SECONDS
    if type(value) is float:
        return math.isfinite(value) and 0 < value <= _MAX_TIMEOUT_SECONDS
    return False


def _valid_deadline(value) -> bool:
    if type(value) is int:
        try:
            return math.isfinite(float(value))
        except OverflowError:
            return False
    if type(value) is float:
        return math.isfinite(value)
    return False

#: The most a provider's answer may hold, head and body together. A larger one is ambiguous: something answered
#: that is not the provider's small JSON.
REPLY_LIMIT = 64 * 1024
#: The longest head line (status line or field line) a reply may carry, in bytes.
HEAD_LINE = 8 * 1024
#: The most field lines one head, or one chunked answer's trailers, may carry.
HEAD_FIELDS = 100
#: The longest chunk-size line, extensions included, in bytes.
CHUNK_LINE = 1024

# The closed vocabulary of reasons. Fixed words; never a value.
NOT_REACHED = "not attempted: the provider could not be reached"
NOT_BUILT = "not attempted: the request could not be built"
DEADLINE = "no complete answer within the deadline"
ENDED = "the connection ended without a complete answer"
WRITE_FAILED = "the connection failed while the request was being written"
MALFORMED = "the answer was not a well-formed HTTP reply"
TOO_LARGE = "the answer exceeded the size limit"

#: The bytes a header field's name may be made of (RFC 9110's `token`).
_TOKEN = (b"!#$%&'*+-.^_`|~0123456789"
          b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz")
_HEX = b"0123456789ABCDEFabcdef"
_VERSIONS = (b"HTTP/1.1 ", b"HTTP/1.0 ")


# **MOVED, AND THE RE-EXPORT IS THE POINT** (#502 slice 2): `SendNotAttempted` was defined here while nothing was
# wired; it lives in `provider.py` beside `SendRefused` and `SendAmbiguous` now, because the callers catch by TYPE
# and a second class of the same name would be an `except` that silently fails to match.
from packages.spine.notify.provider import SendNotAttempted  # noqa: E402,F401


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


def _remaining(deadline: float) -> float:
    """Seconds left before `deadline` on the monotonic clock: the one bound every blocking call is given."""
    return deadline - time.monotonic()


def _remaining_checked(deadline: float) -> float:
    """Return finite positive seconds left before `deadline`, or raise `NotSent(NOT_REACHED)`."""
    try:
        rem = _remaining(deadline)
    except (OverflowError, TypeError, ValueError):
        raise NotSent(NOT_REACHED) from None
    if not (type(rem) in (int, float) and math.isfinite(rem) and rem > 0):
        raise NotSent(NOT_REACHED)
    return float(rem)


class _Reader:
    """The reply's bytes as they arrive, read only within the time left. `clock` is the monotonic clock; a test
    may hand in its own."""

    def __init__(self, sock, deadline: float, clock=time.monotonic):
        self.sock, self.deadline, self.clock = sock, deadline, clock
        self.buf = bytearray()
        self.eof = False      # the far end closed
        self.drained = False  # the one read after the time was spent has been made
        self._drain_error: str | None = None

    def _take(self, chunk: bytes) -> None:
        if len(self.buf) + len(chunk) > REPLY_LIMIT:
            raise Unknown(TOO_LARGE)
        self.buf += chunk

    def more(self) -> bool:
        """Read once more within the time left. True when bytes were added; False at the far end's close."""
        if self.eof:
            return False
        if self.drained:
            raise Unknown(self._drain_error or DEADLINE)
        raw_deadline = self.deadline
        if not _valid_deadline(raw_deadline):
            raise Unknown(DEADLINE)
        try:
            left = float(raw_deadline) - float(self.clock())
        except (OverflowError, TypeError, ValueError):
            raise Unknown(DEADLINE) from None
        if not math.isfinite(left):
            raise Unknown(DEADLINE)
        if left <= 0:
            return self._drain()
        timeout = min(left, float(_MAX_TIMEOUT_SECONDS))
        try:
            self.sock.settimeout(timeout)
            chunk = self.sock.recv(65536)
        except TimeoutError:
            return self._drain()
        except (OverflowError, ValueError):
            raise Unknown(DEADLINE) from None
        except OSError:
            raise Unknown(ENDED) from None  # a reset is never the far end's close
        if not chunk:
            self.eof = True
            return False
        self._take(chunk)
        return True

    def _drain(self) -> bool:
        """The time is spent: take, once and without waiting, what has already arrived."""
        if self.drained:
            raise Unknown(self._drain_error or DEADLINE)
        self.drained = True
        got = False
        try:
            self.sock.settimeout(0.0)
            while True:
                chunk = self.sock.recv(65536)
                if not chunk:
                    self.eof = True
                    break
                room = REPLY_LIMIT - len(self.buf)
                if len(chunk) > room:
                    if room > 0:
                        self.buf += chunk[:room]
                        got = True
                    self._drain_error = TOO_LARGE
                    break
                self.buf += chunk
                got = True
        except BlockingIOError:
            pass  # nothing more has arrived
        except OSError:
            self._drain_error = ENDED
        if got:
            return True
        if self.eof:
            return False
        raise Unknown(self._drain_error or DEADLINE)

    def find(self, marker: bytes, start: int) -> int:
        """The index of `marker` at or after `start`, reading as needed. Each search resumes where the last one
        stopped, so the bytes are scanned once however they arrive."""
        frm = start
        while True:
            i = self.buf.find(marker, frm)
            if i >= 0:
                return i
            frm = max(start, len(self.buf) - len(marker) + 1)
            if not self.more():
                raise Unknown(ENDED)

    def need(self, end: int) -> None:
        """Read until the buffer holds `end` bytes."""
        while len(self.buf) < end:
            if not self.more():
                raise Unknown(ENDED)


def _status(line: bytes) -> int:
    """`HTTP/1.1 201 Created` -> 201. Plain slices; anything else is malformed."""
    if line[:9] not in _VERSIONS:
        raise Unknown(MALFORMED)
    code = line[9:12]
    if len(code) != 3 or not code.isdigit() or code[:1] == b"0":
        raise Unknown(MALFORMED)
    if len(line) > 12 and line[12:13] != b" ":
        raise Unknown(MALFORMED)
    return int(code)


def _field(line: bytes) -> tuple[bytes, bytes]:
    """`Name: value` -> (lowercased name, value without surrounding blanks). One pass each: partition, translate,
    strip. A line with no colon, an empty name, a byte outside the token set in the name (obs-fold included) is
    malformed."""
    name, colon, value = line.partition(b":")
    if not colon or not name or name.translate(None, _TOKEN):
        raise Unknown(MALFORMED)
    return name.lower(), value.strip(b" \t")


def _lines(r: _Reader, raw: bytes) -> list[bytes]:
    """A head's lines, held to the caps; a bare CR or LF inside a line is malformed."""
    lines = raw.split(b"\r\n")
    if len(lines) - 1 > HEAD_FIELDS:
        raise Unknown(MALFORMED)
    for line in lines:
        if len(line) > HEAD_LINE or b"\r" in line or b"\n" in line:
            raise Unknown(MALFORMED)
    return lines


def _head(r: _Reader, raw: bytes) -> tuple[int, dict[bytes, list[bytes]]]:
    lines = _lines(r, raw)
    status = _status(lines[0])
    fields: dict[bytes, list[bytes]] = {}
    for line in lines[1:]:
        name, value = _field(line)
        fields.setdefault(name, []).append(value)
    return status, fields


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
        if len(set(lengths)) != 1 or not lengths[0].isdigit() or len(lengths[0]) > 9:
            raise Unknown(MALFORMED)
        end = pos + int(lengths[0])
        r.need(end)
        return bytes(r.buf[pos:end])  # complete by its framing: final
    # Close-delimited: complete only at the far end's close.
    while r.more():
        pass
    return bytes(r.buf[pos:])


def _chunked(r: _Reader, pos: int) -> bytes:
    body = bytearray()
    while True:
        eol = r.find(b"\r\n", pos)
        line = bytes(r.buf[pos:eol])
        if len(line) > CHUNK_LINE:
            raise Unknown(MALFORMED)
        size_field = line.partition(b";")[0].strip(b" \t")
        if not size_field or len(size_field) > 8 or size_field.translate(None, _HEX):
            raise Unknown(MALFORMED)
        size = int(size_field, 16)
        pos = eol + 2
        if size == 0:
            return _trailers(r, pos, body)
        r.need(pos + size + 2)
        if r.buf[pos + size:pos + size + 2] != b"\r\n":
            raise Unknown(MALFORMED)
        body += r.buf[pos:pos + size]
        pos += size + 2


def _trailers(r: _Reader, pos: int, body: bytearray) -> bytes:
    """A chunked answer is complete only at the empty line after its trailers."""
    count = 0
    while True:
        eol = r.find(b"\r\n", pos)
        line = bytes(r.buf[pos:eol])
        pos = eol + 2
        if not line:
            return bytes(body)
        count += 1
        if count > HEAD_FIELDS or len(line) > HEAD_LINE:
            raise Unknown(MALFORMED)
        _field(line)


def _reply(r: _Reader) -> Reply:
    pos = 0
    while True:
        end = r.find(b"\r\n\r\n", pos)
        status, fields = _head(r, bytes(r.buf[pos:end]))
        pos = end + 4
        if 100 <= status < 200 and status != 101:
            continue  # interim: the final answer follows
        return Reply(status, _body(r, status, fields, pos))


class Connection:
    """A connection to the provider with NOTHING WRITTEN on it yet (#502 slice 2): the caller moves its record to
    "handed to the wire" between `connect` and `exchange`, so a provider that cannot be reached leaves the record
    where it was. The one deadline started before the connect and runs on through the exchange."""

    def __init__(self, sock, deadline: float):
        if not _valid_deadline(deadline):
            raise NotSent(NOT_REACHED)
        self._sock = sock
        self._deadline = float(deadline)
        self._used = False

    def exchange(self, request: bytes) -> Reply:
        """Write `request` (complete bytes) and return the one final answer, or raise `NotSent` (the time ran out
        before the first byte) or `Unknown` (bytes may have left; no complete answer)."""
        if self._used:
            raise NotSent(NOT_BUILT)
        if type(request) is not bytes or not request:
            raise NotSent(NOT_BUILT)
        raw_deadline = self._deadline
        if not _valid_deadline(raw_deadline):
            raise NotSent(NOT_REACHED)
        sock = self._sock
        try:
            deadline = float(raw_deadline)
            left = _remaining(deadline)
        except (OverflowError, TypeError, ValueError):
            raise NotSent(NOT_REACHED) from None
        if not (
            type(left) in (int, float)
            and math.isfinite(left)
            and 0 < left <= _MAX_TIMEOUT_SECONDS
        ):
            raise NotSent(NOT_REACHED)  # no time left or unbounded deadline: still nothing written
        try:
            # Since Python 3.5 a socket timeout bounds the WHOLE `sendall`, not each piece of it.
            # Set the timeout strictly BEFORE `sendall`: any failure here occurs with zero bytes written.
            sock.settimeout(float(left))
        except (OSError, OverflowError, ValueError):
            raise NotSent(NOT_REACHED) from None
        self._used = True
        try:
            sock.sendall(request)
        except TimeoutError:
            raise Unknown(DEADLINE) from None
        except OSError:
            raise Unknown(WRITE_FAILED) from None
        return _reply(_Reader(sock, deadline))

    def close(self) -> None:
        self._sock.close()


def connect(port: int, *, connect_seconds: float, total_seconds: float) -> Connection:
    """Connect to `LOOPBACK:port`, writing nothing, or raise `NotSent`. The whole call's deadline starts here."""
    if type(port) is not int or not (1 <= port <= 65535):
        raise NotSent(NOT_REACHED)
    if not (_valid_timeout(connect_seconds) and _valid_timeout(total_seconds)):
        raise NotSent(NOT_REACHED)
    try:
        now = time.monotonic()
        if type(now) not in (int, float) or not math.isfinite(now):
            raise NotSent(NOT_REACHED)
        deadline = float(now) + float(total_seconds)
    except (OverflowError, TypeError, ValueError):
        raise NotSent(NOT_REACHED) from None
    if not math.isfinite(deadline):
        raise NotSent(NOT_REACHED)
    connect_limit = float(connect_seconds)
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    except OSError:
        raise NotSent(NOT_REACHED) from None
    try:
        rem = _remaining_checked(deadline)
        timeout = min(connect_limit, rem)
        try:
            sock.settimeout(timeout)
            sock.connect((LOOPBACK, port))
        except (OSError, OverflowError, ValueError):
            raise NotSent(NOT_REACHED) from None
        _remaining_checked(deadline)  # connected too late to write: still nothing written
        return Connection(sock, deadline)
    except BaseException:
        sock.close()
        raise


def exchange(port: int, request: bytes, *, connect_seconds: float, total_seconds: float) -> Reply:
    """Send `request` (complete bytes) to `LOOPBACK:port` and return the one final answer, or raise `NotSent`
    (nothing written) or `Unknown` (bytes may have left; no complete answer). `connect`, then `exchange`, in one."""
    if type(request) is not bytes or not request:
        raise NotSent(NOT_BUILT)
    connection = connect(port, connect_seconds=connect_seconds, total_seconds=total_seconds)
    try:
        return connection.exchange(request)
    finally:
        connection.close()
