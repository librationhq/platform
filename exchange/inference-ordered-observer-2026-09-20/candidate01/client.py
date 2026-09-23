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
from dataclasses import dataclass, replace
import socket
import threading
import time
from uuid import UUID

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


def _socket_timeout(first_progress: float, hard_timeout: float) -> float:
    return max(0.05, min(first_progress, hard_timeout))


#: What a client may hand back. ONE definition; `pipeline.py` imports
#: it rather than restating it.
ABORT_CAUSES = frozenset({"first_progress", "hard_timeout", "refusal"})


# These bounds protect the parser; they are not model acceptance criteria.
MAX_IDENTITY_OBSERVATIONS = 32
MAX_IDENTITY_BYTES = 256
MAX_USAGE_TOKENS = (1 << 63) - 1
CLEANUP_ERROR_CODES = frozenset({"watchdog_cleanup", "response_cleanup",
    "connection_cleanup", "multiple_cleanup_failures"})
ERROR_CODES = frozenset({
    "api_error", "authentication_error", "billing_error", "invalid_request_error",
    "not_found_error", "overloaded_error", "permission_error", "rate_limit_error",
    "request_too_large", "server_error", "other_provider_error",
    "oversized_frame", "oversized_stream", "identity_limit", "invalid_frame",
    "connect_timeout", "socket_error", "http_protocol_error", "request_encoding",
    "callback_error", "assembly_error", "unsupported_fallback",
}) | CLEANUP_ERROR_CODES

EXIT_CODES = frozenset({"complete", "http_error", "provider_error", "truncated",
    "first_progress", "hard_timeout", "transport_error", "observation_limit", "invalid_frame",
    "in_progress"})  # Private live prefix only; never a terminal/late receipt.
IDENTITY_SOURCES = frozenset({"anthropic_message_start", "anthropic_fallback_from",
    "anthropic_fallback_to", "anthropic_fallback_iteration", "openai_chunk"})
REFUSAL_SIGNALS = frozenset({"anthropic_stop_reason_refusal", "openai_content_filter",
                            "openai_delta_refusal"})


def _integer(value, field, *, maximum=MAX_USAGE_TOKENS, minimum=0):
    if type(value) is not int or not minimum <= value <= maximum:
        raise ValueError(field + ": invalid integer")


def _closed_tuple(value, field, allowed):
    if type(value) is not tuple or any(type(v) is not str or v not in allowed for v in value) or \
            tuple(sorted(set(value))) != value:
        raise ValueError(field + ": invalid tuple")


@dataclass(frozen=True, slots=True, repr=False)
class IdentityObservation:
    """EPHEMERAL wire values: bounded strings are not privacy-cleared metadata."""
    kind: str
    source: str
    value: str
    count: int
    first_frame: int
    last_frame: int

    def __post_init__(self):
        if type(self.kind) is not str or self.kind not in {"model", "system_fingerprint"}:
            raise ValueError("identity.kind: invalid code")
        if type(self.source) is not str or self.source not in IDENTITY_SOURCES:
            raise ValueError("identity.source: invalid code")
        try:
            valid = type(self.value) is str and 0 < len(self.value.encode("utf-8")) <= MAX_IDENTITY_BYTES
        except UnicodeError:
            valid = False
        if not valid:
            raise ValueError("identity.value: invalid string")
        for field in ("count", "first_frame", "last_frame"):
            _integer(getattr(self, field), "identity." + field, minimum=1)
        if self.last_frame < self.first_frame:
            raise ValueError("identity.frames: invalid order")


@dataclass(frozen=True, slots=True, repr=False)
class ObservationFacts:
    """Closed, content-free facts, not qualification or persistence authority."""
    protocol: str
    frame_count: int
    stream_bytes: int
    terminal_seen: bool
    http_status: int | None
    exit_code: str
    error_code: str | None
    identity_count: int
    empty_identity_count: int
    invalid_identity_count: int
    identity_overflow: bool
    conflicting_identity_kinds: tuple[str, ...]
    refusal_signals: tuple[str, ...]
    tokens_in: int | None
    tokens_out: int | None
    invalid_usage_fields: tuple[str, ...]
    overflow_usage_fields: tuple[str, ...]
    answer_chars: int
    cleanup_error_code: str | None = None

    def __post_init__(self):
        if type(self.protocol) is not str or self.protocol not in {"anthropic", "openai_compat", "unknown"}:
            raise ValueError("facts.protocol: invalid code")
        if type(self.exit_code) is not str or self.exit_code not in EXIT_CODES:
            raise ValueError("facts.exit_code: invalid code")
        if self.error_code is not None and (type(self.error_code) is not str or self.error_code not in ERROR_CODES):
            raise ValueError("facts.error_code: invalid code")
        if self.cleanup_error_code is not None and (type(self.cleanup_error_code) is not str or self.cleanup_error_code not in CLEANUP_ERROR_CODES):
            raise ValueError("facts.cleanup_error_code: invalid code")
        for field in ("frame_count", "stream_bytes", "empty_identity_count", "invalid_identity_count", "answer_chars"):
            _integer(getattr(self, field), "facts." + field)
        _integer(self.identity_count, "facts.identity_count", maximum=MAX_IDENTITY_OBSERVATIONS)
        for field in ("tokens_in", "tokens_out"):
            if getattr(self, field) is not None:
                _integer(getattr(self, field), "facts." + field)
        if self.http_status is not None:
            _integer(self.http_status, "facts.http_status", minimum=100, maximum=999)
        if type(self.terminal_seen) is not bool or type(self.identity_overflow) is not bool:
            raise ValueError("facts.flags: invalid boolean")
        _closed_tuple(self.conflicting_identity_kinds, "facts.conflicts", {"model", "system_fingerprint"})
        _closed_tuple(self.refusal_signals, "facts.refusals", REFUSAL_SIGNALS)
        _closed_tuple(self.invalid_usage_fields, "facts.invalid_usage", {"tokens_in", "tokens_out"})
        _closed_tuple(self.overflow_usage_fields, "facts.overflow_usage", {"tokens_in", "tokens_out"})


@dataclass(frozen=True, slots=True, repr=False)
class UsageCursor:
    """Actual local observer positions, never remote attestation or authority."""
    request_id: UUID
    frame_count: int
    tokens_in_frame: int | None
    tokens_out_frame: int | None

    def __post_init__(self):
        if type(self.request_id) is not UUID:
            raise ValueError("cursor.request_id: invalid identity")
        _integer(self.frame_count, "cursor.frame_count")
        for name in ("tokens_in_frame", "tokens_out_frame"):
            value = getattr(self, name)
            if value is not None:
                _integer(value, "cursor." + name, minimum=1, maximum=self.frame_count)

    def wire(self):
        self.__post_init__()
        return {"request_id": str(self.request_id), "frame_count": self.frame_count,
                "tokens_in_frame": self.tokens_in_frame, "tokens_out_frame": self.tokens_out_frame}


@dataclass(frozen=True, slots=True, repr=False)
class WireObservation:
    facts: ObservationFacts
    identities: tuple[IdentityObservation, ...]
    cursor: UsageCursor | None = None

    def __post_init__(self):
        if type(self.facts) is not ObservationFacts or type(self.identities) is not tuple or \
                any(type(v) is not IdentityObservation for v in self.identities):
            raise ValueError("observation: invalid nested types")
        if len(self.identities) != self.facts.identity_count or len(self.identities) > MAX_IDENTITY_OBSERVATIONS:
            raise ValueError("observation.identities: inconsistent count")
        keys = tuple((v.kind, v.source, v.value) for v in self.identities)
        if len(set(keys)) != len(keys) or any(v.last_frame > self.facts.frame_count for v in self.identities):
            raise ValueError("observation.identities: inconsistent frames")
        conflicts = tuple(kind for kind in ("model", "system_fingerprint")
                          if len({v.value for v in self.identities if v.kind == kind}) > 1)
        if conflicts != self.facts.conflicting_identity_kinds:
            raise ValueError("observation.identities: inconsistent conflicts")
        if self.cursor is not None:
            if type(self.cursor) is not UsageCursor:
                raise ValueError("observation.cursor: invalid type")
            self.cursor.__post_init__()
            if self.cursor.frame_count != self.facts.frame_count or any(
                    (getattr(self.facts, name) is None) != (getattr(self.cursor, name + "_frame") is None)
                    for name in ("tokens_in", "tokens_out")):
                raise ValueError("observation.cursor: inconsistent positions")


def observed_model(observation: WireObservation) -> str | None:
    """Legacy echo only, never proof of identity, currentness or qualification."""
    facts = observation.facts
    if facts.invalid_identity_count or facts.identity_overflow or \
            "model" in facts.conflicting_identity_kinds:
        return None
    values = {item.value for item in observation.identities if item.kind == "model"}
    return next(iter(values)) if len(values) == 1 else None


class CallAborted(Exception):
    def __init__(self, cause: str, *, observation: WireObservation | None = None):
        if cause not in ABORT_CAUSES:
            raise ValueError("unmodelled abort cause")
        super().__init__(cause)
        self.cause = cause
        self.observation = observation


class ProviderHTTPError(RuntimeError):
    """HTTP failure is distinct from a documented safety refusal."""
    def __init__(self, status: int, *, observation: WireObservation | None = None):
        super().__init__("provider_http_error")
        self.status = status
        self.observation = observation


class ProviderStreamError(RuntimeError):
    """Fixed code plus frozen facts; no provider prose or raw event payload."""
    def __init__(self, kind: str, message: str = "", *,
                 observation: WireObservation | None = None):
        self.kind = kind if isinstance(kind, str) and kind in ERROR_CODES else "other_provider_error"
        self.observation = observation
        super().__init__(self.kind)


class StreamTruncated(RuntimeError):
    def __init__(self, message: str = "", *,
                 observation: WireObservation | None = None):
        super().__init__("stream_truncated")
        self.observation = observation


class _WireObject(dict):
    """Ephemeral parser node retaining duplicate pairs only for safety markers."""
    def __init__(self, pairs):
        super().__init__(pairs)
        self.pairs = tuple(pairs)


def _wire_values(obj, key):
    if isinstance(obj, _WireObject):
        return tuple(value for name, value in obj.pairs if name == key)
    return ()


def _ambiguous_refusals(obj, protocol):
    """Presence of a documented marker survives rejection of ambiguous JSON.

    No ambiguous identity, usage or output becomes accepted data. Paths stay
    protocol-specific; an arbitrary occurrence of a word is never a refusal.
    """
    markers = set()
    if protocol == "anthropic":
        for kind in _wire_values(obj, "type"):
            if kind == "message_delta":
                for delta in _wire_values(obj, "delta"):
                    if any(v == "refusal" for v in _wire_values(delta, "stop_reason")):
                        markers.add("anthropic_stop_reason_refusal")
            if kind == "message_start":
                for message in _wire_values(obj, "message"):
                    if any(v == "refusal" for v in _wire_values(message, "stop_reason")):
                        markers.add("anthropic_stop_reason_refusal")
    elif protocol == "openai_compat":
        for choices in _wire_values(obj, "choices"):
            if not isinstance(choices, list):
                continue
            for choice in choices:
                if any(v == "content_filter" for v in _wire_values(choice, "finish_reason")):
                    markers.add("openai_content_filter")
                for delta in _wire_values(choice, "delta"):
                    if any(isinstance(v, str) and v for v in _wire_values(delta, "refusal")):
                        markers.add("openai_delta_refusal")
    return markers


class _Observer:
    """One call-owned accumulator, frozen once for each actual exit.

    Only protocol-defined locations are read. No answer/refusal/error prose,
    request IDs or arbitrary vendor type strings enter the facts projection.
    Usage is cumulative: keep each last valid field independently; malformed
    later values remain explicit and cannot erase a measured count.
    """
    def __init__(self, protocol: str, request_id: UUID | None = None):
        self.protocol = protocol
        self.request_id = request_id
        self.frame_count = self.stream_bytes = self.answer_chars = 0
        self.http_status = None
        self.terminal_seen = False
        self.empty = self.invalid = 0
        self.overflow = False
        self.identities = {}
        self.refusals = set()
        self.tokens_in = self.tokens_out = None
        self.tokens_in_frame = self.tokens_out_frame = None
        self.invalid_usage = set()
        self.overflow_usage = set()
        self.unsupported_fallback = False

    def _identity(self, obj, key, kind, source):
        if key not in obj:
            return
        value = obj[key]
        if value is None or value == "":
            self.empty += 1
            return
        if not isinstance(value, str):
            self.invalid += 1
            return
        try:
            length = len(value.encode("utf-8"))
        except UnicodeError:
            self.invalid += 1
            return
        if length > MAX_IDENTITY_BYTES:
            self.invalid += 1
            self.overflow = True
            return
        key = kind, source, value
        previous = self.identities.get(key)
        if previous is not None:
            count, first, _ = previous
            self.identities[key] = count + 1, first, self.frame_count
        elif len(self.identities) < MAX_IDENTITY_OBSERVATIONS:
            self.identities[key] = 1, self.frame_count, self.frame_count
        else:
            self.overflow = True

    def _usage(self, usage, in_key, out_key):
        if usage is None:
            return
        if not isinstance(usage, dict):
            self.invalid_usage.update(("tokens_in", "tokens_out"))
            return
        for key, field in ((in_key, "tokens_in"), (out_key, "tokens_out")):
            if key not in usage:
                continue
            value = usage[key]
            if type(value) is not int or value < 0:
                self.invalid_usage.add(field)
            elif value > MAX_USAGE_TOKENS:
                self.overflow_usage.add(field)
            else:
                setattr(self, field, value)
                setattr(self, field + "_frame", self.frame_count)

    def observe(self, raw: str):
        self.frame_count += 1
        if self.protocol == "openai_compat" and raw.strip() == "[DONE]":
            self.terminal_seen = True
            return
        duplicate = False
        def object_pairs(pairs):
            nonlocal duplicate
            value = _WireObject(pairs)
            duplicate |= len(value) != len(pairs)
            return value
        try:
            obj = json.loads(raw, object_pairs_hook=object_pairs)
        except (ValueError, RecursionError):
            if self.protocol in {"anthropic", "openai_compat"}:
                raise ProviderStreamError("invalid_frame", observation=
                    self.freeze("invalid_frame", "invalid_frame")) from None
            return
        if not isinstance(obj, dict):
            if self.protocol in {"anthropic", "openai_compat"}:
                raise ProviderStreamError("invalid_frame", observation=
                    self.freeze("invalid_frame", "invalid_frame"))
            return
        if duplicate and self.protocol in {"anthropic", "openai_compat"}:
            self.refusals.update(_ambiguous_refusals(obj, self.protocol))
            raise ProviderStreamError("invalid_frame", observation=
                self.freeze("invalid_frame", "invalid_frame"))
        if self.protocol == "anthropic":
            kind = obj.get("type")
            message = obj.get("message")
            if kind == "message_start" and isinstance(message, dict):
                self._identity(message, "model", "model", "anthropic_message_start")
                self._usage(message.get("usage"), "input_tokens", "output_tokens")
                if message.get("stop_reason") == "refusal":
                    self.refusals.add("anthropic_stop_reason_refusal")
            delta = obj.get("delta")
            if kind == "message_delta":
                if isinstance(delta, dict) and delta.get("stop_reason") == "refusal":
                    self.refusals.add("anthropic_stop_reason_refusal")
                usage = obj.get("usage")
                self._usage(usage, "input_tokens", "output_tokens")
                iterations = usage.get("iterations") if isinstance(usage, dict) else None
                if isinstance(iterations, list):
                    for iteration in iterations:
                        if isinstance(iteration, dict) and iteration.get("type") == "fallback_message":
                            self.unsupported_fallback = True
                            self._identity(iteration, "model", "model", "anthropic_fallback_iteration")
            block = obj.get("content_block")
            if kind == "content_block_start" and isinstance(block, dict) and block.get("type") == "fallback":
                self.unsupported_fallback = True
                for side in ("from", "to"):
                    part = block.get(side)
                    if isinstance(part, dict):
                        self._identity(part, "model", "model", "anthropic_fallback_" + side)
            if kind == "content_block_delta" and isinstance(delta, dict) and delta.get("type") == "text_delta":
                piece = delta.get("text")
                if isinstance(piece, str):
                    self.answer_chars += len(piece)
            self.terminal_seen |= kind == "message_stop"
        elif self.protocol == "openai_compat":
            self._identity(obj, "model", "model", "openai_chunk")
            self._identity(obj, "system_fingerprint", "system_fingerprint", "openai_chunk")
            choices = obj.get("choices")
            choices = choices if isinstance(choices, list) else []
            for i, choice in enumerate(choices):
                if not isinstance(choice, dict):
                    continue
                if choice.get("finish_reason") == "content_filter":
                    self.refusals.add("openai_content_filter")
                delta = choice.get("delta")
                if isinstance(delta, dict):
                    refusal = delta.get("refusal")
                    if isinstance(refusal, str) and refusal:
                        self.refusals.add("openai_delta_refusal")
                    piece = delta.get("content")
                    if i == 0 and isinstance(piece, str):
                        self.answer_chars += len(piece)
                if i == 0:
                    self._usage(choice.get("usage"), "prompt_tokens", "completion_tokens")
            self._usage(obj.get("usage"), "prompt_tokens", "completion_tokens")

    def freeze(self, exit_code: str, error_code: str | None = None) -> WireObservation:
        identities = tuple(IdentityObservation(*key, *counts)
                           for key, counts in self.identities.items())
        conflicts = tuple(kind for kind in ("model", "system_fingerprint")
                          if len({i.value for i in identities if i.kind == kind}) > 1)
        return WireObservation(ObservationFacts(
            self.protocol, self.frame_count, self.stream_bytes, self.terminal_seen,
            self.http_status, exit_code, error_code, len(identities), self.empty,
            self.invalid, self.overflow, conflicts, tuple(sorted(self.refusals)),
            self.tokens_in, self.tokens_out, tuple(sorted(self.invalid_usage)),
            tuple(sorted(self.overflow_usage)), self.answer_chars), identities,
            None if self.request_id is None else UsageCursor(self.request_id, self.frame_count,
                self.tokens_in_frame, self.tokens_out_frame))


def observe_events(events, *, protocol: str) -> WireObservation:
    """Private-assembler compatibility projection using the same observer.

    This has no request or transport identity and grants no authority. Actual
    calls use the live transport's frozen observation, not this reconstruction.
    """
    observer = _Observer(protocol)
    for event in events:
        observer.observe(event)
        if observer.overflow:
            break
    return observer.freeze("complete")


class _Watchdog:
    """Deadline, progress and terminal ordering share one synchronization lock.

    A late progress frame cannot renew an elapsed window. A terminal selection
    stops the watchdog before its caller publishes success; the thread is joined
    with a bounded wait. This orders local observations, not remote execution.
    """
    def __init__(self, sock, first_progress: float, hard_timeout: float,
                 clock=time.monotonic, started: float | None = None, flight=None):
        if flight is not None:
            from inference_dispatch_composition import _Flight
            if type(flight) is not _Flight:
                raise ValueError("watchdog.flight: invalid owner")
        self._flight = flight
        self._sock = sock
        self._clock = clock
        self._started = clock() if started is None else started
        self._first_progress = first_progress
        self._hard_timeout = hard_timeout
        self._last_progress = self._started
        self._lock = threading.Lock()
        self.cause: str | None = None
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._watch, daemon=True,
                                        name="u-client-watchdog")
        self._thread_started = False

    def start(self) -> None:
        self._thread.start()
        self._thread_started = True

    def _deadline_locked(self):
        hard = self._started + self._hard_timeout
        live = self._last_progress + self._first_progress
        return (live, "first_progress") if live < hard else (hard, "hard_timeout")

    def _expire_locked(self, now):
        deadline, cause = self._deadline_locked()
        if not self._stop.is_set() and now >= deadline:
            self.cause = cause
            self._stop.set()
            if self._flight is not None:
                # The existing clock selects once before shutdown. This is an
                # in-memory concrete owner operation, never a DB callback.
                try:
                    self._flight.observed_deadline(cause)
                finally:
                    self._shutdown()
        return deadline

    def _shutdown(self):
        try:
            self._sock.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass

    def check(self):
        with self._lock:
            self._expire_locked(self._clock())
            cause = self.cause
        if cause is not None:
            self._shutdown()
        return cause

    def progressed(self):
        with self._lock:
            now = self._clock()
            self._expire_locked(now)
            if not self._stop.is_set():
                self._last_progress = now
            cause = self.cause
        if cause is not None:
            self._shutdown()
        return cause

    def complete(self):
        with self._lock:
            self._expire_locked(self._clock())
            self._stop.set()
            cause = self.cause
        if cause is not None:
            self._shutdown()
        self._thread.join(timeout=0.25)
        return cause, not self._thread.is_alive()

    def _watch(self):
        while True:
            with self._lock:
                now = self._clock()
                deadline = self._expire_locked(now)
                stopped = self._stop.is_set()
                cause = self.cause
                remaining = deadline - now
            if cause is not None:
                self._shutdown()
            if stopped:
                return
            self._stop.wait(min(max(remaining, 0), 0.05))

    def cancel(self) -> bool:
        with self._lock:
            self._stop.set()
        if self._thread_started:
            self._thread.join(timeout=0.25)
            return not self._thread.is_alive()
        return True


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
        kind = err.get("type")
        return (kind if isinstance(kind, str) and kind in ERROR_CODES
                else "other_provider_error", "")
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
    for choice in choices if isinstance(choices, list) else []:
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
        if isinstance(delta.get("refusal"), str) and delta["refusal"]:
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
    """A genuine error envelope; safety signals are observed separately."""
    try:
        frame = json.loads(data)
        if not isinstance(frame, dict):
            return None
        err = frame.get("error")
        if err:
            err = err if isinstance(err, dict) else {}
            kind = err.get("type")
            return (kind if isinstance(kind, str) and kind in ERROR_CODES
                    else "other_provider_error", "")
        return None
    except (ValueError, RecursionError):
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
                        "output tokens_in tokens_out model_served observation",
                        defaults=(None, None))
#: `model_served` is Q-40's enforcement input (card-6 ruling: a router
#: acceptance criterion): the model the PROVIDER says served the call —
#: message_start's echo on Anthropic, the per-chunk `model` field on
#: OpenAI-compatible wires. Default None so every bare fake and every
#: pre-router construction stays valid; the seal treats None as
#: "provider did not say", never as agreement.


class DispatchStopped(RuntimeError):
    """Fixed local admission failure, never an inferred provider refusal."""
    def __init__(self, reason, *, observation=None):
        if reason not in {"current_binding", "source_unavailable", "protection_unknown",
                "capture_mismatch", "dependency_unavailable", "already_claimed",
                "database_deadline", "database_uncertain", "request_mismatch",
                "breaker_open", "production_unavailable"}:
            raise ValueError("Unknown dispatch stop code.")
        self.reason = reason
        self.observation = observation
        super().__init__("Composed dispatch stopped: " + reason)


def stream_call(*, host: str, port: int, path: str, headers: dict,
                body: dict, on_progress, first_progress_seconds: float,
                hard_timeout_seconds: float, adapter: Adapter,
                tls: bool = False, dispatch_flight=None, prepared_request=None) -> dict:
    """One POST, no implicit reconnect; retain facts on every call exit.

    Successful raw events are ephemeral assembly input. Exceptions carry only
    frozen observations (wire identities remain ephemeral untrusted values).
    Refusal markers do not stop final usage from arriving before the terminal.
    """
    if dispatch_flight is not None:
        # Concrete connected owner only. It has no user-supplied allow callback.
        from inference_dispatch_composition import _Flight
        if type(dispatch_flight) is not _Flight:
            raise DispatchStopped("request_mismatch")
        dispatch_flight.match_request(prepared_request, host, port, path, headers,
                                      body, first_progress_seconds, hard_timeout_seconds, adapter, tls)
    elif prepared_request is not None:
        raise DispatchStopped("request_mismatch")
    protocol = ("anthropic" if adapter is ANTHROPIC else
                "openai_compat" if adapter is OPENAI_COMPAT else "unknown")
    observer = _Observer(protocol, None if dispatch_flight is None else prepared_request.request_id)
    if dispatch_flight is not None:
        dispatch_flight.observe_prefix(observer.freeze("in_progress"))
    conn = dog = resp = None
    chunks: list[str] = []
    error_code = "request_encoding"
    terminal_error = final_observation = None
    control_unwind = False
    started = time.monotonic() if dispatch_flight is None else dispatch_flight.started
    try:
        # Capture caller-owned mutable request values before connect/any I/O.
        request_bytes = (json.dumps(body).encode("utf-8") if dispatch_flight is None
                         else prepared_request.body)
        request_headers = {**headers, "accept": "text/event-stream"}
        if dispatch_flight is not None:
            dispatch_flight.before_connect(prepared_request)
        cls = http.client.HTTPSConnection if tls else http.client.HTTPConnection
        deadline = started + min(first_progress_seconds, hard_timeout_seconds)
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            cause = "first_progress" if first_progress_seconds < hard_timeout_seconds else "hard_timeout"
            raise CallAborted(cause, observation=observer.freeze(cause))
        conn = cls(host, port, timeout=min(remaining, _socket_timeout(
            first_progress_seconds, hard_timeout_seconds)))
        error_code = "socket_error"
        if dispatch_flight is not None:
            dispatch_flight.transport_entry()
        conn.connect()
        conn.auto_open = 0  # http.client.send refuses a second implicit connect
        conn.sock.settimeout(max(0.05, hard_timeout_seconds) + 5.0)
        dog = _Watchdog(conn.sock, first_progress_seconds,
                        hard_timeout_seconds, started=started, flight=dispatch_flight)
        dog.start()
        cause = dog.check()
        if cause is not None:
            raise CallAborted(cause, observation=observer.freeze(cause))
        if dispatch_flight is not None:
            dispatch_flight.before_request(prepared_request)
            cause = dog.check()
            if cause is not None:
                raise CallAborted(cause, observation=observer.freeze(cause))
            dispatch_flight.request_entry()
        conn.request("POST", path, body=request_bytes, headers=request_headers)
        resp = conn.getresponse()
        observer.http_status = resp.status
        if dispatch_flight is not None:
            dispatch_flight.observe_prefix(observer.freeze("in_progress"))
        if resp.status >= 400:
            raise ProviderHTTPError(resp.status,
                observation=observer.freeze("http_error"))
        done = False
        while True:
            line = resp.readline(MAX_FRAME_BYTES)
            if not line:
                break
            observer.stream_bytes += len(line)
            if len(line) > MAX_FRAME_BYTES or (len(line) == MAX_FRAME_BYTES and not line.endswith(b"\n")):
                raise ProviderStreamError("oversized_frame", observation=
                    observer.freeze("observation_limit", "oversized_frame"))
            if observer.stream_bytes > MAX_STREAM_BYTES:
                raise ProviderStreamError("oversized_stream", observation=
                    observer.freeze("observation_limit", "oversized_stream"))
            line = line.strip()
            if not line.startswith(b"data:"):
                continue
            try:
                data = line[5:].strip().decode("utf-8")
            except UnicodeError:
                raise ProviderStreamError("invalid_frame", observation=
                    observer.freeze("invalid_frame", "invalid_frame")) from None
            try:
                observer.observe(data)  # BEFORE errors/limits/terminal branching
            finally:
                # The entire frame, including bounded malformed/refusal facts,
                # is published together. No half-frame usage cursor escapes.
                if dispatch_flight is not None:
                    dispatch_flight.observe_prefix(observer.freeze("in_progress"))
            failed = adapter.error_of(data)
            if failed is not None:
                kind = failed[0] if failed[0] in ERROR_CODES else "other_provider_error"
                raise ProviderStreamError(kind, observation=
                    observer.freeze("provider_error", kind))
            if observer.overflow:
                raise ProviderStreamError("identity_limit", observation=
                    observer.freeze("observation_limit", "identity_limit"))
            chunks.append(data)
            error_code = "callback_error"
            if adapter.is_progress(data):
                cause = dog.progressed()
                if cause is not None:
                    raise CallAborted(cause, observation=observer.freeze(cause))
                on_progress()
            error_code = "socket_error"
            if adapter.is_terminal(data):
                observer.terminal_seen = True
                done = True
                break
        cause, clean = dog.complete()
        if cause is not None:
            observation = observer.freeze(cause)
            if not clean:
                observation = replace(observation, facts=replace(
                    observation.facts, cleanup_error_code="watchdog_cleanup"))
            raise CallAborted(cause, observation=observation)
        if not clean:
            observation = observer.freeze("transport_error", "watchdog_cleanup")
            raise ProviderStreamError("watchdog_cleanup", observation=replace(
                observation, facts=replace(observation.facts,
                    cleanup_error_code="watchdog_cleanup")))
        if not done:
            raise StreamTruncated(observation=observer.freeze("truncated"))
        if observer.unsupported_fallback:
            raise ProviderStreamError("unsupported_fallback", observation=
                observer.freeze("provider_error", "unsupported_fallback"))
        final_observation = observer.freeze("complete")
        return {"events": chunks, "observation": final_observation}
    except (DispatchStopped, CallAborted, ProviderHTTPError, ProviderStreamError, StreamTruncated) as exc:
        chunks.clear()
        terminal_error = exc
        if exc.observation is None:  # e.g. an unqualified legacy callback
            exc.observation = observer.freeze("transport_error", "callback_error")
        raise
    except Exception as exc:
        chunks.clear()
        if dog is not None and dog.cause is not None:
            terminal_error = CallAborted(dog.cause, observation=observer.freeze(dog.cause))
        elif isinstance(exc, http.client.IncompleteRead):
            terminal_error = StreamTruncated(observation=observer.freeze("truncated"))
        else:
            if isinstance(exc, (TimeoutError, socket.timeout)) and dog is None:
                error_code = "connect_timeout"
            elif isinstance(exc, http.client.HTTPException):
                error_code = "http_protocol_error"
            terminal_error = ProviderStreamError(error_code, observation=
                observer.freeze("transport_error", error_code))
        raise terminal_error from None
    except BaseException:
        # Mark an actual body unwind, not a caller's handled exception context.
        control_unwind = True
        if dispatch_flight is not None:
            cause = None if dog is None else dog.cause
            dispatch_flight.control_observation = (observer.freeze(cause) if cause is not None
                else observer.freeze("transport_error", "callback_error"))
        raise
    finally:
        cleanup_errors = set()
        if terminal_error is not None and terminal_error.observation.facts.cleanup_error_code:
            cleanup_errors.add(terminal_error.observation.facts.cleanup_error_code)
        try:
            try:
                if dog is not None and not dog.cancel():
                    cleanup_errors.add("watchdog_cleanup")
            except Exception:
                cleanup_errors.add("watchdog_cleanup")
        finally:
            try:
                # A will-close response owns its file after getresponse detaches
                # it from the connection. Close it even while a traceback lives.
                if resp is not None:
                    resp.close()
            except Exception:
                cleanup_errors.add("response_cleanup")
            finally:
                try:
                    if conn is not None:
                        conn.close()
                except Exception:
                    cleanup_errors.add("connection_cleanup")
        try:
            if cleanup_errors:
                cleanup_code = (next(iter(cleanup_errors)) if len(cleanup_errors) == 1
                                else "multiple_cleanup_failures")
                chunks.clear()
                if terminal_error is not None:
                    observation = terminal_error.observation
                    terminal_error.observation = replace(observation, facts=replace(
                        observation.facts, cleanup_error_code=cleanup_code))
                elif control_unwind and dispatch_flight is not None:
                    observed = dispatch_flight.control_observation
                    dispatch_flight.control_observation = replace(observed, facts=replace(
                        observed.facts, cleanup_error_code=cleanup_code))
                elif not control_unwind:
                    # Ordinary cleanup failure must not replace process-control unwind.
                    observation = observer.freeze("transport_error", cleanup_code)
                    terminal_error = ProviderStreamError(cleanup_code, observation=replace(
                        observation, facts=replace(observation.facts,
                            cleanup_error_code=cleanup_code)))
                    raise terminal_error from None
        finally:
            if dispatch_flight is not None:
                published = (terminal_error.observation if terminal_error is not None else
                    dispatch_flight.control_observation if control_unwind else final_observation)
                dispatch_flight.observe_final(published)
