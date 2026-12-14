"""RP-1 — an inbound SMS is threaded to the recent notice deliveries of
its From endpoint, as provenance only.

`thread` lists the SMS deliveries this campus's gateway accepted to the
sender's endpoint inside `WINDOW`; `sms_inbound` (`api/app.py`) merges
`provenance(threads, channel="sms")` into the report's provenance, so the
existing intake seal carries it into `report.received`. Nothing the sender
reads changes: the reply, its disposition and its redirect are computed
exactly as before, threaded or not.

**PROVENANCE, NEVER A TIER (rulings 144 and 145).** A sender's number is
not authentication. A delivery row proves only that a notice went to that
number, so every thread says `sender_verified: False`, and this module
never reads or writes the verification tier or the phone-match fact.
Matching is byte-exact on the endpoint, like the phone-match beside it.

**THE WINDOW IS PROVISIONAL (ruling 72).** `WINDOW` is 72 hours, measured
back from the moment of receipt to `delivery_projections.accepted_at`
(0089; a NULL accept never threads). The row that records this value
sits in the RP-1 settings section of `exchange/PROVISIONAL_SETTINGS.md`.

**THREADING NEVER BLOCKS A REPORT.** `thread` runs its whole body inside
`with cur.connection.transaction():` within one `try`. The route's
connection runs in autocommit, so there the block opens and commits a
transaction of its own; when a caller already holds a transaction open,
the same block is a savepoint, and a statement that fails inside it is
rolled back to that savepoint without aborting the caller's following
statement. Any exception returns `[]` and logs one line naming only the
exception's class: never the endpoint, the tenant, the text or a
delivery id.

**WHAT IT DOES NOT DO:** it routes no reply to a person (routing a reply
to its named owner belongs to a later unit), reads no email (the email
unit's), and verifies no sender (the inbound signature validator's unit).

ponytail: the read is unindexed on (tenant_id, channel, endpoint); add
that index in a migration when a campus's delivery count makes the scan
show up in the inbound route's latency.
ponytail: the query runs for every non-keyword text, so whether it runs
leaks nothing, but its result size is not equalized; pad or fix the work
if a timing oracle on the reply is ever measured.
ponytail: the list is unbounded (no LIMIT), so a long emergency with many
notices to one number seals a long list; cap it with a stated rule when a
measured provenance size calls for one.
ponytail: a failure is only logged; an operator-visible failure counter
waits for the unit in which a reply first reaches a person.
"""
import logging
from datetime import timedelta

from packages.spine.tenancy import assert_session_tenant

log = logging.getLogger(__name__)

#: PROVISIONAL (ruling 72), register row in exchange/PROVISIONAL_SETTINGS.md
#: (RP-1 settings). It mirrors the ratified ride-back non-response window
#: (`ride_back.py`: 0005, D-058, 72 h), the span the campus already waits
#: for a person's answer to its own text. It also bounds the reach of a
#: recycled number: a number reassigned to a new holder more than 72 hours
#: after a notice threads nothing, and `sender_verified: False` labels the
#: rest.
WINDOW = timedelta(hours=72)

#: Lawful 0070 delivery states that may be threaded into inbound report
#: provenance (#2718): post-accept active/delivered rungs only. Excludes
#: `failed`, `outcome_ambiguous`, `endpoint_suppressed`, `sending`, and
#: `queued`, because `0089` `accepted_at` is write-once and remains non-NULL
#: when a carrier DLR later demotes a dispatched/accepted SMS row to `failed`
#: (Ruling 161 / #512) or `outcome_ambiguous`.
THREADABLE_STATES = (
    "dispatched",
    "gateway_accepted",
    "carrier_delivered",
    "confirmed_read",
)

# Most recent accept first, then by delivery id: deterministic sealed bytes.
# #2717 (W6-3 reporter shield): join `spine.cards` and exclude any card with
# presumptive `implicated_refs` or any report whose `shield_level` is distinct
# from `'default'` (`'elevated'`), so notices on elevated cards never leak into
# an ordinary inbound SMS report's sealed `notice_thread` provenance.
# #2718 (Ruling 161 / 0089): whitelist post-accept active/delivered states so
# carrier-failed or ambiguous rows retaining write-once `accepted_at` never
# thread.
_THREAD_SQL = (
    "SELECT d.delivery_id, d.notice_id, n.card_id "
    "FROM spine.delivery_projections d "
    "JOIN spine.notices n ON n.tenant_id = d.tenant_id "
    "AND n.notice_id = d.notice_id "
    "JOIN spine.cards c ON c.tenant_id = n.tenant_id "
    "AND c.card_id = n.card_id "
    "WHERE d.tenant_id = %s AND n.tenant_id = %s AND c.tenant_id = %s "
    "AND d.channel = %s AND d.endpoint = %s "
    "AND d.state = ANY(%s) "
    "AND d.accepted_at > now() - %s "
    "AND (c.implicated_refs IS NULL OR cardinality(c.implicated_refs) = 0) "
    "AND NOT EXISTS ("
    "SELECT 1 FROM spine.reports r "
    "WHERE r.tenant_id = c.tenant_id AND r.card_id = c.card_id "
    "AND r.shield_level IS DISTINCT FROM 'default') "
    "ORDER BY d.accepted_at DESC, d.delivery_id")


def thread(cur, *, tenant_id: str, endpoint: str, channel: str) -> list[dict]:
    """The non-elevated, active/delivered deliveries on `channel` accepted to
    `endpoint` inside `WINDOW`, each `{"delivery_id", "notice_id", "card_id",
    "match"}`; `[]` on any failure (logged by class only)."""
    try:
        with cur.connection.transaction():
            assert_session_tenant(cur, tenant_id)
            cur.execute(_THREAD_SQL, (tenant_id, tenant_id, tenant_id,
                                      channel, endpoint,
                                      list(THREADABLE_STATES), WINDOW))
            rows = cur.fetchall()
    except Exception as exc:
        log.warning("reply thread skipped: %s", type(exc).__name__)
        return []
    return [{"delivery_id": str(d), "notice_id": str(n),
             "card_id": None if c is None else str(c), "match": "exact"}
            for d, n, c in rows]


def provenance(threads: list[dict], *, channel: str) -> dict:
    """`{}` for no threads, else the one sealed `notice_thread` shape."""
    if not threads:
        return {}
    return {"notice_thread": {
        "channel": channel,
        "deliveries": [t["delivery_id"] for t in threads],
        "matches": [t["match"] for t in threads],
        "sender_verified": False}}
