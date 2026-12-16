"""The AI model-spend ceiling (D5 piece 1, slate I).

**The ledger already exists.** `spine.ai_runs` (0004) records `tokens_in`
and `tokens_out` per run with a `created_at`, and it is immutable-at-rest
(0007 R4, `ai_runs_insert_only` ENABLE ALWAYS). So the month's spend is a
SUM over that immutable record — there is nothing new to store and nothing
that can drift. This module only READS it, prices it by the seeded rates on
the `ai_spend_ceiling` policy row (0080), and answers one question: has
this tenant's calendar-month spend reached the ratified ceiling?

**AND SINCE 0117 THE SUM INCLUDES THE STORM (H5, the founder's one-meter
ruling).** ~~"an abstained run records no tokens"~~ — that sentence made
this meter blind to every call the runner or client TERMINATED: the vendor
billed the input and everything generated up to the cut, and the ledger
priced it $0.00 — an undercount in exactly the storm hours a ceiling
exists for (measured: the-62 fire2, 15 of 17 rows NULL mid-reasoning). A
terminated call now seals best-available tokens — vendor-actual where a
usage frame arrived, an input+received-output estimate where cut — with
`tokens_estimated = true` on the row, so the SUM below prices them with no
change of its own. "Estimated" is a truth an auditor can filter;
NULL-priced-as-$0 was a lie. The named residual: server-side reasoning a
cut call generated unseen stays an under-count (0117's header).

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

**ROUTED RUNS ARE PRICED BY THEIR RATIFIED ROW (D-094, 0105).** Since the
mind is routed by ratified rows, `ai_runs.provider` names the vendor a run
was dispatched to, and `_priced_spend` prices such a run by the
FOUNDER_RATIFIED `ai_model_prices` row for its `(provider, model_id)` when
one exists — the 0080 global pair keeps pricing history (NULL provider) and
any routed pair his number has not reached. His cached-input rate is seated
on the row and applied NOWHERE until the wire reports cached tokens
(`_priced_spend` carries the rule and the measurement).

**THE TWO PER-MTok RATES ARE MEASUREMENT WITH A SOURCE, NOT A
RATIFICATION — founder ruling P-8, `A40-PROMPT-RAT 2026-08-15`.**
`usd_per_mtok_in = 3.0` / `usd_per_mtok_out = 15.0`, seeded on the
`ai_spend_ceiling` row (0080) and read at `_ceiling` below. **Their source
is the vendor's published price list**, cross-checked by the router
research (K3 lists $3.00/$15.00 — numerically identical). A price is not a
values call the way the $200 appetite was: it is a number someone
publishes, so it is seated with its source and moves when the vendor's
does. The $200 ceiling and the `spend_ceiling` cause word ARE his (card 7,
2026-08-08); these two are not, and the row's `ratified_by` says so in the
same words.

**AND A RATE CHANGE RIDES A POLICY-VERSION BUMP — his, in the same
ruling:** *"the ledger prices historical tokens, and a silently re-priced
month is a budget that rewrote its own past."* Read `_priced_spend` and
see why it is not a bookkeeping preference: the sum is over the whole
calendar month of `ai_runs`, so a rate edited on the 20th re-prices the
first nineteen days **retroactively**, in a table that is immutable at
rest, and the ceiling that stopped (or did not stop) a pass last week is
recomputed against a number that did not exist then.

**THE MECHANISM IS ALREADY IN THE SCHEMA, MEASURED RATHER THAN REBUILT.**
`spine.send_policy_bump` (0068, `ENABLE ALWAYS`) sets
`NEW.version := OLD.version + 1` on EVERY update of `spine.send_policy` —
so an UPDATE cannot re-price without moving the version even if the writer
forgets. His ruling is therefore a law the schema already keeps, and what
was missing was that nothing said so and nothing held the pair. `test_spend`
now pins the rates AND the version together and drives the bump. **The one
escape, FLAGGED not built:** the trigger fires on UPDATE, so a DELETE +
re-INSERT would reset the row to version 1 with new rates. `send_policy`
has no insert-only covenant (unlike `spine.releases`), and adding one is a
schema act with its own door.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
import math
import re

#: Strict ASCII decimal grammar (no whitespace, underscores, NaN/Infinity).
_STRICT_DECIMAL_RE = re.compile(
    r"^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?$"
)


def _require_non_negative_finite_decimal(name: str, value: object) -> Decimal:
    """Require an exact finite non-negative `Decimal` (accepting exact
    `Decimal`, exact `int`, or strict ASCII decimal `str` from JSONB `->>`).

    Rejects `bool`, `float`, subclasses of `Decimal`/`int`/`str`, negative
    values, `NaN`, `sNaN`, `Infinity`, `-Infinity`, and malformed strings so
    neither IEEE-754 rounding undercount nor `0 * inf = NaN` can fail open.
    """
    t = type(value)
    if t is Decimal:
        dec = value
    elif t is int:
        dec = Decimal(value)
    elif t is str:
        if _STRICT_DECIMAL_RE.fullmatch(value) is None:
            raise ValueError(
                f"{name} must be a finite non-negative decimal, got {value!r}"
            )
        try:
            dec = Decimal(value)
        except InvalidOperation:
            raise ValueError(
                f"{name} must be a finite non-negative decimal, got {value!r}"
            ) from None
    else:
        raise ValueError(
            f"{name} must be a finite non-negative decimal, got {value!r}"
        )
    if not dec.is_finite() or dec < 0:
        raise ValueError(
            f"{name} must be a finite non-negative decimal, got {value!r}"
        )
    return Decimal(0) if dec == 0 else dec


def _month_window(now: datetime) -> tuple[datetime, datetime]:
    """[first-of-this-month 00:00Z, first-of-next-month 00:00Z) in UTC.

    Computed in Python so the month boundary is ONE explicit place a reviewer
    can see — not a `date_trunc` buried in SQL whose result would silently
    follow the database session's timezone.

    Enforces exact `type(now) is datetime`, reads `utcoffset()` exactly ONCE,
    verifies `type(offset) is timedelta` and `abs(offset) < timedelta(hours=24)`,
    and normalizes directly to UTC via datetime arithmetic (never calling
    `astimezone()` twice, defeating `FlipTz` and `FalsyDatetime` bypasses).
    """
    if type(now) is not datetime:
        raise ValueError(
            f"spend month window needs an exact datetime, got {type(now).__name__}"
        )
    tz = now.tzinfo
    if tz is None:
        raise ValueError("spend month window needs a tz-aware `now`")
    offset = tz.utcoffset(now)
    if type(offset) is not timedelta or abs(offset) >= timedelta(hours=24):
        raise ValueError(
            f"spend month window needs a valid utcoffset within (-24h, +24h), got {offset!r}"
        )
    try:
        utc_now = datetime(
            now.year, now.month, now.day,
            now.hour, now.minute, now.second, now.microsecond,
            tzinfo=timezone.utc,
        ) - offset
    except OverflowError:
        raise ValueError("spend month window timestamp overflow") from None
    start = datetime(utc_now.year, utc_now.month, 1, tzinfo=timezone.utc)
    if start.month == 12:
        if start.year == 9999:
            raise ValueError("spend month window next-month year overflow")
        nxt = datetime(start.year + 1, 1, 1, tzinfo=timezone.utc)
    else:
        nxt = datetime(start.year, start.month + 1, 1, tzinfo=timezone.utc)
    return start, nxt


def _ceiling(conn) -> tuple[Decimal, Decimal, Decimal] | None:
    """The ratified ceiling and its seeded price basis, as exact finite
    non-negative `Decimal`s `(usd_month, usd_per_mtok_in, usd_per_mtok_out)`
    — or `None` when no `ai_spend_ceiling` row exists."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT value->>'usd_month', value->>'usd_per_mtok_in', "
            "value->>'usd_per_mtok_out' FROM spine.send_policy "
            "WHERE policy_key = 'ai_spend_ceiling'")
        row = cur.fetchone()
    if row is None:
        return None
    return (
        _require_non_negative_finite_decimal("usd_month", row[0]),
        _require_non_negative_finite_decimal("usd_per_mtok_in", row[1]),
        _require_non_negative_finite_decimal("usd_per_mtok_out", row[2]),
    )


def _priced_spend(conn, tenant_id: str, start: datetime, nxt: datetime,
                  rate_in: Decimal, rate_out: Decimal) -> Decimal:
    """`tenant_id`'s spend in `[start, nxt)`, priced PER ROW (D-094, 0105) in
    exact PostgreSQL `numeric` and returned as an exact finite `Decimal`:
    a run whose `provider` is set and whose `(provider, model_id)` carries a
    FOUNDER_RATIFIED `ai_model_prices` row (latest `ratified_at` wins, id as
    the tiebreak) is priced by THAT row; every other row — history's NULL
    provider, a pre-router run, a routed pair the founder has not priced —
    keeps the 0080 global pair this function is handed. Money is never
    zeroed by the absence of his number.

    **HIS PRICING RULE, BINDING (THE HANDOFF, 2026-08-20):** *"until the
    wire reports cached tokens, price every input token at the uncached
    rate — the breaker never undercounts."* So the SELECT below reads
    `usd_per_mtok_in` and DELIBERATELY NOT `usd_per_mtok_cached_in` — the
    cached rate is seated on the row and applied nowhere, because the wire
    does not report cached tokens today (measured: `provider._assemble` /
    `_assemble_openai` read `input_tokens`/`prompt_tokens` only, and
    `ai_runs` carries no cached count column). The day the wire reports
    them, the count gets its own sealed column FIRST; this sum changes only
    after that.

    The tenant is filtered EXPLICITLY, not left to RLS alone: a
    budget total must be right no matter who reads it, and a superuser or
    a BYPASSRLS role (a platform-admin console, a migration) silently
    reads EVERY tenant's rows through `ai_runs`' FORCE'd policy — a
    cross-tenant sum that would gate the wrong campus. RLS stays a second
    fence under `spine_app`; this filter is the first. `coalesce(...,0)`
    turns 'no rows' and 'all-NULL tokens' into `0`, never NULL.
    ~~"(an abstained run records no tokens)"~~ — RETIRED 2026-08-27 (H5):
    a TERMINATED run now records best-available tokens with
    `tokens_estimated = true` (0117), so the storm is priced; a NULL here
    is only the never-dispatched/skipped class the ceiling truly owes
    nothing for."""
    dec_in = _require_non_negative_finite_decimal("rate_in", rate_in)
    dec_out = _require_non_negative_finite_decimal("rate_out", rate_out)
    with conn.cursor() as cur:
        cur.execute(
            "SELECT coalesce(sum("
            "         coalesce(a.tokens_in, 0)::numeric"
            "           * coalesce(p.usd_per_mtok_in, %s::numeric)"
            "       + coalesce(a.tokens_out, 0)::numeric"
            "           * coalesce(p.usd_per_mtok_out, %s::numeric)"
            "       ) * 0.000001::numeric, 0::numeric) "
            "FROM spine.ai_runs a "
            "LEFT JOIN LATERAL ("
            "  SELECT usd_per_mtok_in, usd_per_mtok_out "
            "  FROM spine.ai_model_prices "
            "  WHERE authority = 'FOUNDER_RATIFIED' "
            "    AND a.provider IS NOT NULL "
            "    AND provider = a.provider AND model_id = a.model_id "
            "  ORDER BY ratified_at DESC, price_id DESC LIMIT 1"
            ") p ON true "
            "WHERE a.tenant_id = %s "
            "  AND a.created_at >= %s AND a.created_at < %s",
            (dec_in, dec_out, tenant_id, start, nxt))
        (usd,) = cur.fetchone()
    return _require_non_negative_finite_decimal("spend", usd)


def spend_this_month_usd(conn, *, tenant_id: str,
                         now: datetime | None = None) -> float:
    """`tenant_id`'s model spend for `now`'s calendar month, in USD.
    Returns `0.0` when no ceiling row exists (no price basis to value the
    tokens against). Public so the operator console can SHOW the figure,
    not only gate on it."""
    effective_now = datetime.now(timezone.utc) if now is None else now
    start, nxt = _month_window(effective_now)
    ceiling = _ceiling(conn)
    if ceiling is None:
        return 0.0
    _, rate_in, rate_out = ceiling
    spent = _priced_spend(conn, tenant_id, start, nxt, rate_in, rate_out)
    out = float(spent)
    if not math.isfinite(out):
        raise ValueError(f"spend_this_month_usd overflowed float: {spent!r}")
    return out


def spend_ceiling_reached(conn, *, tenant_id: str,
                          now: datetime | None = None) -> bool:
    """True iff `tenant_id`'s month-to-date spend is AT OR ABOVE the
    ratified ceiling. `>=` makes the ceiling a wall — a pass that would
    land exactly on it does not run. No ceiling row → `False` (nothing to
    enforce)."""
    effective_now = datetime.now(timezone.utc) if now is None else now
    start, nxt = _month_window(effective_now)
    ceiling = _ceiling(conn)
    if ceiling is None:
        return False
    usd_month, rate_in, rate_out = ceiling
    return _priced_spend(conn, tenant_id, start, nxt,
                         rate_in, rate_out) >= usd_month
