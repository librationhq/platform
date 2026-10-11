"""The real provider `call`, assembled behind the seam (D5 piece 3).

`run_pipeline` takes `call(step, prompt, on_progress)` as a parameter and
every test passes a fake; nothing in production builds a real one. This is
the factory that does — for Anthropic's Messages API, over the socket-
holding transport that `client.py` already proved against a server that
stalls, dribbles, refuses and dies. Nothing here re-implements the wire:
`client.stream_call` holds the socket and the §5.1 watchdog, `client.
ANTHROPIC` is the protocol adapter. This module only ASSEMBLES the request
and READS the streamed answer back out.

**REAL CALLS NEED A KEY, AND WITHOUT ONE THIS REFUSES TO BUILD.** The key
comes from the environment (`ANTHROPIC_API_KEY`), never a literal, never a
default — a live call the founder has not funded must not be constructible
by accident. The witnesses run against a LOCAL FAKE (host/port/tls
injected), never the live provider.

**IT RETURNS `CallResult`, SO THE TOKENS REACH THE LEDGER.** The provider
reports `usage` in its own stream; this reads it out and hands it back with
the output, and the pipeline threads it to `ai_runs` — which is the only
thing that makes D5 piece 1's spend breaker see real money.
"""

from __future__ import annotations

import json
from typing import Callable

from packages.spine.understand.client import (ANTHROPIC, OPENAI_COMPAT,
                                               CallResult, stream_call)
from packages.spine.understand.runs import Prompt


def _turns(prompt) -> tuple[str | None, str]:
    """`(system, user)` — the ONLY place this seam splits a prompt.

    **THE INJECTION BOUNDARY IS STRUCTURAL HERE OR IT IS NOWHERE**
    (founder ruling C5-3 / F-1). A `Prompt` travels as two turns and
    NOTHING in this module concatenates them; a bare `str` is one user
    turn with no system turn, which is what every caller meant before the
    split existed and is still the honest state until the founder's
    standing instruction lands (`PROMPTS_RATIFICATION.md` §2).

    Written once and read by both factories, because the defect was
    never Anthropic-specific: `make_openai_compat_call` shipped the same
    single user message to a different vendor.
    """
    if isinstance(prompt, Prompt):
        return prompt.system, prompt.user
    return None, prompt


#: Anthropic's streamed answer is a sequence of SSE `data:` objects; the
#: model's text rides `content_block_delta`, and the token usage rides
#: `message_start` (input, and an initial output) then the final
#: `message_delta` (the cumulative output). These are the provider's
#: documented shapes — the same ones `client.anthropic_is_progress` reads.
_HOST = "api.anthropic.com"
_PATH = "/v1/messages"
_VERSION = "2023-06-01"


#: `ai_runs.tokens_in`/`tokens_out` are `integer` (0004): a larger count
#: cannot be sealed at all.
_LARGEST_SEALABLE_COUNT = 2 ** 31 - 1


def _a_count(value) -> bool:
    """A usage count the ledger may seal: an int, never a bool, never
    negative — the OpenAI reader's law, held here too since 0130 refuses a
    negative count at the table (a hostile frame must seal NULL, then a
    flagged estimate, never a number the provider did not honestly give).

    **AND NO LARGER THAN THE COLUMN (round 5, door 5001's round-4 A5).** A
    count past `integer` failed the seal with `NumericValueOutOfRange` and
    the pass left no `ai_runs` row — a billed call priced at nothing. It is
    now a lie like any other: both counts `None`, then the flagged
    estimate, sealed."""
    return isinstance(value, int) and not isinstance(value, bool) \
        and 0 <= value <= _LARGEST_SEALABLE_COUNT


def _counts(usage, keys) -> tuple[dict, bool]:
    """`(the honest counts among keys, whether the block lied)`. An absent
    block is silence, not a lie; a block that is not an object, or a key
    whose value fails `_a_count`, is a lie (door 5023's A1 and A2)."""
    if usage is None:
        return {}, False
    if not isinstance(usage, dict):
        return {}, True
    good = {k: usage[k] for k in keys if k in usage and _a_count(usage[k])}
    return good, any(k in usage and k not in good for k in keys)


def _assemble(events: list[str]) -> tuple[str, int | None, int | None,
                                          str | None]:
    """The model's text and its token usage, read out of the streamed
    events. Unparseable frames are skipped (the transport already refused
    the ones that matter); a missing usage field stays `None` and seals as
    NULL rather than a fabricated zero.

    **ONE LIE POISONS THE PAIR (round 4, door 5023's A1 and A2).** A
    `usage` block that is not an object, or any count that fails
    `_a_count` — in the start or in a later delta — makes BOTH counts
    `None`. The pipeline then seals a flagged estimate (H5) instead of the
    honest-looking remainder: before this, a negative delta after an honest
    start left the start's placeholder output count (`1`) sealed unflagged,
    and a list-shaped block raised.

    **AND A SILENT DELTA IS NOT A COUNT (round 5, door 5023's round-4 A1).**
    The cumulative output count lives in `message_delta`; a delta with no
    `usage`, or one without `output_tokens`, leaves the start's placeholder
    standing as if the provider had reported it — so it too makes both
    counts `None`. THE CEILING, STATED: a stream with no `message_delta` at
    all keeps the start's counts (a completed Anthropic stream always sends
    one before `message_stop`; the transport refuses a truncated one)."""
    text: list[str] = []
    tokens_in: int | None = None
    tokens_out: int | None = None
    model_served: str | None = None
    lied = False
    for raw in events:
        try:
            obj = json.loads(raw)
        except (json.JSONDecodeError, ValueError):
            continue
        if not isinstance(obj, dict):
            continue
        kind = obj.get("type")
        if kind == "content_block_delta":
            delta = obj.get("delta")
            delta = delta if isinstance(delta, dict) else {}
            if delta.get("type") == "text_delta":
                piece = delta.get("text")
                # ONLY a real string is the model's text. A hostile or
                # buggy frame with a non-string `text` must not inject
                # `str(None)` == "None" (or a number's digits) into an
                # answer the model never wrote — a door named this.
                if isinstance(piece, str):
                    text.append(piece)
        elif kind == "message_start":
            message = obj.get("message")
            message = message if isinstance(message, dict) else {}
            good, bad = _counts(message.get("usage"),
                                ("input_tokens", "output_tokens"))
            lied = lied or bad
            tokens_in = good.get("input_tokens", tokens_in)
            tokens_out = good.get("output_tokens", tokens_out)
            served = message.get("model")
            if isinstance(served, str) and served:
                model_served = served    # Q-40: the provider's own echo
        elif kind == "message_delta":
            good, bad = _counts(obj.get("usage"), ("output_tokens",))
            # a lie, or silence on the cumulative count, both poison
            lied = lied or bad or "output_tokens" not in good
            # cumulative — the last honest count wins
            tokens_out = good.get("output_tokens", tokens_out)
    if lied:
        tokens_in = tokens_out = None
    return "".join(text), tokens_in, tokens_out, model_served


def make_anthropic_call(*, model: str, api_key: str,
                        first_progress_seconds: float,
                        hard_timeout_seconds: float, max_tokens: int,
                        host: str = _HOST, port: int = 443,
                        tls: bool = True) -> Callable:
    """Build the pipeline's `call` for Anthropic's Messages API.

    `api_key` must be non-empty — a live call the founder has not funded is
    not constructible here (read it from `ANTHROPIC_API_KEY`; this function
    does not touch the environment itself, so a test can hand it a fake
    key and a fake host). `first_progress_seconds` / `hard_timeout_seconds`
    are §5.1's budgets and `max_tokens` the request cap — all REQUIRED, no
    invented floor. `host`/`port`/`tls` default to the live endpoint and
    are overridden to point every witness at a local fake.
    """
    if not api_key:
        raise ValueError(
            "make_anthropic_call needs an API key — a live model call the "
            "founder has not funded must not be constructible; set "
            "ANTHROPIC_API_KEY, or this stays a seam with no real caller")
    headers = {
        "x-api-key": api_key,
        "anthropic-version": _VERSION,
        "content-type": "application/json",
    }

    def call(step: str, prompt, on_progress):
        system, user = _turns(prompt)
        body = {
            "model": model,
            "max_tokens": max_tokens,
            "stream": True,
            "messages": [{"role": "user", "content": user}],
        }
        # ANTHROPIC'S OWN SLOT — a TOP-LEVEL `system`, never a message
        # with `role: "system"` (the Messages API refuses that role). The
        # key is ABSENT rather than null when there is no standing
        # instruction: a `"system": null` would be a request field the
        # provider must interpret, where absence is simply the older
        # shape every existing recording was made against.
        if system is not None:
            body["system"] = system
        raw = stream_call(
            host=host, port=port, path=_PATH, headers=headers, body=body,
            on_progress=on_progress,
            first_progress_seconds=first_progress_seconds,
            hard_timeout_seconds=hard_timeout_seconds,
            adapter=ANTHROPIC, tls=tls)
        text, tokens_in, tokens_out, model_served = _assemble(raw["events"])
        # The model was PROMPTED for JSON; a well-formed answer parses to
        # the object `parse_response` validates. A malformed one is handed
        # back as the raw string, which `parse_response` turns into an
        # honest `Abstained("invalid_output")` — this module never guesses
        # a claim the model did not make.
        try:
            output = json.loads(text)
        except (json.JSONDecodeError, ValueError):
            output = text
        return CallResult(output, tokens_in, tokens_out, model_served)

    return call


def _assemble_openai(events: list[str]) -> tuple[str, int | None,
                                                 int | None, str | None]:
    """The OpenAI-compatible read: text from `delta.content` strings
    (the same only-a-real-string law as the Anthropic side — and
    `reasoning_content` is DISCARDED, never output: a model's thinking
    is prose the unerasable row must not receive by a side door, W5-1);
    usage read from BOTH homes — top-level `usage` on any frame, else
    Moonshot's legacy `choices[0].usage` (the #1 wild bug is reading only
    the standard home and sealing zeros); `model` taken from every frame
    that carries it, LAST wins (the Azure lesson: a first chunk can ship
    an empty model). Missing usage stays None — NULL, never a fabricated
    zero."""
    text: list[str] = []
    tokens_in: int | None = None
    tokens_out: int | None = None
    model_served: str | None = None
    for raw in events:
        try:
            obj = json.loads(raw)
        except (json.JSONDecodeError, ValueError):
            continue
        if not isinstance(obj, dict):
            continue
        served = obj.get("model")
        if isinstance(served, str) and served:
            model_served = served
        choices = obj.get("choices")
        first = choices[0] if isinstance(choices, list) and choices else {}
        if isinstance(first, dict):
            delta = first.get("delta") or {}
            piece = delta.get("content") if isinstance(delta, dict) else None
            if isinstance(piece, str):
                text.append(piece)
        # LEGACY first, TOP-LEVEL last — so the standard home WINS when
        # both are present (a door fed (1000,2000) top-level against
        # (7,9) legacy and the old order sealed the legacy pair into the
        # immutable ledger — the exact class LiteLLM was rejected for).
        for usage in (first.get("usage") if isinstance(first, dict) else None,
                      obj.get("usage")):
            if isinstance(usage, dict):
                ti, to = usage.get("prompt_tokens"), usage.get("completion_tokens")
                # ints only, never negative: a string seals garbage and a
                # negative count makes the spend breaker fail OPEN.
                if isinstance(ti, int) and not isinstance(ti, bool) and ti >= 0:
                    tokens_in = ti
                if isinstance(to, int) and not isinstance(to, bool) and to >= 0:
                    tokens_out = to
    return "".join(text), tokens_in, tokens_out, model_served


def make_openai_compat_call(*, model: str, api_key: str,
                            first_progress_seconds: float,
                            hard_timeout_seconds: float,
                            max_completion_tokens: int, host: str,
                            port: int = 443,
                            path: str = "/v1/chat/completions",
                            tls: bool = True,
                            reasoning_effort: str | None = None) -> Callable:
    """Build the pipeline's `call` for an OpenAI-compatible provider
    (Moonshot/Kimi, Fireworks, OpenAI, Groq, Together — card-6's locked
    second protocol; the HOST decides which, and the registry that names
    lawful hosts is code, the egress allowlist).

    The no-key law is inherited verbatim: a live call the founder has not
    funded must not be constructible. `max_completion_tokens` is the
    K3-verified parameter name AND the TPM footgun the research named —
    required, no invented default. `stream_options.include_usage` is
    always sent (without it a compatible provider seals NULLs forever).
    Sampling params are deliberately NOT sent: K3 locks them, and the
    minimal body is the safest surface against every host's quirks.
    """
    if not api_key:
        raise ValueError(
            "make_openai_compat_call needs an API key — a live model call "
            "the founder has not funded must not be constructible; set the "
            "provider's key env, or this stays a seam with no real caller")
    headers = {
        "authorization": f"Bearer {api_key}",
        "content-type": "application/json",
    }

    def call(step: str, prompt, on_progress):
        system, user = _turns(prompt)
        # THE SAME BOUNDARY, THIS PROTOCOL'S SPELLING. OpenAI-compatible
        # hosts carry the standing instruction as a FIRST MESSAGE with
        # `role: "system"`; there is no top-level field. The person's
        # words stay in their own turn either way, which is the law —
        # the wire format is the vendor's.
        messages = [{"role": "user", "content": user}]
        if system is not None:
            messages.insert(0, {"role": "system", "content": system})
        body = {
            "model": model,
            "max_completion_tokens": max_completion_tokens,
            "stream": True,
            "stream_options": {"include_usage": True},
            "messages": messages,
        }
        if reasoning_effort is not None:
            # **A REASONING CONTROL, NOT A SAMPLING PARAM — RATIFIED
            # `"medium"` for the understand steps (D-137 ruling 2).**
            # K3 always reasons; the measured default was ~8.3s of
            # thinking before the first answer token on a real u1-shaped
            # call, `low` measured ~2.3s with a correct answer. Sampling
            # params stay locked by the standing ruling; this documented
            # Fireworks control enters the surface by his word only.
            body["reasoning_effort"] = reasoning_effort
        raw = stream_call(
            host=host, port=port, path=path, headers=headers, body=body,
            on_progress=on_progress,
            first_progress_seconds=first_progress_seconds,
            hard_timeout_seconds=hard_timeout_seconds,
            adapter=OPENAI_COMPAT, tls=tls)
        text, tokens_in, tokens_out, model_served = _assemble_openai(
            raw["events"])
        try:
            output = json.loads(text)
        except (json.JSONDecodeError, ValueError):
            output = text
        return CallResult(output, tokens_in, tokens_out, model_served)

    return call


def chars_in_events(events) -> int:
    """H5 (Movement 4): the characters of ANSWER text a truncated stream
    actually delivered — the raw material for a flagged token estimate.

    Lives HERE because frame shapes are this module's knowledge: the
    OpenAI-compat delta (`choices[0].delta.content`) and the Anthropic
    delta (`delta.text` on `content_block_delta`) are both read, and an
    unrecognized frame counts zero rather than guessing. Reasoning deltas
    are deliberately NOT counted: the estimate prices what a caller would
    have received, and the residual (server-side reasoning on a cut call)
    is named in 0117 as the estimate's honest under-count.

    **THE EVENTS ARRIVE AS STRINGS, and the first cut of this function
    was dead code because it did not know that** (the M4 door, blocking
    finding 1): `StreamTruncated.events` is the client's raw decoded SSE
    `data:` payloads — `list[str]` — and a helper that skipped every
    non-dict returned 0 on every real truncation while four prose sites
    claimed delivered-output counting. Zero tests touched it; the suite
    was green around a corpse. So: a string event is parsed as JSON
    here, an unparseable one counts zero, and the pipeline witness now
    drives REAL chunks through a truncation and demands tokens_out > 0."""
    import json as _json
    total = 0
    for ev in events or ():
        if isinstance(ev, str):
            try:
                ev = _json.loads(ev)
            except ValueError:
                continue
        if not isinstance(ev, dict):
            continue
        try:
            choices = ev.get("choices")
            if choices:
                delta = (choices[0] or {}).get("delta") or {}
                content = delta.get("content")
                if isinstance(content, str):
                    total += len(content)
                continue
            if ev.get("type") == "content_block_delta":
                text = (ev.get("delta") or {}).get("text")
                if isinstance(text, str):
                    total += len(text)
        except (AttributeError, IndexError, TypeError):
            continue
    return total
