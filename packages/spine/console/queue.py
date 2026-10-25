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

import base64
import binascii
from dataclasses import dataclass
from datetime import datetime, timezone
import json
import re
from uuid import UUID

import psycopg
from pydantic import BaseModel, ConfigDict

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
    if conn.info.transaction_status != psycopg.pq.TransactionStatus.IDLE:
        raise RuntimeError(
            f"{who} needs an IDLE connection: inside an open transaction "
            "its SET LOCAL ROLE and tenant context survive the call and "
            "silently replace the caller's own")

#: The terminal filter MOVED INTO THE VIEW at 0024, and the move is
#: worth 11x on an aged tenant (337 ms → 30 ms at 20 000 cards, 90%
#: terminal). `console.queue` is non-flattenable — `DISTINCT ON` plus
#: window functions — which is exactly what keeps its tenant belt
#: un-bypassable, and exactly why a caller's `WHERE` could not reach the
#: scan. Filtering here meant ranking every card the tenant ever had
#: before 200 rows survived.

# The suffix count belongs to this cursor; the queue-wide summary below
# deliberately has no cursor predicate. Both run in ONE reduced-role snapshot.
_ROW_COLUMNS = """card_id, base, resolve, protect, overlay, stale_pending,
       report_id, source_channel, verification_tier, intake_priority,
       intake_rank, received_at, occurred_at, content_withheld,
       content_text, report_count, floored, card_created_at,
       content_shredded, assist_state"""

_SQL = f"""
SELECT {_ROW_COLUMNS}, count(*) OVER () AS total_matching
FROM console.queue
WHERE (%s::int IS NULL)
   OR (intake_rank, card_created_at, card_id)
     > (%s::int, %s::timestamptz, %s::uuid)
ORDER BY intake_rank, card_created_at, card_id
LIMIT %s
"""

_CARD_SQL = f"SELECT {_ROW_COLUMNS} FROM console.queue WHERE card_id = %s"

_SUMMARY_SQL = """
SELECT count(*) AS queue_total,
       coalesce(bool_or(assist_state = 'raw_degraded'), false) AS any_degraded
FROM console.queue
"""

# Ordinary resource bounds, not acceptance/capacity promises. The existing
# no-parameter HTTP caller retains its first-page size.
DEFAULT_QUEUE_LIMIT = 200
MAX_QUEUE_LIMIT = 200
MAX_QUEUE_CURSOR_LENGTH = 512
_CURSOR_TIME = re.compile(
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}"
    r"(?:\.[0-9]{1,6})?(?:Z|[+-][0-9]{2}:[0-9]{2})", re.ASCII)
_CURSOR_UUID = re.compile(
    r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-"
    r"[0-9a-fA-F]{4}-[0-9a-fA-F]{12}", re.ASCII)


def validate_queue_limit(limit: int) -> int:
    if type(limit) is not int or not 1 <= limit <= MAX_QUEUE_LIMIT:
        raise ValueError("Invalid queue page input.")
    return limit


def validate_queue_card_id(value: str) -> str:
    if type(value) is not str or _CURSOR_UUID.fullmatch(value) is None:
        raise ValueError("Invalid queue card input.")
    return str(UUID(value))


@dataclass(frozen=True)
class QueueCursor:
    """Only the live ORDER BY key; no row content or snapshot authority.

    A cursor is untrusted and not a capability: the read still applies the
    tenant context and reduced role. Mutating ranks or newly arriving head
    rows can cross this boundary between reads. It is not stable history.
    """

    intake_rank: int
    card_created_at: datetime
    card_id: str

    def __post_init__(self):
        if (type(self.intake_rank) is not int
                or not -(2**31) <= self.intake_rank < 2**31
                or type(self.card_created_at) is not datetime
                or self.card_created_at.tzinfo is None
                or self.card_created_at.utcoffset() is None
                or type(self.card_id) is not str
                or _CURSOR_UUID.fullmatch(self.card_id) is None):
            raise ValueError("Invalid queue page input.")
        try:
            # Canonical UUID and UTC instant make encode/decode equality
            # independent of the driver's UUID/timezone representations.
            instant = self.card_created_at.astimezone(timezone.utc)
            identity = str(UUID(self.card_id))
        except (ValueError, OverflowError) as exc:
            raise ValueError("Invalid queue page input.") from exc
        object.__setattr__(self, 'card_created_at', instant)
        object.__setattr__(self, 'card_id', identity)

    @classmethod
    def from_row(cls, row: "QueueRow") -> "QueueCursor":
        return cls(row.intake_rank, row.card_created_at, row.card_id)


def encode_queue_cursor(key: QueueCursor) -> str:
    if type(key) is not QueueCursor:
        raise ValueError("Invalid queue page input.")
    payload = [1, key.intake_rank,
               key.card_created_at.isoformat(timespec='microseconds').replace(
                   '+00:00', 'Z'), key.card_id]
    raw = json.dumps(payload, separators=(',', ':'), allow_nan=False).encode('ascii')
    return base64.urlsafe_b64encode(raw).decode('ascii').rstrip('=')


def decode_queue_cursor(value: str) -> QueueCursor:
    """Strict, bounded v1 URL-safe unpadded base64 JSON before any SQL.

    There is deliberately no signed/revision/snapshot custody claim here.
    Only [version, rank, card birth, UUID] is carried, never QueueRow.
    """
    def nonfinite(_):
        raise ValueError("Invalid queue page input.")

    if (type(value) is not str or not 1 <= len(value) <= MAX_QUEUE_CURSOR_LENGTH
            or re.fullmatch(r'[A-Za-z0-9_-]+', value, re.ASCII) is None):
        raise ValueError("Invalid queue page input.")
    try:
        raw = base64.b64decode(value + '=' * (-len(value) % 4),
                               altchars=b'-_', validate=True)
        if base64.urlsafe_b64encode(raw).decode('ascii').rstrip('=') != value:
            raise ValueError("Invalid queue page input.")
        payload = json.loads(raw.decode('ascii'), parse_constant=nonfinite)
        if (type(payload) is not list or len(payload) != 4
                or type(payload[0]) is not int or payload[0] != 1
                or type(payload[2]) is not str
                or _CURSOR_TIME.fullmatch(payload[2]) is None):
            raise ValueError("Invalid queue page input.")
        # fromisoformat accepts some non-RFC offsets (e.g. +01:99);
        # check the zone's components before parsing the instant.
        stamp = payload[2]
        if stamp[-1] != 'Z' and (int(stamp[-5:-3]) > 23 or int(stamp[-2:]) > 59):
            raise ValueError("Invalid queue page input.")
        return QueueCursor(payload[1], datetime.fromisoformat(
            stamp.replace('Z', '+00:00')), payload[3])
    except (ValueError, TypeError, OverflowError, UnicodeError,
            binascii.Error, RecursionError) as exc:
        raise ValueError("Invalid queue page input.") from exc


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
    #: A same-card envelope has a recorded shred. This card-level marker
    #: is distinct from empty text and does not identify the requester or
    #: establish that every report on the card was erased. The reduced
    #: console view withholds content while this marker is present.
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
    #: common read; on a later page it is what remains. Stated rather
    #: than left to be inferred, because "200 of 2000" and "200 of 1800"
    #: mean different things to whoever is counting down.
    total: int
    #: Submissions the damper queued that are not cards yet.
    backlog: Backlog
    #: Whole visible work queue, before the cursor predicate. Same
    #: reduced-role snapshot as rows, suffix total and backlog, even
    #: when this cursor's suffix is empty.
    queue_total: int
    #: A DB wall-clock observation when this read's repeatable-read
    #: snapshot was established. Not a revision, freshness guarantee,
    #: transaction commit clock, or cross-page snapshot handle.
    as_of: datetime
    #: Present iff additional suffix rows existed beyond this page in
    #: this snapshot. Fetching it makes a NEW live-page read.
    next_cursor: str | None = None
    #: §5.8's banner if ANY card in the entire visible queue is raw_degraded,
    #: including cards before the cursor. A prior comment documented a
    #: suffix-only implementation: this is now computed separately before
    #: applying the cursor. Declined/not_run still do not raise the banner.
    #: The record, not transient breaker health, is the source.
    assist_banner: str | None = None

    @property
    def truncated(self) -> bool:
        return self.total > len(self.rows)


class QueueCard(BaseModel):
    """A currently visible queue projection and its read observation only.

    Absence cannot distinguish a terminal/missing card from revoked visibility;
    it is never evidence that an operator's earlier act succeeded.
    """
    model_config = ConfigDict(extra="forbid")

    row: QueueRow
    as_of: datetime


def _queue_row(record: dict) -> QueueRow:
    return QueueRow(**(record | {"card_id": str(record["card_id"]),
                                "report_id": str(record["report_id"])}))


def read_queue(conn, *, tenant_id: str, limit: int = DEFAULT_QUEUE_LIMIT,
               after: "QueueCursor | None" = None, scope_context=None) -> QueuePage:
    """The operator's queue for one tenant, read under reduced privilege.

    Each call reads a new live page. A cursor is only the prior page's
    ordering key: rank moves and new head rows between reads can cross it.
    It cannot establish complete cross-page historical enumeration.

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
    validate_queue_limit(limit)
    if after is not None and type(after) is not QueueCursor:
        raise ValueError("Invalid queue page input.")
    _refuse_a_busy_connection(conn, "read_queue")
    with conn.transaction():
        with conn.cursor() as cur:
            # THE PAGE IS ONE SNAPSHOT, and it was not. This function
            # originally ran TWO statements and its docstring claimed "the backlog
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
            # REPEATABLE READ makes the claim true rather than deleting
            # it, which is the right direction here: a page whose halves
            # describe different moments is a page an operator cannot
            # reason about, and this is a read-only transaction, so the
            # stricter level costs nothing it can lose.
            cur.execute("SET LOCAL TRANSACTION ISOLATION LEVEL "
                        "REPEATABLE READ")
            if scope_context is not None:
                from packages.spine.api import report_surface
                cur.execute("SELECT set_config('app.tenant_id', %s, true)", (tenant_id,))
                report_surface.require_scope(cur, tenant_id, scope_context, allow_member=True)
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
            # Scoped admission may establish the snapshot earlier; this SELECT
            # records its observation clock before projection reads.
            # Carry its observed DB wall clock, not an application timestamp
            # manufactured after the read, nor transaction-start now().
            cur.execute("SELECT set_config('app.tenant_id', %s, true), "
                        "clock_timestamp()", (tenant_id,))
            as_of = cur.fetchone()[1]
            cur.execute(_SUMMARY_SQL)
            summary = dict(zip([d.name for d in cur.description], cur.fetchone()))
            key = (None, None, None) if after is None else (
                after.intake_rank, after.card_created_at, after.card_id)
            cur.execute(_SQL, (key[0], *key, limit))
            cols = [d.name for d in cur.description]
            rows = [dict(zip(cols, r)) for r in cur.fetchall()]
            # Same transaction, same reduced role, same tenant context —
            # so the backlog an operator is shown is the backlog that
            # existed when the queue they are looking at was read.
            cur.execute(_BACKLOG_SQL)
            b = dict(zip([d.name for d in cur.description],
                         cur.fetchone()))
    total = rows[0]["total_matching"] if rows else 0
    page_rows = [_queue_row({k: v for k, v in row.items()
                             if k != "total_matching"}) for row in rows]
    return QueuePage(
        rows=page_rows, total=total, queue_total=summary["queue_total"],
        as_of=as_of, backlog=Backlog(**b),
        next_cursor=(encode_queue_cursor(QueueCursor.from_row(page_rows[-1]))
                     if total > len(page_rows) else None),
        assist_banner=(ASSIST_DEGRADED_BANNER
                       if summary["any_degraded"] else None))


def read_queue_card(conn, *, tenant_id: str, card_id: str, scope_context=None) -> QueueCard | None:
    """Select one already-admitted visible projection, never hidden state.

    This is a new live read for off-page selection/reload/post-act revalidation.
    The same view, columns and reduced role as the page remain the authority.
    Its observation timestamp has the same limited meaning as QueuePage.as_of.
    """
    card_id = validate_queue_card_id(card_id)
    _refuse_a_busy_connection(conn, "read_queue_card")
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute("SET LOCAL TRANSACTION ISOLATION LEVEL REPEATABLE READ")
            if scope_context is not None:
                from packages.spine.api import report_surface
                cur.execute("SELECT set_config('app.tenant_id', %s, true)", (tenant_id,))
                report_surface.require_scope(cur, tenant_id, scope_context, allow_member=True)
            try:
                _assume_reader(cur)
            except psycopg.errors.InsufficientPrivilege as exc:
                raise RuntimeError(
                    f"the connected role cannot assume {READER_ROLE!r}: "
                    "0015 grants it to CURRENT_USER at migration time; "
                    "the application-role decision is still Q-12.") from exc
            cur.execute("SELECT set_config('app.tenant_id', %s, true), "
                        "clock_timestamp()", (tenant_id,))
            as_of = cur.fetchone()[1]
            cur.execute(_CARD_SQL, (card_id,))
            record = cur.fetchone()
            if record is None:
                return None
            row = dict(zip([d.name for d in cur.description], record))
    return QueueCard(row=_queue_row(row), as_of=as_of)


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
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute("SET LOCAL TRANSACTION ISOLATION LEVEL "
                        "REPEATABLE READ")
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
                        (tenant_id,))
            cur.execute(
                "SELECT step, model_id, model_version, confidence, "
                "       latency_ms, created_at, evidence_withheld, claim, "
                "       encode(prompt_hash, 'hex') AS prompt_hash "
                "FROM console.card_evidence WHERE card_id = %s "
                "ORDER BY step", (card_id,))
            cols = [d.name for d in cur.description]
            return [EvidenceRow(**dict(zip(cols, r))) for r in cur.fetchall()]
