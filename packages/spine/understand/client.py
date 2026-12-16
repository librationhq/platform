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
import ipaddress
import json
import math
import re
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


#: Upper bound on per-call timeouts (1e9s ≈ 31.7 years): safely below both
#: 32-bit `time_t` and Python's `_PyTime_t` `OverflowError` boundary
#: (~9.22e9s) in `socket.settimeout(max(0.05, hard_timeout_seconds) + 5.0)`.
_MAX_TIMEOUT_SECONDS = 1_000_000_000.0


def _require_finite_number(name: str, value: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a finite number, got {value!r}")
    try:
        num = float(value)
    except OverflowError:
        raise ValueError(
            f"{name} must be a finite number, got {value!r}"
        ) from None
    if not math.isfinite(num):
        raise ValueError(f"{name} must be a finite number, got {value!r}")
    return num


def _require_positive_timeout(name: str, value: float) -> float:
    num = _require_finite_number(name, value)
    if num <= 0 or num > _MAX_TIMEOUT_SECONDS:
        raise ValueError(
            f"{name} must be a finite positive number <= "
            f"{_MAX_TIMEOUT_SECONDS}, got {value!r}"
        )
    return num


def _require_positive_int(name: str, value: int) -> int:
    if type(value) is not int or value <= 0:
        raise ValueError(f"{name} must be a positive int, got {value!r}")
    return value


def _require_port(name: str, value: int) -> int:
    if type(value) is not int or value < 1 or value > 65535:
        raise ValueError(f"{name} must be an int in 1..65535, got {value!r}")
    return value


def _require_bool(name: str, value: bool) -> bool:
    if type(value) is not bool:
        raise ValueError(f"{name} must be a bool, got {value!r}")
    return value


#: RFC 9110 §5.6.2 HTTP header field-name token grammar.
_HEADER_NAME_RE = re.compile(r"^[!#$%&'*+\-.^_`|~0-9A-Za-z]+$")

#: Hop-by-hop, framing, host, and content-coding headers that callers may
#: never smuggle or spoof via `stream_call(..., headers=...)`.
_FORBIDDEN_HEADERS = frozenset({
    "content-length",
    "transfer-encoding",
    "host",
    "accept-encoding",
    "connection",
    "te",
    "upgrade",
    "proxy-connection",
    "keep-alive",
    "trailer",
    "expect",
})


def _require_host(name: str, value: str) -> str:
    if type(value) is not str or not value:
        raise ValueError(
            f"{name} must be a non-empty exact str, got {type(value).__name__}"
        )
    if any(ord(ch) <= 0x20 or ord(ch) >= 0x7F for ch in value):
        raise ValueError(
            f"{name} must contain only printable ASCII without whitespace or controls"
        )
    if value.startswith("[") and value.endswith("]"):
        if "%" in value:
            raise ValueError(f"{name} must not contain an IPv6 zone/scope ID")
        try:
            addr = ipaddress.IPv6Address(value[1:-1])
        except ValueError:
            raise ValueError(f"{name} is not a valid IPv6 literal") from None
        if addr.scope_id is not None:
            raise ValueError(f"{name} must not contain an IPv6 zone/scope ID")
        return value
    if any(ch in "/\\?#@%:[ ]" for ch in value):
        raise ValueError(
            f"{name} must be a bare hostname or IP address without URI delimiters or port"
        )
    return value


def _require_origin_path(name: str, value: str) -> str:
    if type(value) is not str:
        raise ValueError(
            f"{name} must be an exact str, got {type(value).__name__}"
        )
    if not value.startswith("/") or value.startswith("//"):
        raise ValueError(
            f"{name} must be an origin-form path starting with a single '/', "
            f"got {value!r}"
        )
    if any(
        ord(ch) <= 0x20 or ord(ch) >= 0x7F or ch in ("\\", "#")
        for ch in value
    ):
        raise ValueError(
            f"{name} must be an ASCII origin-form path without whitespace, "
            f"controls, fragments, or backslashes, got {value!r}"
        )
    return value


def _require_str_headers(headers: dict) -> dict[str, str]:
    if type(headers) is not dict:
        raise ValueError(
            f"headers must be a dict of str->str, got {type(headers).__name__}"
        )
    cleaned: dict[str, str] = {}
    seen_lower: set[str] = set()
    for k, v in headers.items():
        if type(k) is not str or type(v) is not str:
            raise ValueError(
                "headers keys and values must be exact str, got "
                f"({type(k).__name__}, {type(v).__name__})"
            )
        if _HEADER_NAME_RE.fullmatch(k) is None:
            raise ValueError(f"invalid HTTP header name {k!r}")
        if any(
            ord(ch) < 0x20 or 0x7F <= ord(ch) <= 0x9F or ord(ch) > 0xFF
            for ch in v
        ):
            raise ValueError(f"invalid HTTP header value for {k!r}")
        lower = k.lower()
        if lower in _FORBIDDEN_HEADERS:
            raise ValueError(f"forbidden HTTP header {k!r}")
        if lower in seen_lower:
            raise ValueError(f"duplicate HTTP header {k!r}")
        seen_lower.add(lower)
        if lower == "accept":
            continue
        cleaned[k] = v
    cleaned["accept"] = "text/event-stream"
    return cleaned


class _StrictJSONError(ValueError):
    """Raised on RFC-8259 strictness violations (duplicate keys, non-finite
    constants/floats, integer digit limit violations, or excessive depth)."""


def _reject_duplicate_keys(
    pairs: list[tuple[str, object]],
) -> dict[str, object]:
    obj: dict[str, object] = {}
    for key, value in pairs:
        if key in obj:
            raise _StrictJSONError("duplicate JSON object key")
        obj[key] = value
    return obj


def _reject_non_finite_constant(_constant: str) -> object:
    raise _StrictJSONError("non-RFC-8259 JSON constant")


def _parse_finite_float(token: str) -> float:
    value = float(token)
    if not math.isfinite(value):
        raise _StrictJSONError("non-finite JSON number")
    return value


def _parse_strict_int(token: str) -> int:
    try:
        return int(token)
    except ValueError:
        raise _StrictJSONError("JSON integer digit limit exceeded") from None


def _loads_strict(raw: str) -> object:
    """Decode one strict RFC-8259 JSON value, rejecting duplicate object keys
    at any depth, `NaN`/`Infinity`/`-Infinity`, float overflow, integer digit
    limit violations, and excessive nesting depth."""
    try:
        return json.loads(
            raw,
            object_pairs_hook=_reject_duplicate_keys,
            parse_constant=_reject_non_finite_constant,
            parse_float=_parse_finite_float,
            parse_int=_parse_strict_int,
        )
    except RecursionError:
        raise _StrictJSONError("JSON nesting depth exceeded") from None


def _socket_timeout(first_progress: float, hard_timeout: float) -> float:
    first = _require_finite_number("first_progress", first_progress)
    hard = _require_finite_number("hard_timeout", hard_timeout)
    if first < 0 or first > _MAX_TIMEOUT_SECONDS:
        raise ValueError(
            f"first_progress must be a finite non-negative number <= "
            f"{_MAX_TIMEOUT_SECONDS}, got {first_progress!r}"
        )
    if hard < 0 or hard > _MAX_TIMEOUT_SECONDS:
        raise ValueError(
            f"hard_timeout must be a finite non-negative number <= "
            f"{_MAX_TIMEOUT_SECONDS}, got {hard_timeout!r}"
        )
    return max(0.05, min(first, hard))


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
        first = _require_positive_timeout("first_progress", first_progress)
        hard = _require_positive_timeout("hard_timeout", hard_timeout)
        raw_started = clock() if started is None else started
        started_at = _require_finite_number("started", raw_started)
        self._sock = sock
        self._clock = clock
        # `started` is passed in so the budget COVERS THE CONNECT. Taking
        # it here started the clock after the handshake, which is the
        # window a door measured running unguarded.
        self._started = started_at
        self._first_progress = first
        self._hard_timeout = hard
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
        try:
            now = _require_finite_number("clock()", self._clock())
        except ValueError:
            raise
        except Exception as exc:
            raise ValueError(
                f"clock() failed during progress update: {type(exc).__name__}"
            ) from exc
        with self._lock:
            self._progressed = True
            self._last_progress = now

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
            try:
                now = _require_finite_number("clock()", self._clock())
                remaining = deadline - now
            except Exception:
                remaining = float("nan")
            if not math.isfinite(remaining) or remaining <= 0:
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
        frame = _loads_strict(data)
    except ValueError:
        return False
    if not isinstance(frame, dict):
        return False
    kind = frame.get("type")
    return isinstance(kind, str) and kind != "ping"


def anthropic_is_terminal(data: str) -> bool:
    """The Anthropic Messages API's own terminal frame.

    `message_stop` — not `[DONE]`, which belongs to a different vendor's
    protocol and was in this file until a door caught it.
    """
    try:
        frame = _loads_strict(data)
    except ValueError:
        return False
    return isinstance(frame, dict) and frame.get("type") == "message_stop"


def anthropic_error_of(data: str):
    """`(kind, message)` if this frame IS the provider reporting failure.

    Third question the provider alone can answer, beside "are you
    finished" and "are you working" — and leaving it out is what let a
    529 that kept the socket open ride the whole 30s cap.
    """
    try:
        frame = _loads_strict(data)
    except _StrictJSONError as exc:
        return ("malformed_event", str(exc))
    except ValueError:
        return None
    if not isinstance(frame, dict) or frame.get("type") != "error":
        return None
    # NOT `or {}`: a non-dict truthy `error` (a bare string, a
    # list, a number) raised inside the try and was swallowed by the
    # same `except` that handles unparseable JSON — so a REAL error
    # frame degraded silently to "an ordinary frame", reset liveness
    # and rode the full cap.
    err = frame.get("error")
    err = err if isinstance(err, dict) else {}
    return (str(err.get("type", "error")), str(err.get("message", "")))


#: ONE adapter, because callables handed over separately can disagree
#: — and the shipped pair ALREADY disagreed, giving opposite answers on
#: all 17 adversarial inputs with nothing comparing them. Not the
#: sentinel bug again (transport no longer asserts protocol) but its
#: successor in the same class: one provider's protocol answered in two
#: places.
def _has_valid_openai_usage(usage: object) -> bool:
    if not isinstance(usage, dict):
        return False
    for field in ("prompt_tokens", "completion_tokens"):
        val = usage.get(field)
        if isinstance(val, int) and not isinstance(val, bool) and val >= 0:
            return True
    return False


def openai_is_progress(data: str) -> bool:
    """OpenAI-compatible progress — aligned with `_assemble_openai()` and
    `chars_in_events()` (issue #2854).

    NOTE THE TWO DOCTRINES: the Anthropic adapter counts any documented
    non-ping frame (its wire has typed frames; keep-alives are
    distinguishable) — this wire has no frame type, so the-model-
    answering is the only honest discriminator. Q-11 still holds the
    first-token-clock question for both.

    Progress is THE MODEL ANSWERING on the consumed choice (`choices[0]`):
    a non-empty `content` or `reasoning_content` delta (K3's thinking
    phase is progress — never silence), or a `usage` frame (top-level or
    Moonshot's legacy `choices[0].usage`) carrying at least one valid
    non-bool non-negative `int` token count (`prompt_tokens` or
    `completion_tokens`). NOT progress: `[DONE]`, garbage, `{}`-shaped
    keep-alives, empty/invalid `usage` dicts, empty deltas, the bare role
    handshake, `choices[1+]`, and unconsumed `tool_calls` fragments.
    """
    try:
        frame = _loads_strict(data)
    except ValueError:
        return False
    if not isinstance(frame, dict):
        return False
    if _has_valid_openai_usage(frame.get("usage")):
        return True
    choices = frame.get("choices")
    if not isinstance(choices, list) or not choices:
        return False
    first = choices[0]
    if not isinstance(first, dict):
        return False
    if _has_valid_openai_usage(first.get("usage")):
        return True
    delta = first.get("delta")
    if not isinstance(delta, dict):
        return False
    if isinstance(delta.get("content"), str) and delta["content"]:
        return True
    if isinstance(delta.get("reasoning_content"), str) \
            and delta["reasoning_content"]:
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
        frame = _loads_strict(data)
    except _StrictJSONError as exc:
        return ("malformed_event", str(exc))
    except ValueError:
        return None
    if not isinstance(frame, dict):
        return None
    if "error" in frame and frame["error"] is not None:
        # Presence + non-null, matching `anthropic_error_of`: `"error": null`
        # on a healthy chunk must not fabricate a failure, while falsy
        # non-null error payloads (`{}`, `""`, `0`, `[]`, `False`) must
        # never be silently ignored.
        err = frame["error"]
        err = err if isinstance(err, dict) else {}
        return (str(err.get("type", "error")), str(err.get("message", "")))
    choices = frame.get("choices")
    if isinstance(choices, list) and choices:
        first = choices[0]
        if isinstance(first, dict) and \
                first.get("finish_reason") == "content_filter":
            return ("content_filter",
                    "the provider filtered the completion")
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


def _require_adapter(adapter: Adapter) -> Adapter:
    if type(adapter) is not Adapter:
        raise ValueError(
            f"adapter must be an Adapter, got {type(adapter).__name__}"
        )
    for slot in ("is_terminal", "is_progress", "error_of"):
        if not callable(getattr(adapter, slot)):
            raise ValueError(f"adapter.{slot} must be callable")
    return adapter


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
    _require_host("host", host)
    _require_port("port", port)
    _require_origin_path("path", path)
    _require_bool("tls", tls)
    _require_adapter(adapter)
    if not callable(on_progress):
        raise ValueError(
            f"on_progress must be callable, got {type(on_progress).__name__}"
        )
    req_headers = _require_str_headers(headers)
    first_progress_seconds = _require_positive_timeout(
        "first_progress_seconds", first_progress_seconds
    )
    hard_timeout_seconds = _require_positive_timeout(
        "hard_timeout_seconds", hard_timeout_seconds
    )
    payload = json.dumps(body, allow_nan=False)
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
        conn.request("POST", path, body=payload, headers=req_headers)
        resp = conn.getresponse()
        if resp.status >= 400:
            # A refusal the provider MADE, distinct from one we made.
            # Its own type so the sealed `detail` says more than
            # "RuntimeError" — 429, 401 and 529 want different responses
            # and flattening them is docketed.
            raise ProviderHTTPError(f"provider returned HTTP {resp.status}")
        total = 0
        done = False
        while True:
            # BOUNDED. `http.client` caps HEADER lines at 65 536 and the
            # body at none: a door fed one unterminated line and measured
            # RSS go from 20.9 MB to 4063.8 MB inside a 4.2s budget. At §5.1's
            # 30s backstop that is multi-gigabyte, and an OOM takes every
            # concurrent card with it.
            # Read one extra byte to distinguish an exact-limit frame
            # from a longer one when readline honors its size argument.
            # Some Python versions can also return more than requested
            # for chunked responses, so check the actual length below.
            line = resp.readline(MAX_FRAME_BYTES + 1)
            if not line:
                break
            if len(line) > MAX_FRAME_BYTES:
                raise ProviderStreamError(
                    "oversized_frame",
                    f"frame exceeds the {MAX_FRAME_BYTES}-byte limit")
            total += len(line)
            if total > MAX_STREAM_BYTES:
                raise ProviderStreamError(
                    "oversized_stream",
                    f"{total} bytes accumulated, cap {MAX_STREAM_BYTES}")
            line = line.strip()
            if not line.startswith(b"data:"):
                continue
            try:
                data = line[5:].strip().decode("utf-8", "strict")
            except UnicodeDecodeError as exc:
                if dog.cause is not None:
                    raise CallAborted(dog.cause) from exc
                raise ProviderStreamError(
                    "invalid_utf8",
                    f"non-UTF-8 SSE frame: {exc.reason}",
                ) from exc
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
