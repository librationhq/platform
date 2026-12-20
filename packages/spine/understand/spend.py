"""The AI model-spend ceiling (D5 piece 1, slate I — per-campus Option B).

**The ledger already exists.** `spine.ai_runs` (0004) records `tokens_in`
and `tokens_out` per run with a `created_at`, is FORCE-RLS'd by campus, and
is immutable-at-rest (0007 R4, `ai_runs_insert_only` ENABLE ALWAYS). So the
month's spend is a SUM over that immutable record — there is nothing new to
store and nothing that can drift. Under the founder's Option B ruling
(2026-12-02, `#563`/`#1366`, preserving `0080:33-41`), the ceiling is **per
campus**: this module verifies the session's tenant context via
`assert_session_tenant`, reads that campus's UTC calendar-month rows from
`spine.ai_runs`, prices them by `ai_model_prices` (0105) and the seeded
rates on `ai_spend_ceiling` (0080), and answers one question: has this
campus's UTC calendar-month spend reached the ratified ceiling?

**Fail closed when session tenancy is missing or mismatched.** Under the
`spine_app` (`NOSUPERUSER NOBYPASSRLS`, created `NOLOGIN` in 0116 with login
granted at Gate A while `main` still connects via `SPINE_DATABASE_URL`) role,
`spine.ai_runs` is FORCE-RLS'd on `tenant_id = spine.current_tenant()`. Because
`coalesce(sum(usd), 0)` turns an empty RLS result into `$0`, an unset or
mismatched `app.tenant_id` would silently report unspent budget and never trip
the ceiling. Calling `assert_session_tenant(cur, tenant_id)` before reading
`spine.ai_runs` turns that silent zero into a loud refusal on every role.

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
was dispatched to, and `_priced_spend_decimal` prices such a run by the
FOUNDER_RATIFIED `ai_model_prices` row for its `(provider, model_id)` when
one exists — the 0080 global pair keeps pricing history (NULL provider) and
any routed pair his number has not reached. His cached-input rate is seated
on the row and applied NOWHERE until the wire reports cached tokens
(`_priced_spend_decimal` carries the rule and the measurement).

**THE TWO PER-MTok RATES ARE MEASUREMENT WITH A SOURCE, NOT A
RATIFICATION — founder ruling P-8, `A40-PROMPT-RAT 2026-08-15`.**
`usd_per_mtok_in = 3.0` / `usd_per_mtok_out = 15.0`, seeded on the
`ai_spend_ceiling` row (0080) and read at `_ceiling_decimals` below. **Their
source is the vendor's published price list**, cross-checked by the router
research (K3 lists $3.00/$15.00 — numerically identical). A price is not a
values call the way the $200 appetite was: it is a number someone
publishes, so it is seated with its source and moves when the vendor's
does. The $200 ceiling and the `spend_ceiling` cause word ARE his (card 7,
2026-08-08); these two are not, and the row's `ratified_by` says so in the
same words.

**AND A RATE CHANGE RIDES A POLICY-VERSION BUMP — his, in the same
ruling:** *"the ledger prices historical tokens, and a silently re-priced
month is a budget that rewrote its own past."* Read `_priced_spend_decimal`
and see why it is not a bookkeeping preference: the sum is over the whole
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

from packages.spine.tenancy import assert_session_tenant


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
        value = raw if isinstance(raw, Decimal) else Decimal(str(raw))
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
    if not isinstance(row, (tuple, list)) or len(row) != 3:
        raise ValueError("ai_spend_ceiling policy row was malformed")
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
      + coalesce(a.tokens_out, 0) / 1e6 * coalesce(p.usd_per_mtok_out, %s::numeric) AS usd,
        (a.tokens_in < 0 OR a.tokens_out < 0) AS bad_tokens
    FROM spine.ai_runs a
    LEFT JOIN LATERAL (
        SELECT usd_per_mtok_in, usd_per_mtok_out
        FROM spine.ai_model_prices
        WHERE authority = 'FOUNDER_RATIFIED' AND a.provider IS NOT NULL
          AND provider = a.provider AND model_id = a.model_id
        ORDER BY ratified_at DESC, price_id DESC LIMIT 1
    ) p ON true
    WHERE a.created_at >= %s AND a.created_at < %s AND a.tenant_id = %s"""


class SpendScopeUnavailable(RuntimeError):
    """The campus spend reading returned a malformed or corrupt ledger value."""


@dataclass(frozen=True)
class MonthSpend:
    amount_usd: float
    reached: bool


def _parse_spend_decimal(row: object) -> Decimal:
    if not isinstance(row, (tuple, list)) or len(row) != 1:
        raise SpendScopeUnavailable("campus spend query returned a malformed row")
    raw_amount = row[0]
    if raw_amount is None or isinstance(raw_amount, bool):
        raise SpendScopeUnavailable("campus spend amount was not numeric")
    try:
        amount = raw_amount if isinstance(raw_amount, Decimal) else Decimal(str(raw_amount))
    except (InvalidOperation, ValueError, TypeError) as exc:
        raise SpendScopeUnavailable("campus spend amount was not numeric") from exc
    if not amount.is_finite() or amount < 0:
        raise SpendScopeUnavailable("campus spend amount was not finite and non-negative")
    if not math.isfinite(float(amount)):
        raise SpendScopeUnavailable("campus spend amount was not finite")
    return amount


def _priced_spend_decimal(conn, tenant_id: str, start: datetime, nxt: datetime,
                          rate_in: Decimal | float,
                          rate_out: Decimal | float) -> Decimal:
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

    Verifies `assert_session_tenant(cur, tenant_id)` first so an unset or
    mismatched `app.tenant_id` under FORCE RLS fails closed instead of
    summing zero rows. Any row carrying negative tokens fails closed via
    `SpendScopeUnavailable`.
    """
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT CASE WHEN coalesce(bool_or(bad_tokens), false) "
            "THEN NULL ELSE coalesce(sum(usd), 0) END "
            "FROM (" + _PRICED_RUNS + ") priced",
            (rate_in, rate_out, start, nxt, tenant_id),
        )
        row = cur.fetchone()
    return _parse_spend_decimal(row)


def _priced_spend(conn, tenant_id: str, start: datetime, nxt: datetime,
                  rate_in: Decimal | float, rate_out: Decimal | float) -> float:
    """Float-typed view of `_priced_spend_decimal`."""
    return float(_priced_spend_decimal(conn, tenant_id, start, nxt, rate_in, rate_out))


def month_spend(conn, *, tenant_id: str,
                now: datetime | None = None) -> MonthSpend | None:
    """Per-campus UTC calendar-month subtotal and ceiling state from one read.

    Reads the caller's campus subtotal from RLS-scoped `spine.ai_runs` after
    asserting session tenancy, and compares exact Decimals against the
    ratified `ai_spend_ceiling` policy row (0080, founder Option B).
    Returns `None` when no ceiling row exists.
    """
    start, end = _month_window(_resolve_now(now))
    ceiling = _ceiling_decimals(conn)
    if ceiling is None:
        return None
    ceiling_usd, rate_in, rate_out = ceiling
    amount = _priced_spend_decimal(conn, tenant_id, start, end, rate_in, rate_out)
    return MonthSpend(float(amount), amount >= ceiling_usd)


def spend_this_month_usd(conn, *, tenant_id: str,
                         now: datetime | None = None) -> float:
    """UTC month-to-date estimate for one campus, with zero when policy is absent."""
    start, end = _month_window(_resolve_now(now))
    ceiling = _ceiling_decimals(conn)
    if ceiling is None:
        return 0.0
    _, rate_in, rate_out = ceiling
    return float(_priced_spend_decimal(conn, tenant_id, start, end, rate_in, rate_out))


def spend_ceiling_reached(conn, *, tenant_id: str,
                          now: datetime | None = None) -> bool:
    """Whether this campus's UTC calendar-month recorded model spend has reached its limit."""
    reading = month_spend(conn, tenant_id=tenant_id, now=now)
    if reading is None:
        return False
    return reading.reached
