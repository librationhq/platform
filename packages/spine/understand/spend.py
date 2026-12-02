"""The AI model-spend ceiling (D5 piece 1, slate I).

**The ledger and its shared rollup.** `spine.ai_runs` (0004) records
`tokens_in` and `tokens_out` per run with a `created_at`, is FORCE-RLS'd by
campus, and is immutable-at-rest (0007 R4, `ai_runs_insert_only` ENABLE
ALWAYS). Because the shipped `spine_app` runtime role (0116) is NOSUPERUSER
NOBYPASSRLS, migration `0153` maintains `spine.ai_monthly_usage`, a
tenant-free global UTC-month token rollup updated atomically inside the
`spine.ai_runs` INSERT trigger. This module reads the caller's campus
subtotal from `spine.ai_runs`, evaluates the shared UTC calendar-month
ceiling against `spine.ai_monthly_usage` using the seeded rates on
`ai_spend_ceiling` (0080) and `ai_model_prices` (0105), and answers one
question: has the shared UTC calendar-month model spend reached the ratified
ceiling?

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

from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import math


def _resolve_now(now: datetime | None) -> datetime:
    if now is None:
        return datetime.now(timezone.utc)
    return now


def _month_window(now: datetime) -> tuple[datetime, datetime]:
    """UTC calendar month as a half-open interval."""
    if not isinstance(now, datetime) or now.utcoffset() is None:
        raise ValueError("spend month window needs a timezone-aware datetime")
    start = now.astimezone(timezone.utc).replace(
        day=1, hour=0, minute=0, second=0, microsecond=0)
    if start.month == 12:
        nxt = start.replace(year=start.year + 1, month=1)
    else:
        nxt = start.replace(month=start.month + 1)
    return start, nxt


def _parse_policy_decimal(raw: object, field: str) -> Decimal:
    if raw is None or isinstance(raw, bool):
        raise ValueError(f"ai_spend_ceiling.{field} must be finite and non-negative")
    try:
        value = Decimal(str(raw))
    except (InvalidOperation, ValueError, TypeError) as exc:
        raise ValueError(f"ai_spend_ceiling.{field} must be finite and non-negative") from exc
    if not value.is_finite() or value < 0:
        raise ValueError("ai_spend_ceiling policy values must be finite and non-negative")
    return value


def _ceiling_decimals(conn) -> tuple[Decimal, Decimal, Decimal] | None:
    """The ratified ceiling and its seeded price basis, as exact Decimals
    `(usd_month, usd_per_mtok_in, usd_per_mtok_out)` — or `None` when no
    `ai_spend_ceiling` row exists. The `send_policy_value_is_typed`
    constraint (0080) guarantees all three keys are present and numeric on
    any row that exists; parsing with Decimal avoids IEEE-754 boundary drift."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT value->>'usd_month', value->>'usd_per_mtok_in', "
            "value->>'usd_per_mtok_out' FROM spine.send_policy "
            "WHERE policy_key = 'ai_spend_ceiling'")
        row = cur.fetchone()
    if row is None:
        return None
    return (
        _parse_policy_decimal(row[0], "usd_month"),
        _parse_policy_decimal(row[1], "usd_per_mtok_in"),
        _parse_policy_decimal(row[2], "usd_per_mtok_out"),
    )


def _ceiling(conn) -> tuple[float, float, float] | None:
    """Float-typed view of `_ceiling_decimals` kept for `corpus_harness`."""
    values = _ceiling_decimals(conn)
    if values is None:
        return None
    out = (float(values[0]), float(values[1]), float(values[2]))
    if not all(math.isfinite(v) for v in out):
        raise ValueError("ai_spend_ceiling policy values must be finite and non-negative")
    return out


_PRICED_RUNS = """SELECT
        coalesce(a.tokens_in, 0) / 1e6 * coalesce(p.usd_per_mtok_in, %s::numeric)
      + coalesce(a.tokens_out, 0) / 1e6 * coalesce(p.usd_per_mtok_out, %s::numeric) AS usd
    FROM spine.ai_runs a
    LEFT JOIN LATERAL (
        SELECT usd_per_mtok_in, usd_per_mtok_out
        FROM spine.ai_model_prices
        WHERE authority = 'FOUNDER_RATIFIED' AND a.provider IS NOT NULL
          AND provider = a.provider AND model_id = a.model_id
        ORDER BY ratified_at DESC, price_id DESC LIMIT 1
    ) p ON true
    WHERE a.created_at >= %s AND a.created_at < %s AND a.tenant_id = %s"""


_SHARED_PRICED_USAGE = """SELECT
        coalesce(u.tokens_in, 0) / 1e6 * coalesce(p.usd_per_mtok_in, %s::numeric)
      + coalesce(u.tokens_out, 0) / 1e6 * coalesce(p.usd_per_mtok_out, %s::numeric) AS usd
    FROM spine.ai_monthly_usage u
    LEFT JOIN LATERAL (
        SELECT usd_per_mtok_in, usd_per_mtok_out
        FROM spine.ai_model_prices
        WHERE authority = 'FOUNDER_RATIFIED' AND u.provider IS NOT NULL
          AND provider = u.provider AND model_id = u.model_id
        ORDER BY ratified_at DESC, price_id DESC LIMIT 1
    ) p ON true
    WHERE u.utc_month = %s"""


class SpendScopeUnavailable(RuntimeError):
    """The connection's row-level scope cannot witness a platform ceiling."""


@dataclass(frozen=True)
class MonthSpend:
    amount_usd: float
    reached: bool | None


def _priced_spend(conn, tenant_id: str, start: datetime, nxt: datetime,
                  rate_in: Decimal | float, rate_out: Decimal | float) -> float:
    """`tenant_id`'s spend in `[start, nxt)`, priced PER ROW (D-094, 0105):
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

    This projection is tenant-scoped even on a role that can see all rows.
    The breaker uses the same price expression for the shared total.
    """
    with conn.cursor() as cur:
        cur.execute(
            "SELECT coalesce(sum(usd), 0) FROM (" + _PRICED_RUNS + ") priced",
            (rate_in, rate_out, start, nxt, tenant_id),
        )
        row = cur.fetchone()
    if not isinstance(row, (tuple, list)) or len(row) != 1:
        raise SpendScopeUnavailable("campus spend query returned a malformed row")
    raw_amount = row[0]
    if isinstance(raw_amount, bool):
        raise SpendScopeUnavailable("campus spend amount was not numeric")
    try:
        amount_usd = float(raw_amount)
    except (TypeError, ValueError) as exc:
        raise SpendScopeUnavailable("campus spend amount was not numeric") from exc
    if not math.isfinite(amount_usd):
        raise SpendScopeUnavailable("campus spend amount was not finite")
    return amount_usd


def month_spend(conn, *, tenant_id: str,
                now: datetime | None = None) -> MonthSpend | None:
    """Campus subtotal and shared U-pipeline breaker state from one read.

    Reads the caller's campus subtotal from RLS-scoped `spine.ai_runs` and
    evaluates the shared UTC-month ceiling boolean against the tenant-free
    global rollup `spine.ai_monthly_usage` (0153), so `spine_app`
    (NOSUPERUSER NOBYPASSRLS) can enforce the platform breaker without
    SECURITY DEFINER. HTTP surfaces return only the caller's campus subtotal
    and this boolean; at the DB layer, `spine_app` holds `SELECT` on
    `spine.ai_monthly_usage` (0116) and can subtract its own `ai_runs` rows.
    If RLS were ever enabled on `spine.ai_monthly_usage`, `reached` returns
    `None` so callers fail closed (`SpendScopeUnavailable`) rather than open.
    """
    start, end = _month_window(_resolve_now(now))
    utc_month = f"{start.year:04d}-{start.month:02d}"
    ceiling = _ceiling_decimals(conn)
    if ceiling is None:
        return None
    ceiling_usd, rate_in, rate_out = ceiling
    with conn.cursor() as cur:
        cur.execute(
            "SELECT "
            "(SELECT coalesce(sum(usd), 0) FROM (" + _PRICED_RUNS + ") campus), "
            "CASE WHEN pg_catalog.row_security_active('spine.ai_monthly_usage'::regclass) "
            "THEN NULL ELSE "
            "(SELECT coalesce(sum(usd), 0) >= %s::numeric FROM (" +
            _SHARED_PRICED_USAGE + ") shared) END",
            (rate_in, rate_out, start, end, tenant_id,
             ceiling_usd, rate_in, rate_out, utc_month),
        )
        row = cur.fetchone()
    if not isinstance(row, (tuple, list)) or len(row) != 2:
        raise SpendScopeUnavailable("shared model spend query returned a malformed row")
    amount, reached = row
    if isinstance(amount, bool):
        raise SpendScopeUnavailable("shared model spend amount was not numeric")
    try:
        amount_usd = float(amount)
    except (TypeError, ValueError) as exc:
        raise SpendScopeUnavailable("shared model spend amount was not numeric") from exc
    if not math.isfinite(amount_usd):
        raise SpendScopeUnavailable("shared model spend amount was not finite")
    if reached is not None and type(reached) is not bool:
        raise SpendScopeUnavailable("shared model spend state was not boolean")
    return MonthSpend(amount_usd, reached)


def spend_this_month_usd(conn, *, tenant_id: str,
                         now: datetime | None = None) -> float:
    """UTC month-to-date estimate for one campus, with zero when policy is absent."""
    start, end = _month_window(_resolve_now(now))
    ceiling = _ceiling_decimals(conn)
    if ceiling is None:
        return 0.0
    _, rate_in, rate_out = ceiling
    return _priced_spend(conn, tenant_id, start, end, rate_in, rate_out)


def spend_ceiling_reached(conn, *, tenant_id: str,
                          now: datetime | None = None) -> bool:
    """Whether the shared UTC month's recorded model spend has reached its limit."""
    reading = month_spend(conn, tenant_id=tenant_id, now=now)
    if reading is None:
        return False
    if reading.reached is None:
        raise SpendScopeUnavailable("shared model spend could not be read")
    return reading.reached
