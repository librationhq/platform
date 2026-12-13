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
#: **THE PER-FRAME CAP WAS 65536, AND IT KILLED A DOCUMENTED STREAM.**
#: The vendor documents NO maximum event size, and its own example
#: delivers an entire `web_search_tool_result` — every result with its
#: `encrypted_content` blob — inside ONE `content_block_start`. This
#: repo already fixtures that stream as proof the progress allowlist was
#: too narrow; one commit later the bound killed the same stream as a
#: protocol violation. The allowlist P0, inverted, inside its own cure.
#:
#: So the frame cap is generous — it exists only to stop a single
#: unterminated line — and the REAL protection is the total, because
#: `MAX_FRAME_BYTES` never bounded accumulation at all: a provider
#: sending only LEGAL 65 088-byte frames reached +417.9 MB in 2.01s,
#: about 6.2 GB at the 30s backstop, per concurrent call. That is the
#: harm the previous commit said it had cured, at larger magnitude,
#: through frames that never trip the per-frame check.
MAX_FRAME_BYTES = 4 * 1024 * 1024
#: What one call may accumulate across ALL frames.
MAX_STREAM_BYTES = 8 * 1024 * 1024
_UTF8_BOM = b"\xef\xbb\xbf"
_READ_CHUNK_BYTES = 65536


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


class ProviderStreamError(RuntimeError):
    """The provider reported a failure IN BAND and kept the socket warm.

    A documented mid-stream `error` frame — a 529 `overloaded_error`, an
    `api_error` — is the provider saying "this answer is not coming".
    Before this it was neither terminal nor progress, so a provider that
    did not hang up afterwards rode the full 30s cap and the row said
    `hard_timeout` with the payload nowhere: the wrong cause AND the
    lost reason, on the one class of failure a retry policy would most
    want to read. `kind` carries the vendor's own error type.
    """

    def __init__(self, kind: str, message: str):
        super().__init__(f"{kind}: {message}")
        self.kind = kind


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
        self._last_progress = self._started
        self._lock = threading.Lock()
        self.cause: str | None = None
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._watch, daemon=True,
                                        name="u-client-watchdog")

    def start(self) -> None:
        self._thread.start()

    def progressed(self) -> None:
        """Reset the liveness window. NOT a one-shot flag.

        A door named the real defect: the budget was doing two jobs. As
        a one-shot, the first frame bought the whole hard timeout — so a
        provider that said `message_start` and then pinged forever rode
        30s. As a RESETTING window it does the job §5.1 actually
        describes: the provider must keep streaming something real, and
        the hard timeout remains the total cap. Silent or ping-only
        still dies at the budget; a legitimately slow answer that keeps
        emitting documented frames does not.
        """
        with self._lock:
            self._progressed = True
            self._last_progress = self._clock()

    def _deadline(self) -> tuple[float, str]:
        with self._lock:
            hard = self._started + self._hard_timeout
            live = self._last_progress + self._first_progress
            # The TOTAL cap always wins; within it, the provider must
            # keep proving it is alive.
            if live < hard:
                return live, "first_progress"
            return hard, "hard_timeout"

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

    **LIVENESS: A DOCUMENTED FRAME THAT IS NOT A KEEP-ALIVE.** Both of
    my earlier answers were wrong in opposite directions, and the law's
    own words settle it — §5.1 says "no first token **/ streaming
    progress** within it", so any real frame IS the progress it means.

    The denylist (`!= "ping"`) was too wide: unparseable garbage counted,
    including `[DONE]`. The allowlist (`content_block_delta` only) was
    too NARROW, and a door measured four legitimate documented streams
    dying at 4.00s against a provider that was answering perfectly:

      · `display:"omitted"` thinking — **the default on Opus 5, where
        thinking is also on by default** — sends NO `thinking_delta`;
        the first delta is a `signature_delta` after thinking completes,
        and the vendor's own migration guide calls the user-visible
        effect "a long pause before output begins";
      · a `web_search_tool_result` block: `content_block_start` →
        `content_block_stop` with no delta between;
      · **a pre-output REFUSAL: HTTP 200, `stop_reason: "refusal"`, an
        EMPTY content array — zero deltas, ever.** That is the one case
        §5.1a(iii) floors deliberately, and it was being sealed as OUR
        timeout;
      · a server-side `fallback` block at a model boundary: start/stop,
        no deltas.

    So: a parseable frame carrying a string `type` other than `ping`.
    Unknown future types count — the vendor says "new event types may be
    added, handle them gracefully", and treating an unrecognised frame
    as silence is what kills a healthy answer. Garbage still does not
    count, because it has no `type` at all.

    **THE NUMBER IS NOW A SEPARATE QUESTION AND IT IS THE FOUNDER'S.**
    With adaptive thinking on by default, "first TOKEN within 4.0s" is
    no longer something §5.1 can mean literally; this budget is a
    liveness clock, and whether a second first-token clock should exist
    rides Q-11. The first version filtered `ping` alone — but the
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
        kind = json.loads(data).get("type")
    except (ValueError, AttributeError):
        return False
    return isinstance(kind, str) and kind != "ping"


def anthropic_is_terminal(data: str) -> bool:
    """The Anthropic Messages API's own terminal frame.

    `message_stop` — not `[DONE]`, which belongs to a different vendor's
    protocol and was in this file until a door caught it.
    """
    try:
        return json.loads(data).get("type") == "message_stop"
    except (ValueError, AttributeError):
        return False


def anthropic_error_of(data: str):
    """`(kind, message)` if this frame IS the provider reporting failure.

    Third question the provider alone can answer, beside "are you
    finished" and "are you working" — and leaving it out is what let a
    529 that kept the socket open ride the whole 30s cap.
    """
    try:
        frame = json.loads(data)
        if frame.get("type") != "error":
            return None
        # NOT `or {}`: a non-dict truthy `error` (a bare string, a
        # list, a number) raised inside the try and was swallowed by the
        # same `except` that handles unparseable JSON — so a REAL error
        # frame degraded silently to "an ordinary frame", reset liveness
        # and rode the full cap.
        err = frame.get("error")
        err = err if isinstance(err, dict) else {}
        return (str(err.get("type", "error")), str(err.get("message", "")))
    except (ValueError, AttributeError):
        return None


#: ONE adapter, because callables handed over separately can disagree
#: — and the shipped pair ALREADY disagreed, giving opposite answers on
#: all 17 adversarial inputs with nothing comparing them. Not the
#: sentinel bug again (transport no longer asserts protocol) but its
#: successor in the same class: one provider's protocol answered in two
#: places.
def openai_is_progress(data: str) -> bool:
    """OpenAI-compatible progress — R3's spec with two recorded
    deviations (the handshake buys no reset here — one predicate drives
    both clocks; and the usage frame counts, correctly beyond the list).
    NOTE THE TWO DOCTRINES: the Anthropic adapter counts any documented
    non-ping frame (its wire has typed frames; keep-alives are
    distinguishable) — this wire has no frame type, so the-model-
    answering is the only honest discriminator. Q-11 still holds the
    first-token-clock question for both.

    Progress is THE MODEL ANSWERING: a non-empty `content` or
    `reasoning_content` delta (K3's thinking phase is progress — never
    silence), a `tool_calls` fragment, or the usage frame (a real,
    documented, terminal-adjacent frame). NOT progress: `[DONE]`,
    garbage, `{}`-shaped keep-alives, empty deltas, and the bare role
    handshake — a door on THIS build measured the wider any-parseable-
    dict reading burning the full 30s cap against a provider sending
    zero output and sealing `hard_timeout` when the truth was the first
    token never arrived: the same 7.5x multiple, and the same mislabel,
    the Anthropic-side door cured. The wider reading is retired; this
    predicate is the ruled spec.
    """
    try:
        frame = json.loads(data)
    except ValueError:
        return False
    if not isinstance(frame, dict):
        return False
    if isinstance(frame.get("usage"), dict):
        return True
    choices = frame.get("choices")
    if isinstance(choices, list):
        for choice in choices:
            if not isinstance(choice, dict):
                continue
            if isinstance(choice.get("usage"), dict):
                return True
            delta = choice.get("delta")
            if not isinstance(delta, dict):
                continue
            if isinstance(delta.get("content"), str) and delta["content"]:
                return True
            if isinstance(delta.get("reasoning_content"), str) \
                    and delta["reasoning_content"]:
                return True
            if delta.get("tool_calls"):
                return True
    return False


def openai_is_terminal(data: str) -> bool:
    """The OpenAI-compatible terminal is the literal `[DONE]` — and ONLY
    it. `finish_reason` is NOT terminal: Moonshot attaches usage to the
    finish_reason chunk and its own docs say "always use `data: [DONE]`";
    OpenAI sends usage in a SEPARATE chunk after finish_reason. Tearing
    down on finish_reason drops the usage frame — the spend breaker's
    only real input — silently, on the happy path (R2's finding (a);
    the mirror of the `[DONE]`-in-the-Anthropic-transport door above).
    """
    return data.strip() == "[DONE]"


def openai_error_of(data: str):
    """`(kind, message)` when the frame IS the provider reporting failure.

    Two shapes: a top-level `error` object (the HTTP-error envelope some
    OpenAI-compatible hosts also emit mid-stream — under-documented, so
    checked on every frame; the cost is one key lookup, the cost of not
    checking is a silent truncation), and `finish_reason ==
    "content_filter"` — an in-band policy refusal that must never read
    as a completion. `finish_reason == "length"` is NOT an error here:
    the stream still ends with `[DONE]` and the truncation is the
    FACTORY's concern (broken JSON must fail validation there), not the
    transport's.
    """
    try:
        frame = json.loads(data)
        if not isinstance(frame, dict):
            return None
        err = frame.get("error")
        if err:
            # TRUTHY, not key-presence: `"error": null` on a healthy
            # chunk must not fabricate a failure, and a REAL error must
            # be caught whatever `object` the frame carries — both
            # directions door-measured on this build.
            err = err if isinstance(err, dict) else {}
            return (str(err.get("type", "error")), str(err.get("message", "")))
        choices = frame.get("choices")
        if isinstance(choices, list):
            for choice in choices:
                if isinstance(choice, dict) and \
                        choice.get("finish_reason") == "content_filter":
                    return ("content_filter",
                            "the provider filtered the completion")
        return None
    except (ValueError, AttributeError):
        return None


Adapter = namedtuple("Adapter", "is_terminal is_progress error_of")
ANTHROPIC = Adapter(anthropic_is_terminal, anthropic_is_progress,
                    anthropic_error_of)
#: The locked router architecture's second protocol (card 6): one adapter
#: covers Moonshot/Kimi, Fireworks, OpenAI, Google-compat, Groq, Together.
OPENAI_COMPAT = Adapter(openai_is_terminal, openai_is_progress,
                        openai_error_of)

#: What a REAL provider `call` returns: the model's `output` (the object
#: `parse_response` validates) PLUS the token usage the provider reported.
#: The pipeline's `call` seam accepts either this or a bare `output` — a
#: fake that has no usage returns the bare dict and its tokens seal as
#: NULL, exactly as before. The usage is not decoration: it is the ONLY
#: real input to the spend breaker (D5 piece 1), which sums `ai_runs`'
#: `tokens_in`/`tokens_out` — left unthreaded, that breaker sums zeros
#: forever and a real month never trips it.
CallResult = namedtuple("CallResult",
                        "output tokens_in tokens_out model_served",
                        defaults=(None,))
#: `model_served` is Q-40's enforcement input (card-6 ruling: a router
#: acceptance criterion): the model the PROVIDER says served the call —
#: message_start's echo on Anthropic, the per-chunk `model` field on
#: OpenAI-compatible wires. Default None so every bare fake and every
#: pre-router construction stays valid; the seal treats None as
#: "provider did not say", never as agreement.


class _SSEParser:
    """Bounded WHATWG SSE (§9.2.5–§9.2.6) incremental framing parser.

    Strips at most one leading UTF-8 BOM at the start of the stream, splits
    lines on CRLF, LF, or bare CR (including CRLF split across chunks),
    ignores comments and non-`data` fields, strips at most one leading ASCII
    space after `data:`, buffers consecutive `data:` lines joined with `\\n`
    while enforcing `max_frame_bytes` on both single lines and the assembled
    event payload, enforces `max_stream_bytes` across all wire bytes, and
    dispatches completed events on each blank line (discarding any trailing
    unterminated event at EOF per §9.2.6).
    """

    def __init__(self, max_frame_bytes: int, max_stream_bytes: int):
        self._max_frame_bytes = max_frame_bytes
        self._max_stream_bytes = max_stream_bytes
        self._bom_pending = True
        self._bom_buf = bytearray()
        self._line_buf = bytearray()
        self._pending_cr = False
        self._data_lines: list[str] = []
        self._event_bytes = 0
        self._total_bytes = 0

    def _add_total(self, n: int) -> None:
        self._total_bytes += n
        if self._total_bytes > self._max_stream_bytes:
            raise ProviderStreamError(
                "oversized_stream",
                f"{self._total_bytes} bytes accumulated, cap "
                f"{self._max_stream_bytes}")

    def _process_line(self, raw_line: bytes) -> str | None:
        if not raw_line:
            if not self._data_lines:
                return None
            payload = "\n".join(self._data_lines)
            self._data_lines.clear()
            self._event_bytes = 0
            return payload
        if raw_line.startswith(b":"):
            return None
        if b":" in raw_line:
            field, _, value = raw_line.partition(b":")
            if value.startswith(b" "):
                value = value[1:]
        else:
            field, value = raw_line, b""
        if field == b"data":
            added = len(value) + (1 if self._data_lines else 0)
            self._event_bytes += added
            if self._event_bytes > self._max_frame_bytes:
                raise ProviderStreamError(
                    "oversized_frame",
                    f"frame exceeds the {self._max_frame_bytes}-byte limit")
            self._data_lines.append(value.decode("utf-8", "replace"))
        return None

    def feed(self, chunk: bytes):
        if not chunk:
            return
        if self._bom_pending:
            need = len(_UTF8_BOM) - len(self._bom_buf)
            take = chunk[:need]
            self._bom_buf.extend(take)
            chunk = chunk[len(take):]
            if (len(self._bom_buf) < len(_UTF8_BOM)
                    and _UTF8_BOM.startswith(self._bom_buf)):
                return
            self._bom_pending = False
            if self._bom_buf == _UTF8_BOM:
                self._bom_buf.clear()
                self._add_total(len(_UTF8_BOM))
            else:
                chunk = bytes(self._bom_buf) + chunk
                self._bom_buf.clear()

        pos = 0
        n = len(chunk)
        while pos < n:
            if self._pending_cr:
                self._pending_cr = False
                if chunk[pos] == 0x0A:      # LF completing a CRLF pair
                    self._add_total(1)
                    pos += 1
                    continue
            nl = chunk.find(b"\n", pos)
            cr = chunk.find(b"\r", pos)
            if nl == -1 and cr == -1:
                seg_len = n - pos
                if len(self._line_buf) + seg_len > self._max_frame_bytes:
                    raise ProviderStreamError(
                        "oversized_frame",
                        f"frame exceeds the {self._max_frame_bytes}-byte limit")
                self._add_total(seg_len)
                self._line_buf.extend(chunk[pos:])
                break
            if nl != -1 and (cr == -1 or nl < cr):
                sep = nl
                is_cr = False
            else:
                sep = cr
                is_cr = True
            seg_len = sep - pos
            if len(self._line_buf) + seg_len > self._max_frame_bytes:
                raise ProviderStreamError(
                    "oversized_frame",
                    f"frame exceeds the {self._max_frame_bytes}-byte limit")
            self._add_total(seg_len + 1)
            if self._line_buf:
                self._line_buf.extend(chunk[pos:sep])
                raw_line = bytes(self._line_buf)
                self._line_buf.clear()
            else:
                raw_line = chunk[pos:sep]
            pos = sep + 1
            if is_cr:
                self._pending_cr = True
            event = self._process_line(raw_line)
            if event is not None:
                yield event

    def finish(self) -> None:
        if self._bom_buf:
            pending = len(self._bom_buf)
            self._bom_buf.clear()
            self._add_total(pending)


def stream_call(*, host: str, port: int, path: str, headers: dict,
                body: dict, on_progress, first_progress_seconds: float,
                hard_timeout_seconds: float, adapter: Adapter,
                tls: bool = False) -> dict:
    """POST a streaming request; return the assembled JSON payload.

    `on_progress` is called on EVERY progress-classified event (per-frame
    since 2026-08-20 — the first live wire proved the runner's window
    re-arms on it; it was once-only before, and the first streamed event is
    what makes §5.1's first-progress budget a statement about the
    PROVIDER rather than about total latency.
    """
    cls = http.client.HTTPSConnection if tls else http.client.HTTPConnection
    started = time.monotonic()
    conn = cls(host, port,
               timeout=_socket_timeout(first_progress_seconds,
                                       hard_timeout_seconds))
    dog = None
    chunks: list[str] = []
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
        parser = _SSEParser(MAX_FRAME_BYTES, MAX_STREAM_BYTES)
        read_chunk = getattr(resp, "read1", resp.read)
        read_size = max(1, min(_READ_CHUNK_BYTES, MAX_FRAME_BYTES + 1))
        done = False
        while not done:
            # BOUNDED. `http.client` caps HEADER lines at 65 536 and the
            # body at none: a door fed one unterminated line and measured
            # RSS go from 20.9 MB to 4063.8 MB inside a 4.2s budget. At §5.1's
            # 30s backstop that is multi-gigabyte, and an OOM takes every
            # concurrent card with it. Reading bounded chunks via `read1`
            # keeps partial-chunk progress immediate without ever blocking
            # to fill a full buffer, while `_SSEParser` enforces both
            # `MAX_FRAME_BYTES` (single line and assembled multiline `data:`)
            # and `MAX_STREAM_BYTES` across WHATWG SSE (§9.2.5–§9.2.6) lines.
            raw = read_chunk(read_size)
            if not raw:
                break
            for data in parser.feed(raw):
                chunks.append(data)
                # THE PROVIDER SAYS WHAT COUNTS AS PROGRESS, TOO. This fired
                # on the first `data:` line whatever it was — the same guess
                # the sentinel was, one field over. `is_terminal` moved to
                # the adapter in the commit that found it; `on_progress` did
                # not, and a documented keep-alive then bought a stalled
                # provider 7.5x §5.1's budget while the row named the wrong
                # one.
                failure = adapter.error_of(data)
                if failure is not None:
                    raise ProviderStreamError(*failure)
                if adapter.is_progress(data):
                    # EVERY real frame resets the liveness window — AND
                    # reports to the runner. The previous line here fired the
                    # runner's callback "only on the FIRST, which is the
                    # signal it actually wants" — a belief the FIRST LIVE
                    # WIRE falsified (2026-08-20, the golden elevator on
                    # kimi-k3-us): the runner's own liveness window
                    # (`pipeline._wait_alive`, door-driven; its once-then-dies
                    # witness's own docstring: "a cure that bounds the wait
                    # without re-arming the window walks through the upper
                    # bound alone") re-arms on this
                    # callback, so a once-only callback made every honest
                    # stream outliving first-progress+budget die as
                    # `first_progress` one layer up. Loopback fakes finish in
                    # milliseconds and could never see it. The two windows
                    # now read the SAME liveness: per documented frame, here
                    # and there.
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
        if not done:
            parser.finish()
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
    except (OSError, http.client.HTTPException) as exc:
        # The watchdog's shutdown surfaces here. Its cause is OURS and
        # must never be reported as the provider failing to answer.
        #
        # **AND `OSError` ALONE DID NOT CATCH IT.**
        # `http.client.IncompleteRead` subclasses `HTTPException`, so
        # when the shutdown lands MID-CHUNK — the normal state of a
        # continuously streaming provider — the translation never ran:
        # `transport_error` / "IncompleteRead" went into an immutable
        # row for OUR OWN deadline, floored the card into §5.1a(iv)'s
        # protected lane, and opened the breaker against a healthy
        # provider. Every abort fixture in the suite stopped at a clean
        # chunk boundary, so the one shape a real provider is usually in
        # had no witness.
        if dog is not None and dog.cause is not None:
            raise CallAborted(dog.cause) from exc
        # THE SECOND FACE OF THE SAME BUG. If the watchdog did NOT fire,
        # an incomplete chunked read means the PROVIDER hung up
        # mid-chunk — the commoner real hangup — and that is a
        # truncation, not a nameless transport error. Curing only the
        # our-abort half left this re-raising `IncompleteRead`, so the
        # row sealed the very `type(exc).__name__` the cure replaced.
        if isinstance(exc, http.client.IncompleteRead):
            raise StreamTruncated(
                f"stream ended after {len(chunks)} event(s): the provider "
                "hung up mid-frame", events=chunks) from exc
        raise
    finally:
        if dog is not None:
            dog.cancel()
        conn.close()
