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
per-(provider,model) prices are founder-RATIFIED ROWS — `ai_model_routing`
/ `ai_model_prices`, SEATED by migration 0105 (D-094 `371f506`,
2026-08-20) and READ by `route_in_force` / `price_in_force` below; §5.1
budgets stay in pipeline.py under their LAW-QUOTED labels; API keys stay
in the environment, one var per provider, never logged, never a row.

**THE ROWS EXIST NOW, AND THE READERS ARE THE RULING'S TEETH:** a route is
in force only when FOUNDER_RATIFIED (a SEED is named as awaiting
ratification and refused for dispatch); a ratified row whose provider is
not a `PROVIDERS` key is refused — a row cannot widen the allowlist; an
unpriced pair is refused. The mind stays unconfigured, by name, until both
rows are his.

Fallback DISPATCH is still NOT here: the lock-in ruled fallback fires at
ADMIT time only (never retry-after-timeout — budget stacking is a
measured harm), and admit-time needs `health_for(provider)`, which rides
the health-generalization slice. `rank > 0` rows are the fallback chain's
SHAPE and are ignored by `route_in_force` today; a `dispatching_call(conn,
step, …)` over one `build_call` per row is a later arc (one row today)
and is deliberately NOT stubbed here. This module builds ONE provider's
call and reads ONE route in force.
"""
from __future__ import annotations

from decimal import Decimal
import math
import os
from collections import namedtuple
from typing import Callable

from packages.spine.understand.client import _require_positive_int
from packages.spine.understand.provider import (
    _require_bool,
    _require_exact_timeout,
    _require_optional_reasoning_effort,
    _require_port,
    _require_visible_single_line_str,
    make_anthropic_call,
    make_openai_compat_call,
)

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
    # Fireworks: RE-ENTERED 2026-08-20 by this reviewed diff, as the 2026-08-19
    # quarantine's own comment required. The founder's key was minted by his own
    # hand at 02:30 IST under E9.3 v1.22's RECORDED act (vault 33822c0; t3-trail
    # cliff-6 row; D-093 as superseded 2026-08-20; key id key_6gYkM9Cvo, last
    # four 9CHG, vendor ceiling $200/mo). T0/sandbox under the reachability
    # boundary — owes the full control before any real person is reachable.
    "fireworks": ProviderSpec(
        "api.fireworks.ai", 443, "/inference/v1/chat/completions",
        "openai_compat", "FIREWORKS_API_KEY"),
}

#: The route in force for a step — the ratified row's three wire facts.
Route = namedtuple("Route", "provider model_id model_version")


class NoRatifiedRoute(LookupError):
    """No FOUNDER_RATIFIED route covers the step. The message names the
    step and, when a SEED row stands for it, that row as AWAITING
    RATIFICATION — so an operator learns which act is owed."""


class UnknownProvider(ValueError):
    """A ratified route names a provider that is not a `PROVIDERS` key.
    The allowlist is code; a row cannot widen it. LOUD, never a gap."""


class UnpricedPair(LookupError):
    """No FOUNDER_RATIFIED price covers `(provider, model_id)`."""


def route_in_force(conn, step: str | None) -> Route:
    """The FOUNDER_RATIFIED route for `step`: an exact-step row beats the
    NULL wildcard, `rank 0` only, latest `ratified_at` wins (0039's "in
    force = most recently ratified", id as the tiebreak). `step=None` asks
    for the wildcard itself.

    Raises `NoRatifiedRoute` when nothing is ratified — naming the SEED row
    that awaits ratification if one stands — and `UnknownProvider` when
    the ratified row's provider is not in the allowlist above.
    """
    if step is not None:
        step = _require_visible_single_line_str("step", step)
    where = ("WHERE authority = %s AND rank = 0 "
             "AND (step = %s OR step IS NULL) "
             "ORDER BY (step IS NULL), ratified_at DESC, routing_id DESC "
             "LIMIT 1")
    with conn.cursor() as cur:
        cur.execute("SELECT provider, model_id, model_version "
                    "FROM spine.ai_model_routing " + where,
                    ("FOUNDER_RATIFIED", step))
        row = cur.fetchone()
        if row is None:
            cur.execute("SELECT routing_id, provider, model_id, ratified_at "
                        "FROM spine.ai_model_routing " + where,
                        ("SEED", step))
            seed = cur.fetchone()
            which = "every step (the wildcard)" if step is None else step
            seeded = (f"; a SEED row stands for it — routing_id {seed[0]}, "
                      f"{seed[1]} {seed[2]}, seeded {seed[3]} — AWAITING "
                      "RATIFICATION by the founder" if seed else
                      "; no SEED row stands for it either")
            raise NoRatifiedRoute(
                f"no FOUNDER_RATIFIED route is in force for {which}{seeded}")
    route = Route(*row)
    if type(route.provider) is not str or route.provider not in PROVIDERS:
        raise UnknownProvider(
            f"the ratified route for {step or 'the wildcard'} names provider "
            f"{route.provider!r}, which is not in the egress allowlist — the "
            "allowlist is code, and a row cannot widen it")
    _require_visible_single_line_str("model_id", route.model_id)
    _require_visible_single_line_str("model_version", route.model_version)
    return route


def _require_non_negative_finite_price(
    name: str, value, *, provider: str, model_id: str
) -> float:
    if type(value) not in (int, float, Decimal):
        raise ValueError(
            f"ratified price {name} for ({provider!r}, {model_id!r}) must be "
            f"a finite non-negative number, got {value!r}"
        )
    if isinstance(value, Decimal):
        if not value.is_finite() or value < 0:
            raise ValueError(
                f"ratified price {name} for ({provider!r}, {model_id!r}) must "
                f"be a finite non-negative number, got {value!r}"
            )
    try:
        num = float(value)
    except (OverflowError, ValueError):
        raise ValueError(
            f"ratified price {name} for ({provider!r}, {model_id!r}) must be "
            f"a finite non-negative number, got {value!r}"
        ) from None
    if not math.isfinite(num) or num < 0:
        raise ValueError(
            f"ratified price {name} for ({provider!r}, {model_id!r}) must be "
            f"a finite non-negative number, got {value!r}"
        )
    return 0.0 if num == 0.0 else num


def price_in_force(conn, provider: str,
                   model_id: str) -> tuple[float, float, float]:
    """`(usd_per_mtok_in, usd_per_mtok_cached_in, usd_per_mtok_out)` — the
    FOUNDER_RATIFIED price for the pair, latest `ratified_at` wins (id as
    the tiebreak). Raises `UnpricedPair` otherwise: a SEED is not a price,
    and the global 0080 pair is NOT consulted here — that fallback belongs
    to the ledger's read of HISTORY (`spend.py`), never to the decision to
    dispatch.

    **HIS PRICING RULE RIDES THE CACHED RATE (THE HANDOFF, 2026-08-20):**
    *"until the wire reports cached tokens, price every input token at the
    uncached rate — the breaker never undercounts."* The wire does not
    report them today (measured: `provider._assemble`/`_assemble_openai`
    read `input_tokens`/`prompt_tokens` only, and `ai_runs` carries no
    cached count), so the cached rate is SEATED here and applied nowhere —
    it waits for the wire's report and the column that seals it."""
    provider = _require_visible_single_line_str("provider", provider)
    model_id = _require_visible_single_line_str("model_id", model_id)
    with conn.cursor() as cur:
        cur.execute("SELECT usd_per_mtok_in, usd_per_mtok_cached_in, "
                    "usd_per_mtok_out "
                    "FROM spine.ai_model_prices "
                    "WHERE authority = 'FOUNDER_RATIFIED' "
                    "AND provider = %s AND model_id = %s "
                    "ORDER BY ratified_at DESC, price_id DESC LIMIT 1",
                    (provider, model_id))
        row = cur.fetchone()
    if row is None:
        raise UnpricedPair(
            f"no FOUNDER_RATIFIED price is in force for ({provider!r}, "
            f"{model_id!r}) — his number is awaited, never invented")
    usd_in, usd_cached_in, usd_out = row
    return (
        _require_non_negative_finite_price(
            "usd_per_mtok_in", usd_in, provider=provider, model_id=model_id
        ),
        _require_non_negative_finite_price(
            "usd_per_mtok_cached_in", usd_cached_in,
            provider=provider, model_id=model_id
        ),
        _require_non_negative_finite_price(
            "usd_per_mtok_out", usd_out, provider=provider, model_id=model_id
        ),
    )


def build_call(*, provider: str, model: str, first_progress_seconds: float,
               hard_timeout_seconds: float, max_tokens: int,
               host: str | None = None, port: int | None = None,
               tls: bool = True,
               reasoning_effort: str | None = None) -> Callable:
    """Build the pipeline's `call` for one registered provider.

    The key is read from the provider's OWN env var at build time and
    handed straight to the factory — never logged, never stored; a
    missing key hits the factories' no-key refusal (a live call the
    founder has not funded is not constructible). `host`/`port`/`tls`
    overrides exist so every witness points at a local fake — the
    REGISTRY hosts stay the only real egress destinations.
    """
    if type(provider) is not str or provider not in PROVIDERS:
        raise ValueError(
            f"unknown provider {provider!r} — the egress allowlist is "
            "code, and this name is not in it")
    spec = PROVIDERS[provider]
    model = _require_visible_single_line_str("model", model)
    if host is not None and (
        type(host) is not str or host not in ("127.0.0.1", "localhost")
    ):
        raise ValueError(
            "build_call's host override is FOR WITNESSES ONLY (loopback) — "
            "the registry is the egress allowlist, and a non-loopback "
            "override would carry this provider's key off it")
    resolved_port = spec.port if port is None else _require_port(port)
    tls = _require_bool("tls", tls)
    reasoning_effort = _require_optional_reasoning_effort(reasoning_effort)
    first_progress_seconds = _require_exact_timeout(
        "first_progress_seconds", first_progress_seconds
    )
    hard_timeout_seconds = _require_exact_timeout(
        "hard_timeout_seconds", hard_timeout_seconds
    )
    max_tokens = _require_positive_int("max_tokens", max_tokens)
    # .strip(): a trailing newline in an env var otherwise reaches the
    # stdlib header check, which raises with THE KEY VERBATIM in the
    # exception string — and the likelier failure is a silent 401.
    raw_key = os.environ.get(spec.key_env, "")
    if type(raw_key) is not str:
        raise ValueError(f"{spec.key_env} must be a str")
    api_key = raw_key.strip()
    kw = dict(model=model, api_key=api_key,
              first_progress_seconds=first_progress_seconds,
              hard_timeout_seconds=hard_timeout_seconds,
              host=host if host is not None else spec.host,
              port=resolved_port, tls=tls)
    if spec.wire == "anthropic":
        # the reasoning control is OpenAI-compat-only today; Anthropic's
        # thinking surface is a different ruled param and is not taken.
        return make_anthropic_call(max_tokens=max_tokens, **kw)
    return make_openai_compat_call(max_completion_tokens=max_tokens,
                                   path=spec.path,
                                   reasoning_effort=reasoning_effort, **kw)
