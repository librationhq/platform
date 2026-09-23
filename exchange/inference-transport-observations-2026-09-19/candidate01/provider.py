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
                                               CallResult, CallAborted, ProviderStreamError,
                                               observe_events, observed_model, stream_call)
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


def _text(events, protocol):
    """Ephemeral answer assembly only; identity/usage have one observer."""
    text = []
    for raw in events:
        try:
            obj = json.loads(raw)
        except (ValueError, RecursionError):
            continue
        if not isinstance(obj, dict):
            continue
        if protocol == "anthropic" and obj.get("type") == "content_block_delta":
            delta = obj.get("delta")
            if not isinstance(delta, dict):
                raise ValueError("invalid_answer_frame")
            if delta.get("type") == "text_delta" and isinstance(delta.get("text"), str):
                text.append(delta["text"])
        elif protocol == "openai_compat":
            choices = obj.get("choices")
            first = choices[0] if isinstance(choices, list) and choices else {}
            if not isinstance(first, dict):
                raise ValueError("invalid_answer_frame")
            delta = first.get("delta")
            if delta is not None and not isinstance(delta, dict):
                raise ValueError("invalid_answer_frame")
            if isinstance(delta, dict) and isinstance(delta.get("content"), str):
                text.append(delta["content"])
    return "".join(text)


def _assemble(events: list[str]) -> tuple[str, int | None, int | None, str | None]:
    observation = observe_events(events, protocol="anthropic")
    return (_text(events, "anthropic"), observation.facts.tokens_in,
            observation.facts.tokens_out, observed_model(observation))


def _result(raw, protocol):
    observation = raw["observation"]
    if observation.facts.refusal_signals:
        raw["events"].clear()
        raise CallAborted("refusal", observation=observation)
    try:
        text = _text(raw["events"], protocol)
        try:
            output = json.loads(text)
        except (ValueError, RecursionError):
            output = text
    except Exception:
        raise ProviderStreamError("assembly_error", observation=observation) from None
    finally:
        raw["events"].clear()
    return CallResult(output, observation.facts.tokens_in,
                      observation.facts.tokens_out, observed_model(observation),
                      observation)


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
        return _result(raw, "anthropic")

    return call


def _assemble_openai(events: list[str]) -> tuple[str, int | None, int | None, str | None]:
    observation = observe_events(events, protocol="openai_compat")
    return (_text(events, "openai_compat"), observation.facts.tokens_in,
            observation.facts.tokens_out, observed_model(observation))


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
        return _result(raw, "openai_compat")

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
