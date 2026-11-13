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

# Most recent accept first, then by delivery id: deterministic sealed bytes.
_THREAD_SQL = (
    "SELECT d.delivery_id, d.notice_id, n.card_id "
    "FROM spine.delivery_projections d "
    "JOIN spine.notices n ON n.tenant_id = d.tenant_id "
    "AND n.notice_id = d.notice_id "
    "WHERE d.tenant_id = %s AND n.tenant_id = %s AND d.channel = %s "
    "AND d.endpoint = %s AND d.accepted_at > now() - %s "
    "ORDER BY d.accepted_at DESC, d.delivery_id")


def thread(cur, *, tenant_id: str, endpoint: str, channel: str) -> list[dict]:
    """The deliveries on `channel` accepted to `endpoint` inside `WINDOW`,
    each `{"delivery_id", "notice_id", "card_id", "match"}`; `[]` on any
    failure (logged by class only)."""
    try:
        with cur.connection.transaction():
            assert_session_tenant(cur, tenant_id)
            cur.execute(_THREAD_SQL, (tenant_id, tenant_id, channel,
                                      endpoint, WINDOW))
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
