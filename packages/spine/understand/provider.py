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

from packages.spine.reasons import has_visible_character
from packages.spine.understand.client import (ANTHROPIC, OPENAI_COMPAT,
                                               CallResult,
                                               _require_positive_int,
                                               _require_positive_timeout,
                                               stream_call)
from packages.spine.understand.contracts import Abstained
from packages.spine.understand.runs import Prompt


def _has_forbidden_control_char(value: str) -> bool:
    for c in value:
        code = ord(c)
        if (
            code < 0x20
            or 0x7F <= code <= 0x9F
            or code in (0x2028, 0x2029)
            or 0x202A <= code <= 0x202E
            or 0x2066 <= code <= 0x2069
            or 0xD800 <= code <= 0xDFFF
        ):
            return True
    return False


def _require_visible_single_line_str(name: str, value: str) -> str:
    if (
        type(value) is not str
        or not has_visible_character(value)
        or _has_forbidden_control_char(value)
        or value[0].isspace()
        or value[-1].isspace()
    ):
        raise ValueError(
            f"{name} must be a non-empty visible single-line str without "
            f"control characters or surrounding whitespace, got {value!r}"
        )
    return value


def _require_api_key(value: str, *, caller: str, env_hint: str) -> str:
    if (
        type(value) is not str
        or not has_visible_character(value)
        or not all(0x21 <= ord(c) <= 0x7E for c in value)
    ):
        # Never interpolate `value`: a credential or malformed secret must
        # never appear verbatim in exception text.
        raise ValueError(
            f"{caller} needs a valid non-empty API key — a live model call "
            f"the founder has not funded must not be constructible; set "
            f"{env_hint}, or this stays a seam with no real caller"
        )
    return value


def _require_exact_timeout(name: str, value: float) -> float:
    if type(value) not in (int, float):
        raise ValueError(
            f"{name} must be a finite positive int or float, got {value!r}"
        )
    return _require_positive_timeout(name, value)


def _require_host(value: str) -> str:
    if (
        type(value) is not str
        or value == ""
        or not all(0x21 <= ord(c) <= 0x7E for c in value)
        or any(c in "/?#@\\" for c in value)
    ):
        raise ValueError(f"host must be a valid hostname, got {value!r}")
    return value


def _require_port(value: int) -> int:
    if type(value) is not int or not (1 <= value <= 65535):
        raise ValueError(f"port must be an int in 1..65535, got {value!r}")
    return value


def _require_request_path(value: str) -> str:
    if (
        type(value) is not str
        or not value.startswith("/")
        or not all(0x21 <= ord(c) <= 0x7E for c in value)
    ):
        raise ValueError(
            f"path must be an ASCII request path starting with '/', got {value!r}"
        )
    return value


def _require_bool(name: str, value: bool) -> bool:
    if type(value) is not bool:
        raise ValueError(f"{name} must be a bool, got {value!r}")
    return value


def _require_optional_reasoning_effort(value: str | None) -> str | None:
    if value is None:
        return None
    if (
        type(value) is not str
        or value == ""
        or not all(0x21 <= ord(c) <= 0x7E for c in value)
    ):
        raise ValueError(
            "reasoning_effort must be None or a non-empty printable ASCII "
            f"token, got {value!r}"
        )
    return value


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


def _assemble(events: list[str]) -> tuple[str, int | None, int | None,
                                          str | None]:
    """The model's text and its token usage, read out of the streamed
    events. Unparseable frames are skipped (the transport already refused
    the ones that matter); a missing usage field stays `None` and seals as
    NULL rather than a fabricated zero."""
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
        kind = obj.get("type")
        if kind == "content_block_delta":
            delta = obj.get("delta") or {}
            if delta.get("type") == "text_delta":
                piece = delta.get("text")
                # ONLY a real string is the model's text. A hostile or
                # buggy frame with a non-string `text` must not inject
                # `str(None)` == "None" (or a number's digits) into an
                # answer the model never wrote — a door named this.
                if isinstance(piece, str):
                    text.append(piece)
        elif kind == "message_start":
            usage = (obj.get("message") or {}).get("usage") or {}
            if "input_tokens" in usage:
                tokens_in = usage["input_tokens"]
            if "output_tokens" in usage:
                tokens_out = usage["output_tokens"]
            served = (obj.get("message") or {}).get("model")
            if isinstance(served, str) and served:
                model_served = served    # Q-40: the provider's own echo
        elif kind == "message_delta":
            usage = obj.get("usage") or {}
            if "output_tokens" in usage:      # cumulative — the last wins
                tokens_out = usage["output_tokens"]
    return "".join(text), tokens_in, tokens_out, model_served


def _anthropic_refused(events: list[str]) -> bool:
    """Read only the provider's native stop reason, never model text.

    Called after `stream_call` has required `message_stop`; an error or
    truncated stream must keep its transport meaning even if it carried
    a refusal delta before it failed. Usage-only deltas do not erase a
    reason; if the provider supplies another reason, its last value wins.
    """
    reason = None
    for raw in events:
        try:
            frame = json.loads(raw)
        except (json.JSONDecodeError, ValueError):
            continue
        if not isinstance(frame, dict) or frame.get("type") != "message_delta":
            continue
        delta = frame.get("delta")
        if isinstance(delta, dict) and "stop_reason" in delta:
            reason = delta["stop_reason"]
    return reason == "refusal"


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
    model = _require_visible_single_line_str("model", model)
    api_key = _require_api_key(
        api_key,
        caller="make_anthropic_call",
        env_hint="ANTHROPIC_API_KEY",
    )
    first_progress_seconds = _require_exact_timeout(
        "first_progress_seconds", first_progress_seconds
    )
    hard_timeout_seconds = _require_exact_timeout(
        "hard_timeout_seconds", hard_timeout_seconds
    )
    max_tokens = _require_positive_int("max_tokens", max_tokens)
    host = _require_host(host)
    port = _require_port(port)
    tls = _require_bool("tls", tls)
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
        if _anthropic_refused(raw["events"]):
            # A typed abstention is trusted by parse_response; model JSON
            # remains a dict and cannot promote itself into this cause.
            output = Abstained(cause="refusal")
        else:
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
    model = _require_visible_single_line_str("model", model)
    api_key = _require_api_key(
        api_key,
        caller="make_openai_compat_call",
        env_hint="the provider's key env",
    )
    first_progress_seconds = _require_exact_timeout(
        "first_progress_seconds", first_progress_seconds
    )
    hard_timeout_seconds = _require_exact_timeout(
        "hard_timeout_seconds", hard_timeout_seconds
    )
    max_completion_tokens = _require_positive_int(
        "max_completion_tokens", max_completion_tokens
    )
    host = _require_host(host)
    port = _require_port(port)
    path = _require_request_path(path)
    tls = _require_bool("tls", tls)
    reasoning_effort = _require_optional_reasoning_effort(reasoning_effort)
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
