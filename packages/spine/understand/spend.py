"""The AI model-spend ceiling (D5 piece 1, slate I).

**The ledger already exists.** `spine.ai_runs` (0004) records `tokens_in`
and `tokens_out` per run with a `created_at`, and it is immutable-at-rest
(0007 R4, `ai_runs_insert_only` ENABLE ALWAYS). So the month's spend is a
SUM over that immutable record — there is nothing new to store and nothing
that can drift. This module only READS it, prices it by the seeded rates on
the `ai_spend_ceiling` policy row (0080), and answers one question: has
this tenant's calendar-month spend reached the ratified ceiling?

**The breaker trips to an ABSTAIN, never a silent stop.** `_run_pass` asks
`spend_ceiling_reached` BEFORE any model call; over the ceiling, the whole
pass abstains in front of a named human (route → `triage_review`), exactly
the shape the provider-health breaker already uses. A budget is a wall a
person is told about, not a switch that quietly goes dark.

**No ceiling row → no ceiling.** An unratified ceiling must NEVER read as
`$0` and silently gate every pass. A missing row means "no one has set a
budget", and the answer to `spend_ceiling_reached` is then `False` — the
absence of a rule is not a rule that refuses everything.

**The billing month is UTC.** The window is the UTC calendar month; a
provider's spend is a provider-clock fact, distinct from the tenant-local
timezone (0075) that governs a person-facing concern like quiet hours.
"""

from __future__ import annotations

from datetime import datetime, timezone


def _month_window(now: datetime) -> tuple[datetime, datetime]:
    """[first-of-this-month 00:00, first-of-next-month 00:00) in `now`'s
    own tz. Computed in Python so the month boundary is ONE explicit
    place a reviewer can see — not a `date_trunc` buried in SQL whose
    result would silently follow the database session's timezone."""
    # `now` must be tz-aware, or the bounds compare naive against a
    # `timestamptz` column and silently mis-bucket a run at the month
    # boundary. Every caller passes UTC (the public readers default to
    # `datetime.now(timezone.utc)`); a naive `now` is a caller bug, so
    # fail loud rather than miscount a budget.
    assert now.tzinfo is not None, "spend month window needs a tz-aware `now`"
    start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    if start.month == 12:
        nxt = start.replace(year=start.year + 1, month=1)
    else:
        nxt = start.replace(month=start.month + 1)
    return start, nxt


def _ceiling(conn) -> tuple[float, float, float] | None:
    """The ratified ceiling and its seeded price basis, as
    `(usd_month, usd_per_mtok_in, usd_per_mtok_out)` — or `None` when no
    `ai_spend_ceiling` row exists. The `send_policy_value_is_typed`
    constraint (0080) has already guaranteed all three keys are present
    and numeric on any row that exists, so the cast is total."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT value->>'usd_month', value->>'usd_per_mtok_in', "
            "value->>'usd_per_mtok_out' FROM spine.send_policy "
            "WHERE policy_key = 'ai_spend_ceiling'")
        row = cur.fetchone()
    if row is None:
        return None
    return (float(row[0]), float(row[1]), float(row[2]))


def _priced_spend(conn, tenant_id: str, start: datetime, nxt: datetime,
                  rate_in: float, rate_out: float) -> float:
    """`tenant_id`'s spend in `[start, nxt)`, priced by the per-MTok
    rates. The tenant is filtered EXPLICITLY, not left to RLS alone: a
    budget total must be right no matter who reads it, and a superuser or
    a BYPASSRLS role (a platform-admin console, a migration) silently
    reads EVERY tenant's rows through `ai_runs`' FORCE'd policy — a
    cross-tenant sum that would gate the wrong campus. RLS stays a second
    fence under `spine_app`; this filter is the first. `coalesce(...,0)`
    turns 'no rows' and 'all-NULL tokens' (an abstained run records no
    tokens) into `0`, never NULL."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT coalesce(sum(tokens_in), 0), "
            "       coalesce(sum(tokens_out), 0) "
            "FROM spine.ai_runs "
            "WHERE tenant_id = %s "
            "  AND created_at >= %s AND created_at < %s",
            (tenant_id, start, nxt))
        toks_in, toks_out = cur.fetchone()
    return toks_in / 1_000_000 * rate_in + toks_out / 1_000_000 * rate_out


def spend_this_month_usd(conn, *, tenant_id: str,
                         now: datetime | None = None) -> float:
    """`tenant_id`'s model spend for `now`'s calendar month, in USD.
    Returns `0.0` when no ceiling row exists (no price basis to value the
    tokens against). Public so the operator console can SHOW the figure,
    not only gate on it."""
    ceiling = _ceiling(conn)
    if ceiling is None:
        return 0.0
    _, rate_in, rate_out = ceiling
    start, nxt = _month_window(now or datetime.now(timezone.utc))
    return _priced_spend(conn, tenant_id, start, nxt, rate_in, rate_out)


def spend_ceiling_reached(conn, *, tenant_id: str,
                          now: datetime | None = None) -> bool:
    """True iff `tenant_id`'s month-to-date spend is AT OR ABOVE the
    ratified ceiling. `>=` makes the ceiling a wall — a pass that would
    land exactly on it does not run. No ceiling row → `False` (nothing to
    enforce)."""
    ceiling = _ceiling(conn)
    if ceiling is None:
        return False
    usd_month, rate_in, rate_out = ceiling
    start, nxt = _month_window(now or datetime.now(timezone.utc))
    return _priced_spend(conn, tenant_id, start, nxt,
                         rate_in, rate_out) >= usd_month
