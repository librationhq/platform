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

from packages.spine.understand.client import ANTHROPIC, CallResult, stream_call

#: Anthropic's streamed answer is a sequence of SSE `data:` objects; the
#: model's text rides `content_block_delta`, and the token usage rides
#: `message_start` (input, and an initial output) then the final
#: `message_delta` (the cumulative output). These are the provider's
#: documented shapes — the same ones `client.anthropic_is_progress` reads.
_HOST = "api.anthropic.com"
_PATH = "/v1/messages"
_VERSION = "2023-06-01"


def _assemble(events: list[str]) -> tuple[str, int | None, int | None]:
    """The model's text and its token usage, read out of the streamed
    events. Unparseable frames are skipped (the transport already refused
    the ones that matter); a missing usage field stays `None` and seals as
    NULL rather than a fabricated zero."""
    text: list[str] = []
    tokens_in: int | None = None
    tokens_out: int | None = None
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
        elif kind == "message_delta":
            usage = obj.get("usage") or {}
            if "output_tokens" in usage:      # cumulative — the last wins
                tokens_out = usage["output_tokens"]
    return "".join(text), tokens_in, tokens_out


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

    def call(step: str, prompt: str, on_progress):
        body = {
            "model": model,
            "max_tokens": max_tokens,
            "stream": True,
            "messages": [{"role": "user", "content": prompt}],
        }
        raw = stream_call(
            host=host, port=port, path=_PATH, headers=headers, body=body,
            on_progress=on_progress,
            first_progress_seconds=first_progress_seconds,
            hard_timeout_seconds=hard_timeout_seconds,
            adapter=ANTHROPIC, tls=tls)
        text, tokens_in, tokens_out = _assemble(raw["events"])
        # The model was PROMPTED for JSON; a well-formed answer parses to
        # the object `parse_response` validates. A malformed one is handed
        # back as the raw string, which `parse_response` turns into an
        # honest `Abstained("invalid_output")` — this module never guesses
        # a claim the model did not make.
        try:
            output = json.loads(text)
        except (json.JSONDecodeError, ValueError):
            output = text
        return CallResult(output, tokens_in, tokens_out)

    return call
