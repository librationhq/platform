"""The model router's registry + call-builder (card-6's locked architecture).

**THE PROVIDERS TABLE IS CODE ON PURPOSE — IT IS THE EGRESS ALLOWLIST.**
R2's finding, adopted at the lock-in: as a database row, one UPDATE could
redirect member-derived prompts to an arbitrary host while every pii
guard stayed green — law 9 (member content never transits third parties)
one SQL statement from broken. As a module constant the set of hosts
this process can POST member-derived content to is fixed at review time
and visible in a diff. A hostname and a protocol adapter are protocol
facts, not ratifiable values — the culture line (0076): the mechanism is
law, the number is his.

WHAT DOES NOT LIVE HERE, by the same ruling: per-step model choice and
per-(provider,model) prices are founder-RATIFIED ROWS (`ai_model_routing`
/ `ai_model_prices`, the registry-rows slice); §5.1 budgets stay in
pipeline.py under their LAW-QUOTED labels; API keys stay in the
environment, one var per provider, never logged, never a row.

Fallback is NOT here yet either: the lock-in ruled fallback fires at
ADMIT time only (never retry-after-timeout — budget stacking is a
measured harm), and admit-time needs `health_for(provider)`, which rides
the health-generalization slice. This module builds ONE provider's call;
the chooser above it arrives with the rows.
"""
from __future__ import annotations

import os
from collections import namedtuple
from typing import Callable

from packages.spine.understand.provider import (make_anthropic_call,
                                                make_openai_compat_call)

#: host · port · path · wire protocol · the ENV VAR the key lives in.
#: `wire` picks the factory (and with it the adapter + auth header
#: shape); adding a row is adding an egress destination — a reviewed act.
ProviderSpec = namedtuple("ProviderSpec", "host port path wire key_env")

PROVIDERS: dict[str, ProviderSpec] = {
    "anthropic": ProviderSpec(
        "api.anthropic.com", 443, "/v1/messages",
        "anthropic", "ANTHROPIC_API_KEY"),
    # Moonshot first-party: T0-fictional probes + registry fallback ONLY
    # (card 6: nothing real ever touches it without a written agreement —
    # it trains on inputs by default; the covenant note rides the row).
    "moonshot": ProviderSpec(
        "api.moonshot.ai", 443, "/v1/chat/completions",
        "openai_compat", "MOONSHOT_API_KEY"),
    # Fireworks: QUARANTINED 2026-08-19 (MX-04, the second office's P0 +
    # the founder's repair-sitting ruling). The mint carried no E9.3
    # ceremony, so the capability is removed from the egress allowlist
    # entirely — "disarmed by an absent env var" is not quarantine. The
    # route re-enters only with the ceremonial re-mint (named human
    # witness at the act, both offices attesting, sealed).
}


def build_call(*, provider: str, model: str, first_progress_seconds: float,
               hard_timeout_seconds: float, max_tokens: int,
               host: str | None = None, port: int | None = None,
               tls: bool = True) -> Callable:
    """Build the pipeline's `call` for one registered provider.

    The key is read from the provider's OWN env var at build time and
    handed straight to the factory — never logged, never stored; a
    missing key hits the factories' no-key refusal (a live call the
    founder has not funded is not constructible). `host`/`port`/`tls`
    overrides exist so every witness points at a local fake — the
    REGISTRY hosts stay the only real egress destinations.
    """
    try:
        spec = PROVIDERS[provider]
    except KeyError:
        raise ValueError(
            f"unknown provider {provider!r} — the egress allowlist is "
            "code, and this name is not in it") from None
    if host is not None and host not in ("127.0.0.1", "localhost"):
        raise ValueError(
            "build_call's host override is FOR WITNESSES ONLY (loopback) — "
            "the registry is the egress allowlist, and a non-loopback "
            "override would carry this provider's key off it")
    # .strip(): a trailing newline in an env var otherwise reaches the
    # stdlib header check, which raises with THE KEY VERBATIM in the
    # exception string — and the likelier failure is a silent 401.
    api_key = os.environ.get(spec.key_env, "").strip()
    kw = dict(model=model, api_key=api_key,
              first_progress_seconds=first_progress_seconds,
              hard_timeout_seconds=hard_timeout_seconds,
              host=host if host is not None else spec.host,
              port=port if port is not None else spec.port, tls=tls)
    if spec.wire == "anthropic":
        return make_anthropic_call(max_tokens=max_tokens, **kw)
    return make_openai_compat_call(max_completion_tokens=max_tokens,
                                   path=spec.path, **kw)
