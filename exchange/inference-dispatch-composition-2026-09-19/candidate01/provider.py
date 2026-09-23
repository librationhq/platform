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
from dataclasses import dataclass
from uuid import UUID
import qualification_candidates as qualification_values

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
        body = _request_body("anthropic", model, max_tokens, system, user, None)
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
        body = _request_body("openai_compat", model, max_completion_tokens,
                             system, user, reasoning_effort)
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


def _request_body(protocol, model, limit, system, user, reasoning_effort):
    """One actual builder for both legacy factories and the composed request."""
    if protocol == "anthropic":
        body = {"model": model, "max_tokens": limit, "stream": True,
                "messages": [{"role": "user", "content": user}]}
        if system is not None:
            body["system"] = system
    else:
        messages = [{"role": "user", "content": user}]
        if system is not None:
            messages.insert(0, {"role": "system", "content": system})
        body = {"model": model, "max_completion_tokens": limit, "stream": True,
                "stream_options": {"include_usage": True}, "messages": messages}
        if reasoning_effort is not None:
            body["reasoning_effort"] = reasoning_effort
    return body


@dataclass(frozen=True, slots=True, repr=False)
class PreparedRequest:
    """Protected ephemeral exact bytes; its construction grants no authority."""
    request_id: UUID
    attempt_id: UUID
    capture_id: UUID
    manifest: qualification_values.BackendManifestCandidate
    physical_port: int
    physical_tls: bool
    body: bytes
    headers: tuple[tuple[str, str], ...]

    def __post_init__(self):
        if (not all(type(v) is UUID for v in (self.request_id, self.attempt_id, self.capture_id))
                or type(self.manifest) is not qualification_values.BackendManifestCandidate
                or type(self.physical_port) is not int or not 1 <= self.physical_port <= 65535
                or type(self.physical_tls) is not bool or type(self.body) is not bytes
                or type(self.headers) is not tuple
                or not all(type(p) is tuple and len(p) == 2 and all(type(v) is str for v in p)
                           for p in self.headers)):
            raise ValueError("Prepared request shape is unavailable.")
        self.manifest.__post_init__()


def prepare_fictional_request(*, request_id, attempt_id, capture_id, manifest, prompt,
                               physical_port, physical_tls):
    """The explicit numeric-loopback rehearsal substitution, not live egress.

    Logical endpoint/settings remain exactly in manifest. No environment/key is
    read. The literal credential is fictional; no arbitrary key may enter here.
    """
    if type(prompt) is not Prompt or type(manifest) is not qualification_values.BackendManifestCandidate:
        raise ValueError("Prepared request input is unavailable.")
    manifest.__post_init__()
    settings = manifest.scope.settings
    system, user = _turns(prompt)
    body = _request_body(settings.wire, manifest.requested_model_id,
                         settings.token_limit, system, user, settings.reasoning_effort)
    if settings.wire == "anthropic":
        headers = (("x-api-key", "fictional-dispatch"),
                   ("anthropic-version", _VERSION), ("content-type", "application/json"))
    else:
        headers = (("authorization", "Bearer fictional-dispatch"),
                   ("content-type", "application/json"))
    return PreparedRequest(request_id, attempt_id, capture_id, manifest, physical_port,
                           physical_tls, json.dumps(body).encode("utf-8"), headers)


def call_prepared_fictional(request, *, flight, on_progress):
    """Connected coordinator entry; the client requires its concrete owner."""
    if type(request) is not PreparedRequest:
        raise ValueError("Prepared request is unavailable.")
    request.__post_init__()
    settings = request.manifest.scope.settings
    adapter = ANTHROPIC if settings.wire == "anthropic" else OPENAI_COMPAT
    raw = stream_call(host="127.0.0.1", port=request.physical_port,
        path=settings.path, headers=dict(request.headers), body=None,
        on_progress=on_progress, first_progress_seconds=settings.first_progress_seconds,
        hard_timeout_seconds=settings.hard_timeout_seconds, adapter=adapter,
        tls=request.physical_tls, dispatch_flight=flight, prepared_request=request)
    return _result(raw, settings.wire)
