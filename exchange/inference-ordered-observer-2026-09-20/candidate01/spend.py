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


PROSPECTIVE TERMINAL PROTOCOL: the historical description above now applies
only to unassociated legacy runs. New terminal meters are the primary charge
basis, priced once before or after their reserved ai_run is projected. A linked
late snapshot supplements an estimate per field; conflicting actual counts
remain unavailable, never arrival-time wins. Format2 has one actually ordered
same-observer completion: its later accepted field cursor replaces the original
partial count, while equal/missing fields preserve that counterpart. Format1 is
unchanged and does not acquire cursor provenance retroactively. The query reads the policy,
current prices and all evidence in one statement snapshot. It is not a budget
reservation or dispatch permission.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from uuid import UUID


@dataclass(frozen=True, slots=True, repr=False)
class EffectiveSpend:
    month_start: datetime
    month_end: datetime
    ceiling_usd: Decimal | None
    known_subtotal_usd: Decimal | None
    terminal_count: int
    legacy_run_count: int
    estimated_terminal_count: int
    unresolved_terminal_count: int
    conflicting_terminal_count: int
    unallocated_legacy_count: int
    unsettled_attempt_count: int
    flagged_late_field_count: int
    pricing_unavailable_count: int

    @property
    def status(self):
        if self.ceiling_usd is None:
            return 'no_ceiling'
        if (self.unresolved_terminal_count or self.conflicting_terminal_count
                or self.unallocated_legacy_count or self.pricing_unavailable_count):
            return 'unavailable'
        return 'resolved'

    @property
    def reasons(self):
        return tuple(name for name, count in (
            ('unresolved_terminal', self.unresolved_terminal_count),
            ('conflicting_or_unordered_observations', self.conflicting_terminal_count),
            ('unallocated_legacy', self.unallocated_legacy_count),
            ('nonfinite_price', self.pricing_unavailable_count)) if count)


class AccountingUnavailable(ValueError):
    """Local accounting prerequisite, not spend_ceiling/provider/qualification.

    The subtotal is explicitly incomplete. Console and worker callers must
    expose accounting unknown and responsible-human recovery, not database
    outage, zero cost, or an invented model abstention cause.
    """
    def __init__(self, observation: EffectiveSpend):
        self.observation = observation
        self.reasons = observation.reasons
        super().__init__('Model accounting is unavailable; local recovery is required.')


def _month_window(now: datetime) -> tuple[datetime, datetime]:
    if not isinstance(now, datetime) or now.tzinfo is None or now.utcoffset() is None:
        raise ValueError('Spend month requires an aware datetime.')
    start = now.astimezone(timezone.utc).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    nxt = start.replace(year=start.year + 1, month=1) if start.month == 12 else start.replace(month=start.month + 1)
    return start, nxt


# One statement snapshot, numeric token arithmetic, no copied prompt/output or
# model-echo strings. MIN below is used ONLY with COUNT(DISTINCT)=1; it is not a
# max/latest authority rule. Unknown fields contribute no amount to the explicit
# known subtotal and make a complete public total unavailable.
_EFFECTIVE_CTES = """
WITH scope AS (SELECT %s::uuid AS tenant_id,%s::timestamptz AS starts,%s::timestamptz AS ends),
policy AS MATERIALIZED (
  SELECT (value->>'usd_month')::numeric AS cap,
         (value->>'usd_per_mtok_in')::numeric AS rate_in,
         (value->>'usd_per_mtok_out')::numeric AS rate_out
  FROM (VALUES(true)) singleton(present)
  LEFT JOIN spine.send_policy ON policy_key='ai_spend_ceiling'
),
meters AS MATERIALIZED (
  SELECT m.tenant_id,m.attempt_id,m.settlement_id,m.run_id,m.logical_run_at,m.metering,
         m.observer_version,m.observer_snapshot,a.provider,
         convert_from(c.manifest_bytes,'UTF8')::jsonb->'body'->>'requested_model_id' AS model_id,
         (a.attempt_id IS NULL OR c.configuration_id IS NULL) AS binding_missing
  FROM scope q JOIN spine.inference_terminal_meters m ON m.tenant_id=q.tenant_id
  LEFT JOIN spine.inference_attempts a ON a.tenant_id=m.tenant_id AND a.attempt_id=m.attempt_id
  LEFT JOIN spine.inference_configurations c ON c.scope_id=a.scope_id AND c.configuration_id=a.configuration_id
  WHERE m.logical_run_at>=q.starts AND m.logical_run_at<q.ends
),
fields AS (
  SELECT m.*,k.field_name,m.metering->>(k.field_name||'_source') AS base_source,
         (m.metering->>k.field_name)::numeric AS base_count,
         actual.distinct_count,actual.only_count,actual.flagged,actual.remote_evidence
  FROM meters m CROSS JOIN (VALUES('tokens_in'),('tokens_out')) k(field_name)
  CROSS JOIN LATERAL (
    SELECT count(DISTINCT sample.tokens) AS distinct_count,min(sample.tokens) AS only_count,
           coalesce(sum(sample.flagged),0) AS flagged,coalesce(bool_or(sample.remote_evidence),false) AS remote_evidence
    FROM (
      SELECT CASE WHEN m.metering->>(k.field_name||'_source')='reported'
                  AND NOT EXISTS (
                    SELECT 1 FROM spine.inference_attempt_observations ordered_observation
                    WHERE ordered_observation.tenant_id=m.tenant_id AND ordered_observation.attempt_id=m.attempt_id
                      AND ordered_observation.observation_version=2 AND m.observer_version=2
                      AND ordered_observation.facts->k.field_name<>'null'::jsonb
                      AND (ordered_observation.observer_cursor->>(k.field_name||'_frame'))::numeric
                          >(m.observer_snapshot->'cursor'->>(k.field_name||'_frame'))::numeric
                  ) THEN (m.metering->>k.field_name)::numeric END AS tokens,
             0 AS flagged,false AS remote_evidence
      UNION ALL
      SELECT (o.facts->>k.field_name)::numeric,
             CASE WHEN o.facts->'invalid_usage_fields' ? k.field_name
                         OR o.facts->'overflow_usage_fields' ? k.field_name THEN 1 ELSE 0 END,
             ((o.facts->>'frame_count')::numeric>0 OR o.facts->'terminal_seen'='true'::jsonb
                OR o.facts->'http_status'<>'null'::jsonb OR o.facts->'refusal_signals'<>'[]'::jsonb
                OR o.facts->'tokens_in'<>'null'::jsonb OR o.facts->'tokens_out'<>'null'::jsonb
                OR (o.facts->>'answer_chars')::numeric>0 OR (o.facts->>'identity_count')::numeric>0
                OR (o.facts->>'invalid_identity_count')::numeric>0 OR (o.facts->>'empty_identity_count')::numeric>0
                OR o.facts->'identity_overflow'='true'::jsonb
                OR o.facts->'invalid_usage_fields'<>'[]'::jsonb OR o.facts->'overflow_usage_fields'<>'[]'::jsonb)
      FROM spine.inference_attempt_observations o
      WHERE o.tenant_id=m.tenant_id AND o.attempt_id=m.attempt_id
    ) sample
  ) actual
),
effective AS (
  SELECT f.*,
    CASE WHEN binding_missing OR model_id IS NULL THEN 'unresolved'
         WHEN base_source='not_called' AND remote_evidence THEN 'contradictory_no_transport'
         WHEN distinct_count>1 THEN 'ordering_unavailable'
         WHEN base_source='not_called' THEN 'not_called'
         WHEN distinct_count=1 THEN 'reported' ELSE base_source END AS effective_source,
    CASE WHEN binding_missing OR model_id IS NULL
                OR (base_source='not_called' AND remote_evidence) OR distinct_count>1 THEN NULL
         WHEN base_source='not_called' THEN NULL
         WHEN distinct_count=1 THEN only_count ELSE base_count END AS effective_count
  FROM fields f
),
terminal_totals AS (
  SELECT e.attempt_id,
    bool_or(e.effective_source='unresolved') AS unresolved,
    bool_or(e.effective_source IN ('contradictory_no_transport','ordering_unavailable')) AS conflicting,
    bool_or(e.effective_source='estimated') AS estimated,
    sum(e.flagged) AS flagged,
    bool_or(e.effective_count>0 AND (CASE WHEN e.field_name='tokens_in'
         THEN coalesce(price.usd_per_mtok_in,policy.rate_in)
         ELSE coalesce(price.usd_per_mtok_out,policy.rate_out) END)::text IN ('NaN','Infinity','-Infinity')) AS pricing_unavailable,
    coalesce(sum(CASE WHEN e.effective_source='not_called' OR e.effective_count=0 THEN 0::numeric
                     WHEN (CASE WHEN e.field_name='tokens_in' THEN coalesce(price.usd_per_mtok_in,policy.rate_in)
                       ELSE coalesce(price.usd_per_mtok_out,policy.rate_out) END)::text IN ('NaN','Infinity','-Infinity') THEN NULL
                     ELSE e.effective_count*0.000001::numeric * CASE WHEN e.field_name='tokens_in'
                       THEN coalesce(price.usd_per_mtok_in,policy.rate_in)
                       ELSE coalesce(price.usd_per_mtok_out,policy.rate_out) END END),0) AS known_usd
  FROM effective e CROSS JOIN policy
  LEFT JOIN LATERAL (
    SELECT usd_per_mtok_in,usd_per_mtok_out FROM spine.ai_model_prices
    WHERE authority='FOUNDER_RATIFIED' AND e.provider IS NOT NULL
      AND provider=e.provider AND model_id=e.model_id
    ORDER BY ratified_at DESC,price_id DESC LIMIT 1
  ) price ON true
  GROUP BY e.attempt_id
),
legacy AS (
  SELECT a.run_id,a.created_at,
    ((coalesce(a.tokens_in,0)<>0 AND coalesce(price.usd_per_mtok_in,policy.rate_in)::text IN ('NaN','Infinity','-Infinity'))
      OR (coalesce(a.tokens_out,0)<>0 AND coalesce(price.usd_per_mtok_out,policy.rate_out)::text IN ('NaN','Infinity','-Infinity')))
      AS pricing_unavailable,
    CASE WHEN (coalesce(a.tokens_in,0)<>0 AND coalesce(price.usd_per_mtok_in,policy.rate_in)::text IN ('NaN','Infinity','-Infinity'))
           OR (coalesce(a.tokens_out,0)<>0 AND coalesce(price.usd_per_mtok_out,policy.rate_out)::text IN ('NaN','Infinity','-Infinity')) THEN NULL
      ELSE (CASE WHEN coalesce(a.tokens_in,0)=0 THEN 0::numeric ELSE a.tokens_in*0.000001::numeric*coalesce(price.usd_per_mtok_in,policy.rate_in) END)
         +(CASE WHEN coalesce(a.tokens_out,0)=0 THEN 0::numeric ELSE a.tokens_out*0.000001::numeric*coalesce(price.usd_per_mtok_out,policy.rate_out) END)
      END AS usd
  FROM scope q JOIN spine.ai_runs a ON a.tenant_id=q.tenant_id CROSS JOIN policy
  LEFT JOIN LATERAL (
    SELECT usd_per_mtok_in,usd_per_mtok_out FROM spine.ai_model_prices
    WHERE authority='FOUNDER_RATIFIED' AND a.provider IS NOT NULL
      AND provider=a.provider AND model_id=a.model_id
    ORDER BY ratified_at DESC,price_id DESC LIMIT 1
  ) price ON true
  WHERE a.created_at>=q.starts AND a.created_at<q.ends
    AND NOT EXISTS(SELECT 1 FROM spine.inference_terminal_meters m
                   WHERE m.tenant_id=a.tenant_id AND m.run_id=a.run_id)
),
unallocated AS (
  SELECT s.attempt_id,s.settlement_id,
    (SELECT x.run_id FROM spine.inference_stage_results x WHERE x.tenant_id=s.tenant_id
       AND x.attempt_id=s.attempt_id AND x.settlement_id=s.settlement_id) AS run_id
  FROM scope q JOIN spine.inference_attempt_settlements s ON s.tenant_id=q.tenant_id
  WHERE NOT EXISTS(SELECT 1 FROM spine.inference_terminal_meters m
                   WHERE m.tenant_id=s.tenant_id AND m.attempt_id=s.attempt_id)
    AND NOT EXISTS(SELECT 1 FROM spine.inference_stage_results x JOIN spine.ai_runs a
         ON a.tenant_id=x.tenant_id AND a.run_id=x.run_id AND a.card_id=x.card_id
         AND a.step=x.step AND a.understanding_pass_id=x.pass_id AND a.result_acceptance_id=x.acceptance_id
         WHERE x.tenant_id=s.tenant_id AND x.attempt_id=s.attempt_id AND x.settlement_id=s.settlement_id)
    AND NOT (s.facts->'transport_started' IS NOT DISTINCT FROM 'false'::jsonb
         AND s.facts->'tokens_in' IS NOT DISTINCT FROM 'null'::jsonb
         AND s.facts->'tokens_out' IS NOT DISTINCT FROM 'null'::jsonb
         AND s.facts->'terminal_seen' IS NOT DISTINCT FROM 'false'::jsonb
         AND s.facts->'refusal_signals' IS NOT DISTINCT FROM '[]'::jsonb)
),
in_flight AS (
  SELECT a.attempt_id FROM scope q JOIN spine.inference_attempts a ON a.tenant_id=q.tenant_id
  WHERE NOT EXISTS(SELECT 1 FROM spine.inference_attempt_settlements s
        WHERE s.tenant_id=a.tenant_id AND s.attempt_id=a.attempt_id)
)
"""

_EFFECTIVE_SQL = _EFFECTIVE_CTES + """
SELECT (SELECT cap FROM policy),
       CASE WHEN (SELECT cap FROM policy) IS NOT NULL THEN coalesce((SELECT sum(known_usd) FROM terminal_totals),0)
           +coalesce((SELECT sum(usd) FROM legacy),0) END,
       (SELECT count(*) FROM terminal_totals),(SELECT count(*) FROM legacy),
       (SELECT count(*) FROM terminal_totals WHERE estimated),
       (SELECT count(*) FROM terminal_totals WHERE unresolved),
       (SELECT count(*) FROM terminal_totals WHERE conflicting),
       (SELECT count(*) FROM unallocated),(SELECT count(*) FROM in_flight),
       coalesce((SELECT sum(flagged) FROM terminal_totals),0),
       (SELECT count(*) FROM terminal_totals WHERE pricing_unavailable)
           +(SELECT count(*) FROM legacy WHERE pricing_unavailable)
"""


def _scope(tenant_id, now):
    if type(tenant_id) not in (str, UUID):
        raise ValueError('Spend requires a tenant UUID.')
    tenant = str(UUID(str(tenant_id)))
    start, nxt = _month_window(datetime.now(timezone.utc) if now is None else now)
    return tenant, start, nxt


def effective_spend(conn, *, tenant_id: str, now: datetime | None = None) -> EffectiveSpend:
    """Explicit snapshot, not a reservation, provider grant or billing invoice.

    RLS and existing SQL SELECT privileges still apply. The explicit tenant
    filter also preserves the canonical admin-reader cross-tenant protection.
    No owner, commit, timeout policy or network activity is created here.
    """
    tenant, start, nxt = _scope(tenant_id, now)
    with conn.cursor() as cur:
        cur.execute(_EFFECTIVE_SQL, (tenant, start, nxt))
        row = cur.fetchone()
    return EffectiveSpend(start, nxt, *row[:9], int(row[9]), row[10])


def spend_this_month_usd(conn, *, tenant_id: str, now: datetime | None = None) -> float:
    evidence = effective_spend(conn, tenant_id=tenant_id, now=now)
    if evidence.status == 'no_ceiling':
        return 0.0
    if evidence.status == 'unavailable':
        raise AccountingUnavailable(evidence)
    return float(evidence.known_subtotal_usd)


def spend_ceiling_reached(conn, *, tenant_id: str, now: datetime | None = None) -> bool:
    evidence = effective_spend(conn, tenant_id=tenant_id, now=now)
    if evidence.status == 'no_ceiling':
        return False
    if evidence.status == 'unavailable':
        raise AccountingUnavailable(evidence)
    return evidence.known_subtotal_usd >= evidence.ceiling_usd


@dataclass(frozen=True, slots=True, repr=False)
class AccountingIssue:
    kind: str
    issue_id: UUID
    attempt_id: UUID | None
    settlement_id: UUID | None
    run_id: UUID | None
    logical_run_at: datetime | None
    field_sources: tuple[tuple[str, str], ...]


@dataclass(frozen=True, slots=True, repr=False)
class AccountingIssuePage:
    issues: tuple[AccountingIssue, ...]
    next_after: tuple[str, UUID] | None


_ISSUES_SQL = _EFFECTIVE_CTES + """
, issues AS (
  SELECT 'terminal'::text AS kind,e.attempt_id AS issue_id,e.attempt_id,e.settlement_id,e.run_id,e.logical_run_at,
         jsonb_object_agg(e.field_name,e.effective_source)
           || CASE WHEN t.pricing_unavailable THEN '{"price":"nonfinite"}'::jsonb ELSE '{}'::jsonb END AS field_sources
  FROM effective e JOIN terminal_totals t USING(attempt_id)
  WHERE t.unresolved OR t.conflicting OR t.pricing_unavailable
  GROUP BY e.attempt_id,e.settlement_id,e.run_id,e.logical_run_at,t.pricing_unavailable
  UNION ALL
  SELECT 'unallocated_legacy',u.attempt_id,u.attempt_id,u.settlement_id,u.run_id,NULL::timestamptz,'{}'::jsonb
  FROM unallocated u
  UNION ALL
  SELECT 'legacy_price',l.run_id,NULL::uuid,NULL::uuid,l.run_id,l.created_at,'{"price":"nonfinite"}'::jsonb
  FROM legacy l WHERE l.pricing_unavailable
), paging AS (SELECT %s::text AS after_kind,%s::uuid AS after_id,%s::integer AS page_limit)
SELECT i.* FROM issues i CROSS JOIN paging p
WHERE p.after_kind IS NULL OR (i.kind,i.issue_id)>(p.after_kind,p.after_id)
ORDER BY i.kind,i.issue_id LIMIT (SELECT page_limit FROM paging)
"""


def accounting_issues(conn, *, tenant_id, now=None, after=None, limit=32):
    """Bounded recovery identities, no raw claim/identity prose or actor grant.

    Each page is a fresh snapshot; a concurrently supplemented issue can vanish.
    The cursor is an identity, not a claim that earlier snapshots are still current.
    """
    if type(limit) is not int or not 1 <= limit <= 100:
        raise ValueError('Accounting issue page limit is out of range.')
    if after is not None and (type(after) is not tuple or len(after) != 2
            or type(after[0]) is not str or after[0] not in ('terminal', 'unallocated_legacy', 'legacy_price')
            or type(after[1]) is not UUID):
        raise ValueError('Accounting issue cursor is invalid.')
    cursor = (None, None) if after is None else after
    parameters = _scope(tenant_id, now) + cursor + (limit + 1,)
    with conn.cursor() as cur:
        cur.execute(_ISSUES_SQL, parameters)
        rows = cur.fetchall()
    issues = tuple(AccountingIssue(*row[:6], tuple(sorted(row[6].items()))) for row in rows[:limit])
    next_after = (issues[-1].kind, issues[-1].issue_id) if len(rows) > limit else None
    return AccountingIssuePage(issues, next_after)
