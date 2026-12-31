"""The operator queue — the first READ PATH this system has ever had.

Everything before this slice could only put data IN: the API's two
endpoints are both writes. This takes data OUT, in front of a human,
where AC-16 makes "a reporter-identifying field reachable from any
foreign projection" RED.

**THE SHIELD IS NOT IN THIS FILE, and that is the point.** A projection
type with no reporter field is a good type and a weak shield: the next
hand adds a field, and nothing objects. The shield is in the SCHEMA, and
it is STRONGER than the sentence that used to stand here.

**THE RETIRED WORDING, NAMED SO NOBODY RE-DERIVES IT** (corrected
2026-08-21, the re-door's R-2). This paragraph said *"migration 0015 —
`spine_console_reader` holds SELECT on NAMED COLUMNS of `spine.reports`,
and `reporter_ref` is not among them"*, and it went stale two migrations
later. **0017 revoked the reader's base-table reach entirely** (`REVOKE
ALL ON spine.reports / spine.cards FROM spine_console_reader`, 0017:70-71)
and moved those named-column grants to `spine_console_owner`, the DEFINER
of `console.queue` (0017:60/65) — so *even the definer* cannot select
`reporter_ref`, which is a wider law than the one the old sentence
claimed. Measured on the shipped chain: the reader holds SELECT on
EXACTLY THREE VIEWS — `console.queue`, `console.intake_backlog`,
`console.card_evidence` — and on no base table anywhere in the database.
`test_console.py::test_the_reader_reaches_NOTHING_ELSE_in_the_whole_database`
asks `has_column_privilege` per column and pins that set; the access
matrix pins the same three cells with their reasons.

Reaching for a reporter therefore does not leak one; the table is not
readable by this role at all. What this file contributes is that the
query runs AS that role — `SET LOCAL ROLE` inside the read transaction,
so the reduced privilege cannot outlive it.

**AND THE ROLE IS WHAT MAKES TENANCY REAL HERE.** Measured while writing
this: the application connects as `postgres`, which is `rolsuper` and
`rolbypassrls`, so RLS is bypassed on its path — a foreign tenant
context AND no context at all both return rows. The policies are sound
(the same probe under a NOSUPERUSER role gives own=1, foreign=0,
none=0); the role was the gap. `db/apply_harness.py` already proved this
for a role it creates itself, but that role exists only inside the gate
that proves it — `db_util` applies the migrations directly, so a fresh
database has no such role at all. 0015 puts one where the schema is.
The witness in `test_console.py` asserts BOTH sides: the reader sees no
foreign card, and a superuser on the same query sees them all — so the
test is measuring the role, not a policy that would bind anyone.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import NamedTuple
import uuid

import psycopg
from pydantic import BaseModel, ConfigDict

from packages.spine.reasons import require_canonical_uuid

#: PostgreSQL integer bounds enforced before any SQL executes (#2530).
_INT4_MIN = -(2**31)
_INT4_MAX = 2**31 - 1
_INT8_MAX = 2**63 - 1
#: PostgreSQL timestamptz UTC offset ceiling (+-15:59, #3438).
_PG_MAX_TZ_OFFSET = timedelta(hours=15, minutes=59)
_PgTransactionStatus = psycopg.pq.TransactionStatus
_TX_IDLE = _PgTransactionStatus.IDLE

#: How long one statement may run when the console asks for the NEXT cards. An
#: operator waits for the answer, and her button asks nothing else until then.
#: PROVISIONAL: its row is in `exchange/PROVISIONAL_SETTINGS.md`.
NEXT_PAGE_STATEMENT_TIMEOUT = "5s"

#: The read transaction's role. NOLOGIN — it is assumed, never connected
#: as, so there is no second credential to manage or leak.
READER_ROLE = "spine_console_reader"


def _assume_reader(cur) -> None:
    """Drop to the reduced role. ONE LINE, ONE PLACE — there are two
    console read paths now, and a second copy of this is a second place
    for the shield to be forgotten."""
    cur.execute(f"SET LOCAL ROLE {READER_ROLE}")


def _refuse_a_busy_connection(conn, who: str) -> None:
    """The IDLE precondition, shared by every console read.

    A door measured why it is correctness and not style: inside an open
    transaction `conn.transaction()` opens a SAVEPOINT, and `RELEASE
    SAVEPOINT` does not undo `SET LOCAL` — so the reduced role AND the
    tenant context survive the call and silently replace the caller's
    own. Failing loudly at the seam beats failing quietly at the next
    write.
    """
    if getattr(conn, "closed", None) is True:
        raise RuntimeError(
            f"{who} needs an IDLE connection: connection is closed"
        )
    info = getattr(conn, "info", None)
    tx_status = getattr(info, "transaction_status", None)
    if type(tx_status) is not _PgTransactionStatus or tx_status is not _TX_IDLE:
        raise RuntimeError(
            f"{who} needs an IDLE connection: inside an open transaction "
            "its SET LOCAL ROLE and tenant context survive the call and "
            "silently replace the caller's own")


def _canonical_uuid(value: object, *, who: str, field: str) -> str:
    """Validate and canonicalize a UUID input without echoing raw input (#3438)."""
    if type(value) is not str and type(value) is not uuid.UUID:
        raise ValueError(
            f"{who} {field} must be a valid UUID "
            "(hyphenated, 32-hex, or braced)"
        )
    try:
        return require_canonical_uuid(value, field=field)
    except ValueError:
        raise ValueError(
            f"{who} {field} must be a valid UUID "
            "(hyphenated, 32-hex, or braced)"
        ) from None


def _validate_after_cursor(after) -> tuple[int, datetime, str]:
    """Validate keyset cursor bounds and types before any SQL executes (#2530, #3438)."""
    intake_rank = getattr(after, "intake_rank", None)
    if (
        type(intake_rank) is not int
        or intake_rank < _INT4_MIN
        or intake_rank > _INT4_MAX
    ):
        raise ValueError(
            "read_queue after.intake_rank must be a signed 32-bit integer"
        )
    created_at = getattr(after, "card_created_at", None)
    if type(created_at) is not datetime or created_at.tzinfo is None:
        raise ValueError(
            "read_queue after.card_created_at must be a timezone-aware datetime"
        )
    try:
        offset = created_at.utcoffset()
    except (TypeError, ValueError, OverflowError):
        raise ValueError(
            "read_queue after.card_created_at must be a timezone-aware datetime"
        ) from None
    if (
        type(offset) is not timedelta
        or offset < -_PG_MAX_TZ_OFFSET
        or offset > _PG_MAX_TZ_OFFSET
    ):
        raise ValueError(
            "read_queue after.card_created_at must carry a valid UTC offset "
            "within +-15:59"
        )
    try:
        normalized_created_at = (
            datetime(
                created_at.year,
                created_at.month,
                created_at.day,
                created_at.hour,
                created_at.minute,
                created_at.second,
                created_at.microsecond,
                tzinfo=timezone.utc,
            )
            - offset
        )
    except OverflowError:
        raise ValueError(
            "read_queue after.card_created_at overflows UTC datetime range"
        ) from None
    raw_card_id = getattr(after, "card_id", None)
    if type(raw_card_id) is not str and type(raw_card_id) is not uuid.UUID:
        raise ValueError("read_queue after.card_id must be a valid UUID string")
    try:
        canonical_card_id = require_canonical_uuid(
            raw_card_id, field="after.card_id"
        )
    except ValueError:
        raise ValueError(
            "read_queue after.card_id must be a valid UUID string"
        ) from None
    if getattr(after, "overlay", None) in ("engaged", "contact_attempted"):
        intake_rank = 0  # a row as the place: `QueueCursor`
    return (intake_rank, normalized_created_at, canonical_card_id)


class QueueCursor(NamedTuple):
    """The last card of a page, by the three values the queue is ordered by."""

    #: 0 after a running emergency: it stands before the others of its rank, 1.
    intake_rank: int
    card_created_at: datetime
    card_id: str


def next_page_cursor(intake_rank, card_created_at, card_id) -> QueueCursor | None:
    """The place to go on from, or None when nothing is named (the first
    page). Raises ValueError for a place that is incomplete or impossible."""
    after = QueueCursor(intake_rank, card_created_at, card_id)
    if after == (None, None, None):
        return None
    return QueueCursor(*_validate_after_cursor(after))


#: The terminal filter MOVED INTO THE VIEW at 0024, and the move is
#: worth 11x on an aged tenant (337 ms → 30 ms at 20 000 cards, 90%
#: terminal). `console.queue` is non-flattenable — `DISTINCT ON` plus
#: window functions — which is exactly what keeps its tenant belt
#: un-bypassable, and exactly why a caller's `WHERE` could not reach the
#: scan. Filtering here meant ranking every card the tenant ever had
#: before 200 rows survived.

#: A running emergency. It stands before every other card until a named person
#: confirms the handoff; several stand in the order of their arrival. Its rank
#: is 1 (0177), so a page is in the order of `intake_rank` too.
_RUNNING = "overlay IN ('engaged', 'contact_attempted')"

#: The most rows a page may have with the running emergencies that come again
#: on it. The access record of a page names the card and the report of every
#: row, and what it takes has a limit (`access.stage`): this is far under it.
_MOST_ROWS = 1000

_SQL = f"""
SELECT card_id, base, resolve, protect, overlay, stale_pending,
       report_id, source_channel, verification_tier, intake_priority,
       intake_rank, received_at, occurred_at, content_withheld,
       content_text, report_count, floored, card_created_at,
       content_shredded, assist_state,
       -- THE BANNER OVER THE WHOLE FILTERED SET, not the page. A door
       -- seeded 201 cards with the one degraded card ranking last, and
       -- page 1 said NOTHING while a raw card waited — under exactly
       -- the >200-card flood that produces degradation. `total` already
       -- got its pre-limit truth from `count(*) OVER ()`; this costs the
       -- same.
       bool_or(assist_state = 'raw_degraded') OVER () AS any_degraded,
       -- THE TOTAL BEFORE THE LIMIT. A queue that silently drops rows
       -- tells the operator a smaller truth than it has and gives them
       -- no way to know: no count, no cursor, no "more". `count(*)
       -- OVER ()` is computed over the whole filtered set, before LIMIT.
       count(*) OVER () AS total_matching
FROM console.queue
-- KEYSET, not OFFSET. The cursor is the ORDER BY's own key, so the next
-- page starts exactly where this one stopped even if cards land or are
-- resolved in between — an offset would silently skip or repeat a card
-- under precisely the flood that makes a second page necessary.
-- The ids are of running emergencies up to it that come again: `read_queue`.
WHERE (%s::int IS NULL)
   OR ({_RUNNING} AND (0, card_created_at, card_id)
     > (%s::int, %s::timestamptz, %s::uuid))
   OR card_id = ANY(%s::uuid[])
   OR (NOT {_RUNNING} AND (intake_rank, card_created_at, card_id)
     > (%s::int, %s::timestamptz, %s::uuid))
ORDER BY {_RUNNING} DESC, intake_rank, card_created_at, card_id
LIMIT %s
"""

#: What a page after a cursor cannot say of itself: which open cards stand up
#: to its place, whether ANY open card is raw, and which running emergencies
#: stand up to its place, in their order.
_AHEAD_SQL = f"""
SELECT coalesce(array_agg(card_id::text) FILTER (
           WHERE NOT {_RUNNING} AND (intake_rank, card_created_at, card_id)
              <= (%s::int, %s::timestamptz, %s::uuid)), '{{}}'),
       bool_or(assist_state = 'raw_degraded'),
       coalesce(array_agg(card_id::text ORDER BY card_created_at, card_id) FILTER (
           WHERE {_RUNNING} AND (0, card_created_at, card_id)
              <= (%s::int, %s::timestamptz, %s::uuid)), '{{}}')
FROM console.queue
"""


class QueueRow(BaseModel):
    """One card as an operator may see it.

    `extra="forbid"` and no reporter field — but read the module
    docstring: this type is the SECOND line of defence, not the first.
    """

    model_config = ConfigDict(extra="forbid")

    card_id: str
    base: str
    resolve: str
    protect: str
    overlay: str
    stale_pending: bool
    report_id: str
    source_channel: str
    verification_tier: str
    #: The MODEL-FREE intake tier (§5.1a), computed once at submit.
    intake_priority: str
    #: §5.1a's rank, from `spine.triage_rank` — THE SAME expression
    #: `triage_order` sorts by (0018). It used to be a second ranking
    #: computed here, and it disagreed with the law on both clauses.
    intake_rank: int
    received_at: datetime
    occurred_at: datetime | None
    #: TRUE when the report is `shield_level='elevated'` and its content
    #: is therefore withheld (W4-P2a: content re-identifies). The row
    #: still appears, so an elevated card cannot age unseen — the
    #: judgment is argued in 0015's header.
    content_withheld: bool
    content_text: str | None
    #: `understood` · `raw_degraded` · `not_run` — what the model
    #: actually did for this card, read from what was SEALED. §5.8's
    #: degraded row demands the console SAY when triage is raw, and
    #: `floored` was not that fact: it says the floor lifted the card.
    #: A card the model never touched and one it read and classified
    #: rendered identically, which is presumed shown as confirmed.
    #: **`not_run` is the common case on an unwired campus** — ~~no
    #: production caller of `run_pipeline`~~ (the deployed worker calls
    #: it every beat: worker.py organ 1 → understand_and_route); where
    #: the understanding seam is unconfigured, `not_run` still rules.
    assist_state: str
    #: Whether the §5.1a floor lifted this card — so the operator can see
    #: WHY it sits where it does. `order.py`: "a queue that reorders
    #: itself without saying why is not something a person can trust at
    #: 2 AM", and the console is the 2 AM surface.
    floored: bool
    #: The card's birth — the LAW'S secondary sort key (`order.py` sorts
    #: by it), carried so the console sorts by the same thing rather
    #: than by something that merely agrees with it most of the time.
    card_created_at: datetime
    #: The member erased their words. Rendered as a distinct state, not
    #: as an empty report — a card that says nothing and a card whose
    #: reporter exercised a right are different facts, and only one of
    #: them means the operator has nothing to read.
    content_shredded: bool
    #: How many reports stand behind this ONE row. 0015's view emitted a
    #: row per REPORT and the console works CARDS — an operator who
    #: cannot tell a lone report from a pattern of six is being shown a
    #: number without its meaning (0016).
    report_count: int


_BACKLOG_SQL = """
SELECT waiting, waiting_tripwire, oldest_enqueued_at, waiting_deferred
FROM console.intake_backlog
"""


class Backlog(BaseModel):
    """What is waiting BEHIND the card queue.

    `damper.py`'s own law is "overflow VISIBLY queued, never dropped",
    and nothing WAS dropped — but the only read path shows cards, and an
    overflowed submission is not a card until the drain worker runs. So
    under the exact flood §5.0 step 4 exists to absorb, the operator saw
    a queue of N with no way to learn that M more were behind it.
    """

    model_config = ConfigDict(extra="forbid")

    waiting: int
    #: THE COUNT THAT MATTERS AT 2 AM, and it is a LOWER BOUND — read
    #: that word carefully. This is the tier a submission carried when it
    #: was ENQUEUED, and `intake_report` re-checks the tripwire when the
    #: row is finally admitted:
    #:
    #:     if hit and intake_priority != "tripwire_lexicon":
    #:         intake_priority = "tripwire_lexicon"
    #:
    #: It FLOORS UPWARD and never downgrades, so a lexicon that grew
    #: since enqueue can only turn a `normal` row into a tripwire one.
    #: "1 waiting" therefore means AT LEAST 1, never at most — which is
    #: the safe direction for this particular number to be wrong in, and
    #: is why it is worth showing at all rather than withholding until
    #: the drain settles it.
    waiting_tripwire: int
    oldest_enqueued_at: datetime | None
    #: Of `waiting`, how many the burst damper is deliberately holding
    #: (0012 `not_before`). NOT subtracted — a held submission is still a
    #: person waiting — but an operator who cannot see this reads "the
    #: drain is behind" where the truth is "the damper is holding, as
    #: designed".
    waiting_deferred: int


#: §5.8's degraded-mode row names this string. It is a CONSTANT, not a
#: sentence assembled at a call site, so the surface and the record say
#: the same words and a door can grep for one of them.
ASSIST_DEGRADED_BANNER = "AI assist degraded — raw triage"


class QueuePage(BaseModel):
    """Rows AND how many there were, because the difference is a fact the
    operator is entitled to.

    `read_queue` used to return a bare list capped at 200. Under the
    flood §5.0 step 4 exists to absorb — which is exactly when the queue
    matters — that cap drops rows with no signal at all. A shorter truth
    told confidently is the failure mode this whole slice is against.
    """

    model_config = ConfigDict(extra="forbid")

    rows: list["QueueRow"]
    #: Cards matching FROM THIS PAGE ONWARD, before the limit. On the
    #: first page (no cursor) that is the whole work queue, which is the
    #: common read; on a later page it is what remains, and the running
    #: emergencies that come again. Stated rather
    #: than left to be inferred, because "200 of 2000" and "200 of 1800"
    #: mean different things to whoever is counting down.
    total: int
    #: On a later page, the ids of the open cards up to its place, in the same
    #: snapshot: one the operator does not have came or rose there since she
    #: read. Running emergencies are among them only where they do not come
    #: again. With `total` they are the whole queue. None on the first page.
    ahead: list[str] | None = None
    #: Submissions the damper queued that are not cards yet.
    backlog: Backlog
    #: §5.8's named banner when ANY matching card is `raw_degraded` —
    #: not merely the ones on this page, and not for `declined` or
    #: `not_run`.
    #:
    #: On a later page too it speaks of the WHOLE queue (`_AHEAD_SQL`):
    #: `any_degraded` is evaluated after the keyset `WHERE` and sees only what
    #: is from the cursor onward. §5.8's row is "Model API slow/down → U-steps time
    #: out": a model that DECLINED is working correctly, and a model
    #: never ASKED is not degraded. Both facts live on the card's own
    #: `assist_state`; collapsing them into the banner would put the
    #: three states back into two one level up. Derived from the
    #: RECORD rather than from live breaker health, for `order.py`'s
    #: reason: breaker state is transient, and a signal computed from it
    #: evaporates at exactly the moment the queue still holds every card
    #: the outage produced. "Nothing waits silently" (§5.8).
    assist_banner: str | None = None

    @property
    def truncated(self) -> bool:
        return self.total > len(self.rows)


def read_queue(conn, *, tenant_id: str, limit: int = 200,
               after: "QueueRow | QueueCursor | None" = None) -> QueuePage:
    """The operator's queue for one tenant, read under reduced privilege.

    **THE CONNECTION MUST BE IDLE, and that is a correctness rule, not a
    style one.** The docstring used to promise that "neither the context
    nor the reduced role leaks into whatever the connection does next",
    and a door measured it false. On an autocommit connection — the API
    and the tests — it holds. But when the caller is ALREADY inside a
    transaction, `conn.transaction()` opens a SAVEPOINT rather than a
    transaction, and `RELEASE SAVEPOINT` does not undo `SET LOCAL`. The
    measured result:

        AFTER: current_user = spine_console_reader
               app.tenant_id = <the tenant we were asked about>
        a later write then failed: permission denied for table cards

    …and a caller working on behalf of tenant B silently inherited
    tenant A's context. The shield itself held throughout (reporter_ref
    stayed denied inside the savepoint), so this is not a leak of person
    data — it is a caller believing its connection is what it was.

    Refusing here fails LOUDLY at the seam instead of quietly at the
    next write. It also matters beyond this function: Q-12 recommends
    reaching a future `spine_app_writer` "the same way", and without
    this guard that recommendation would carry the defect onto the write
    path.
    """
    _refuse_a_busy_connection(conn, "read_queue")
    canonical_tenant_id = _canonical_uuid(
        tenant_id, who="read_queue", field="tenant_id"
    )
    # A door found `truncated=True` carrying no way to reach what it
    # named: the operator is told rows exist and handed nothing. `after`
    # is that way — pass back the LAST row of the page you have.
    if type(limit) is not int or limit < 1 or limit > _INT8_MAX:
        # A door found `limit=0` returning `total=0, truncated=False`
        # with seven cards present: `total` is read off the first row,
        # and with no rows there is nothing to read it from. Unreachable
        # from the API today, and the first `?limit=` handler would have
        # inherited it. Refusing is smaller than making a rowless page
        # report a true total. (#2530 also bounds limit to signed int8.)
        raise ValueError(
            "read_queue needs an integer limit between 1 and 2**63 - 1: "
            "a page with no rows cannot report how many it left behind"
        )
    key = (None, None, None) if after is None else _validate_after_cursor(after)
    with conn.transaction():
        with conn.cursor() as cur:
            # THE PAGE IS ONE SNAPSHOT, and it was not. This function
            # runs TWO statements and its docstring claimed "the backlog
            # an operator is shown is the backlog that existed when the
            # queue they are looking at was read" — false under READ
            # COMMITTED, where every statement takes its own snapshot. A
            # door measured the gap: the queue statement saw 6 rows, a
            # concurrent commit landed a card AND an overflow row, and
            # the backlog statement in the SAME transaction returned
            # `waiting=1`. A drain landing between them produces the
            # inverse — `truncated=False, backlog=0` on a page that is
            # already short.
            #
            # REPEATABLE READ READ ONLY makes the claim true rather than
            # deleting it, which is the right direction here: a page whose
            # halves describe different moments is a page an operator cannot
            # reason about, and this is a read-only transaction, so the
            # stricter level costs nothing it can lose.
            cur.execute("SET LOCAL TRANSACTION ISOLATION LEVEL "
                        "REPEATABLE READ READ ONLY")
            try:
                _assume_reader(cur)
            except psycopg.errors.InsufficientPrivilege as exc:
                # P1-4, MADE LEGIBLE RATHER THAN DECIDED. 0015 grants the
                # reader `TO CURRENT_USER` — whoever APPLIED the
                # migration. Under a superuser that grant is a no-op
                # (a superuser may assume any role), so nothing exercises
                # it. The day migrations run as a role the application is
                # not — Q-7 rec 1, which is the recommended posture —
                # this raises IN FRONT OF AN OPERATOR, from a line that
                # looks like boilerplate.
                #
                # Naming the grantee means the schema must create the
                # application's role, and WHICH role that is belongs to
                # the founder (Q-12, parked). So this does not decide it;
                # it makes the failure name its own cause instead of
                # arriving as a 500 nobody can read.
                raise RuntimeError(
                    f"the connected role cannot assume {READER_ROLE!r}: "
                    "0015 grants it to CURRENT_USER at MIGRATION time, so "
                    "it only works while the migrating role and the "
                    "application role are the same. Naming the grantee "
                    "needs the app-role decision (Q-12)."
                ) from exc
            cur.execute("SELECT set_config('app.tenant_id', %s, true)",
                        (canonical_tenant_id,))
            ahead, again = None, []
            if after is not None:
                cur.execute(_AHEAD_SQL, (*key, *key))
                ahead, degraded, again = cur.fetchone()
                # An emergency that began since she read can stand before her
                # place. So the running ones up to it come again, and take no
                # other card's place. If they are too many, the last to arrive
                # come, the new ones among them, and the others are `ahead`.
                over = min(len(again), max(0, limit + len(again) - _MOST_ROWS))
                ahead, again = ahead + again[:over], again[over:]
                limit += len(again)
            cur.execute(_SQL, (key[0], *key, again, *key, limit))
            cols = [d.name for d in cur.description]
            rows = [dict(zip(cols, r)) for r in cur.fetchall()]
            if after is None:
                degraded = bool(rows and rows[0]["any_degraded"])
            # Same transaction, same reduced role, same tenant context —
            # so the backlog an operator is shown is the backlog that
            # existed when the queue they are looking at was read.
            cur.execute(_BACKLOG_SQL)
            b = dict(zip([d.name for d in cur.description],
                         cur.fetchone()))
    total = rows[0]["total_matching"] if rows else 0
    return QueuePage(
        rows=[QueueRow(**{k: v for k, v in r.items() if k != "total_matching"}
                       | {"card_id": str(r["card_id"]),
                          "report_id": str(r["report_id"])})
              for r in ({k: v for k, v in row.items()
                         if k != "any_degraded"} for row in rows)],
        total=total, ahead=ahead, backlog=Backlog(**b),
        assist_banner=ASSIST_DEGRADED_BANNER if degraded else None)


class EvidenceRow(BaseModel):
    """One U-step's evidence, as an operator may see it.

    `claim` and `prompt_hash` are BOTH `None` when `evidence_withheld` —
    the view withholds them together, because a digest over withheld
    content is a confirmation oracle (AC-16). The row is still HERE and
    still counted: a vanished row would tell an operator "no evidence"
    where the truth is "evidence you may not see".
    """

    model_config = ConfigDict(extra="forbid")

    step: str
    model_id: str
    model_version: str
    confidence: float | None
    latency_ms: int | None
    created_at: datetime
    evidence_withheld: bool
    #: **`Any`, NOT `dict`.** `spine.ai_runs.output` is `jsonb NOT NULL`
    #: with no object constraint, so an array or scalar is insertable —
    #: and a door measured what `dict | None` then did: HTTP **500**, and
    #: because `ai_runs` is immutable at rest (0007 R4) that card's
    #: evidence 500s **forever**. This is P2-D's class one layer up: the
    #: view was taught to WITHHOLD rather than explode, and the type
    #: boundary above it exploded instead.
    claim: object | None
    #: A DIGEST, and it withholds with the claim. Rendered as hex so the
    #: API layer never has to decide how to serialise bytes.
    prompt_hash: str | None


def read_evidence(conn, *, tenant_id: str, card_id: str) -> list[EvidenceRow]:
    """WHY the system concluded what it did, for one card.

    **A SEPARATE READ FROM THE QUEUE, DELIBERATELY.** An operator
    opening one card is a different act from scanning a queue, and
    should not make every page pay for it — `QueueRow` gains nothing.

    The shield is resolved INSIDE the view at read time (X-2), so this
    function never decides what may be seen; it carries the tenant
    context and the reduced role, and the view does the rest. That
    division is the point: a second place that decided withholding would
    be a second place to get it wrong.
    """
    _refuse_a_busy_connection(conn, "read_evidence")
    canonical_tenant_id = _canonical_uuid(
        tenant_id, who="read_evidence", field="tenant_id"
    )
    canonical_card_id = _canonical_uuid(
        card_id, who="read_evidence", field="card_id"
    )
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute("SET LOCAL TRANSACTION ISOLATION LEVEL "
                        "REPEATABLE READ READ ONLY")
            try:
                _assume_reader(cur)
            except psycopg.errors.InsufficientPrivilege as exc:
                # The same Q-12 cause as `read_queue`'s, named the same
                # way so an operator meets one explanation, not two.
                raise RuntimeError(
                    f"the connected role cannot assume {READER_ROLE!r}: "
                    "0015 grants it to CURRENT_USER at MIGRATION time, so "
                    "it only works while the migrating role and the "
                    "application role are the same. Naming the grantee "
                    "needs the app-role decision (Q-12)."
                ) from exc
            cur.execute("SELECT set_config('app.tenant_id', %s, true)",
                        (canonical_tenant_id,))
            cur.execute(
                "SELECT step, model_id, model_version, confidence, "
                "       latency_ms, created_at, evidence_withheld, claim, "
                "       encode(prompt_hash, 'hex') AS prompt_hash "
                "FROM console.card_evidence WHERE card_id = %s "
                "ORDER BY step", (canonical_card_id,))
            cols = [d.name for d in cur.description]
            return [EvidenceRow(**dict(zip(cols, r))) for r in cur.fetchall()]
