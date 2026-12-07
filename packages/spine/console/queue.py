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

from datetime import datetime
import re
import unicodedata
import uuid

import psycopg
from pydantic import BaseModel, ConfigDict

from packages.spine.tenancy import assert_session_tenant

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

_SQL = """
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
WHERE (%s::int IS NULL)
   OR (intake_rank, card_created_at, card_id)
     > (%s::int, %s::timestamptz, %s::uuid)
ORDER BY intake_rank, card_created_at, card_id
LIMIT %s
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
    #: common read; on a later page it is what remains. Stated rather
    #: than left to be inferred, because "200 of 2000" and "200 of 1800"
    #: mean different things to whoever is counting down.
    total: int
    #: Submissions the damper queued that are not cards yet.
    backlog: Backlog
    #: §5.8's named banner when ANY matching card is `raw_degraded` —
    #: not merely the ones on this page, and not for `declined` or
    #: `not_run`.
    #:
    #: **SAME SCOPE AS `total`, AND THE EARLIER WORDING OVERSTATED IT.**
    #: This said "the WHOLE work queue". `bool_or(...) OVER ()` is
    #: evaluated AFTER the keyset `WHERE`, so its frame is "from this
    #: cursor onward" — exactly what `total` above states honestly, and
    #: the two docstrings sat adjacent claiming different scopes with
    #: only one of them true. On the first page (no cursor) they agree
    #: and the claim held; a door measured the divergence by reading a
    #: page whose cursor was PAST the degraded card and getting no
    #: banner. Unreachable from the API today, which exposes neither
    #: `limit` nor `after` — so this is written down for whoever adds
    #: pagination, who would otherwise inherit it. §5.8's row is "Model API slow/down → U-steps time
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
               after: "QueueRow | None" = None) -> QueuePage:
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
    # A door found `truncated=True` carrying no way to reach what it
    # named: the operator is told rows exist and handed nothing. `after`
    # is that way — pass back the LAST row of the page you have.
    if limit < 1:
        # A door found `limit=0` returning `total=0, truncated=False`
        # with seven cards present: `total` is read off the first row,
        # and with no rows there is nothing to read it from. Unreachable
        # from the API today, and the first `?limit=` handler would have
        # inherited it. Refusing is smaller than making a rowless page
        # report a true total.
        raise ValueError("read_queue needs a limit of at least 1: a page "
                         "with no rows cannot report how many it left "
                         "behind")
    if conn.info.transaction_status != psycopg.pq.TransactionStatus.IDLE:
        raise RuntimeError(
            "read_queue needs an IDLE connection: inside an open "
            "transaction its SET LOCAL ROLE and tenant context survive "
            "the call and silently replace the caller's own")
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
            # REPEATABLE READ makes the claim true rather than deleting
            # it, which is the right direction here: a page whose halves
            # describe different moments is a page an operator cannot
            # reason about, and this is a read-only transaction, so the
            # stricter level costs nothing it can lose.
            cur.execute("SET LOCAL TRANSACTION ISOLATION LEVEL "
                        "REPEATABLE READ")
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
                        (tenant_id,))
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
    return QueuePage(
        rows=[QueueRow(**{k: v for k, v in r.items() if k != "total_matching"}
                       | {"card_id": str(r["card_id"]),
                          "report_id": str(r["report_id"])})
              for r in ({k: v for k, v in row.items()
                         if k != "any_degraded"} for row in rows)],
        total=total, backlog=Backlog(**b),
        assist_banner=(ASSIST_DEGRADED_BANNER
                       if rows and rows[0]["any_degraded"] else None))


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


_UUID_DASHED_RE = re.compile(
    r"\A[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\Z")
_UUID_COMPACT_RE = re.compile(r"\A[0-9a-f]{32}\Z")
# All 170 Unicode 16.0 Cf (Format) code points — byte-exact mirror of 0153's cf_re.
_CF_RE = re.compile(
    r"[\u00AD\u0600-\u0605\u061C\u06DD\u070F\u0890-\u0891\u08E2\u180E"
    r"\u200B-\u200F\u202A-\u202E\u2060-\u2064\u2066-\u206F\uFEFF\uFFF9-\uFFFB"
    r"\U000110BD\U000110CD\U00013430-\U0001343F\U0001BCA0-\U0001BCA3"
    r"\U0001D173-\U0001D17A\U000E0001\U000E0020-\U000E007F]"
)


def canonical_operator_ref(raw: str | uuid.UUID | None) -> str | None:
    """Canonicalize an operator/seat ref with 100% parity to
    `spine.canonical_operator_ref(text)` (migration 0153).

    Coerces `uuid.UUID`, applies NFKC normalization, strips all 170 Unicode
    16.0 `Cf` format characters, trims all 29 Python `str.isspace()`
    characters, applies full Unicode `.casefold()`, and normalizes `{...}`,
    `urn:uuid:`, `uuid:`, and compact 32-hex UUID spellings to canonical
    lowercase dashed UUID text while leaving non-UUID handles intact.
    Returns `None` for `None`, whitespace-only, or `Cf`-only values.
    """
    if raw is None:
        return None
    if isinstance(raw, uuid.UUID):
        raw = str(raw)
    s = _CF_RE.sub("", raw)
    s = unicodedata.normalize("NFKC", s)
    s = s.strip()
    if s == "":
        return None
    s = s.casefold()
    u = s
    while True:
        if len(u) >= 2 and u.startswith("{") and u.endswith("}"):
            u = u[1:-1].strip()
        elif u.startswith("urn:uuid:"):
            u = u[9:].strip()
        elif u.startswith("uuid:"):
            u = u[5:].strip()
        else:
            break
    if _UUID_DASHED_RE.match(u) or _UUID_COMPACT_RE.match(u):
        return str(uuid.UUID(u))
    return s


def _matches_implicated(implicated_refs: list[str] | None,
                        claims: set[str]) -> bool:
    if not implicated_refs or not claims:
        return False
    for ref in implicated_refs:
        canon = canonical_operator_ref(ref)
        if canon is not None and canon in claims:
            return True
    return False


def read_evidence(
    conn,
    *,
    tenant_id: str,
    card_id: str,
    operator_ref: str | uuid.UUID | None = None,
    operator_id: str | uuid.UUID | None = None,
    reader_seat: str | uuid.UUID | None = None,
) -> list[EvidenceRow] | None:
    """WHY the system concluded what it did, for one card.

    **A SEPARATE READ FROM THE QUEUE, DELIBERATELY.** An operator
    opening one card is a different act from scanning a queue, and
    should not make every page pay for it — `QueueRow` gains nothing.

    Returns `None` when the card does not exist, belongs to another
    campus, or is an elevated card (or cites an elevated ancestor card)
    whose W6-3 `implicated_refs` scope names the caller — making absent,
    cross-campus, and implicated-elevated cards indistinguishable at this
    seam (issue #2109). Returns `[]` when the card is visible to the
    caller and has no AI runs yet.

    The shield is enforced BOTH inside `console.card_evidence` (0153)
    and within the same `REPEATABLE READ` snapshot here (resolving both
    operator handle and `operator_id` UUID from `spine.operators` before
    dropping to `spine_console_reader`). Each W6-3 identity slot
    (`reader_seat`, `operator_ref`, `operator_id`) resolves independently
    against pre-existing session GUCs so omitted, blank, or `Cf`-only
    kwargs preserve the session's claim without clobbering it. All
    `set_config` calls are transaction-local (`is_local=true`), so no
    role or GUC survives the call.
    """
    _refuse_a_busy_connection(conn, "read_evidence")
    try:
        canonical_card_id: str | None = str(uuid.UUID(str(card_id)))
    except (ValueError, TypeError, AttributeError):
        canonical_card_id = None

    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute("SET LOCAL TRANSACTION ISOLATION LEVEL "
                        "REPEATABLE READ")
            cur.execute("SELECT set_config('app.tenant_id', %s, true)",
                        (tenant_id,))
            assert_session_tenant(cur, tenant_id)

            # Always read pre-existing session W6-3 GUCs so omitted, blank,
            # or Cf-only explicit kwargs preserve each slot independently
            # instead of clobbering it.
            cur.execute(
                "SELECT pg_catalog.current_setting('app.reader_seat', true), "
                "       pg_catalog.current_setting('app.operator_ref', true), "
                "       pg_catalog.current_setting('app.reader_operator_id', true), "
                "       pg_catalog.current_setting('app.operator_id', true)"
            )
            row_gucs = cur.fetchone()
            sess_seat = canonical_operator_ref(row_gucs[0]) if row_gucs else None
            sess_op_ref = canonical_operator_ref(row_gucs[1]) if row_gucs else None
            sess_op_id = (
                canonical_operator_ref(row_gucs[2])
                or (canonical_operator_ref(row_gucs[3]) if len(row_gucs) > 3 else None)
            ) if row_gucs else None
            sess_op_id_alt = (
                canonical_operator_ref(row_gucs[3])
                if row_gucs and len(row_gucs) > 3 else None
            )

            exp_seat = canonical_operator_ref(reader_seat)
            exp_op_ref = canonical_operator_ref(operator_ref)
            exp_op_id = canonical_operator_ref(operator_id)

            eff_seat = exp_seat if exp_seat is not None else sess_seat
            eff_op_ref = exp_op_ref if exp_op_ref is not None else sess_op_ref
            eff_op_id = exp_op_id if exp_op_id is not None else sess_op_id
            extra_op_id = None if exp_op_id is not None else sess_op_id_alt

            claims: set[str] = {
                v for v in (eff_seat, eff_op_ref, eff_op_id, extra_op_id)
                if v is not None
            }

            if claims:
                uuid_claims = [c for c in sorted(claims)
                               if _UUID_DASHED_RE.match(c)]
                cur.execute(
                    "SELECT handle, operator_id::text FROM spine.operators "
                    "WHERE tenant_id = %s "
                    "  AND (spine.canonical_operator_ref(handle) = ANY("
                    "           SELECT spine.canonical_operator_ref(x) "
                    "           FROM pg_catalog.unnest(%s::text[]) AS x "
                    "           WHERE spine.canonical_operator_ref(x) IS NOT NULL) "
                    "       OR operator_id = ANY(%s::uuid[]))",
                    (tenant_id, sorted(claims), uuid_claims))
                for op_handle, op_uid in cur.fetchall():
                    ch = canonical_operator_ref(op_handle)
                    if ch is not None:
                        claims.add(ch)
                    cu = canonical_operator_ref(op_uid)
                    if cu is not None:
                        claims.add(cu)

            card_visible = False
            if canonical_card_id is not None:
                cur.execute(
                    "SELECT c.implicated_refs, "
                    "       EXISTS (SELECT 1 FROM spine.reports e "
                    "               WHERE e.tenant_id = c.tenant_id "
                    "                 AND e.card_id = c.card_id "
                    "                 AND e.shield_level = 'elevated') "
                    "FROM spine.cards c "
                    "WHERE c.tenant_id = %s AND c.card_id = %s",
                    (tenant_id, canonical_card_id))
                card_row = cur.fetchone()
                if card_row is not None:
                    implicated_refs, is_elevated = card_row
                    if not (is_elevated
                            and _matches_implicated(implicated_refs, claims)):
                        card_visible = True

            if card_visible and claims:
                # Cross-card elevated+implicated ancestor defense-in-depth,
                # guarded by CASE so non-array `source_refs` never raises.
                # Evaluates spine.canonical_operator_ref on BOTH sides in SQL
                # so SQL-side comparison cannot diverge from Python.
                cur.execute(
                    "SELECT 1 "
                    "FROM spine.ai_runs a "
                    "WHERE a.tenant_id = %s AND a.card_id = %s "
                    "  AND CASE WHEN jsonb_typeof(a.source_refs) = 'array' THEN "
                    "      EXISTS ("
                    "          SELECT 1 "
                    "          FROM jsonb_array_elements_text(a.source_refs) AS r(ref) "
                    "          JOIN spine.reports rp "
                    "            ON rp.tenant_id = a.tenant_id "
                    "           AND rp.report_id = spine.try_uuid("
                    "               CASE WHEN r.ref LIKE 'report:%%' "
                    "                    THEN substring(r.ref from 8) END) "
                    "          JOIN spine.cards c2 "
                    "            ON c2.tenant_id = a.tenant_id "
                    "           AND c2.card_id = rp.card_id "
                    "           AND c2.implicated_refs IS NOT NULL "
                    "          WHERE EXISTS ("
                    "              SELECT 1 FROM spine.reports e2 "
                    "              WHERE e2.tenant_id = c2.tenant_id "
                    "                AND e2.card_id = c2.card_id "
                    "                AND e2.shield_level = 'elevated'"
                    "          ) "
                    "            AND EXISTS ("
                    "              SELECT 1 "
                    "              FROM pg_catalog.unnest(c2.implicated_refs) AS imp(ref) "
                    "              WHERE spine.canonical_operator_ref(imp.ref) IS NOT NULL "
                    "                AND spine.canonical_operator_ref(imp.ref) = ANY ("
                    "                    SELECT spine.canonical_operator_ref(cl) "
                    "                    FROM pg_catalog.unnest(%s::text[]) AS cl "
                    "                    WHERE spine.canonical_operator_ref(cl) IS NOT NULL"
                    "                )"
                    "          )"
                    "      ) "
                    "  ELSE false END "
                    "LIMIT 1",
                    (tenant_id, canonical_card_id, sorted(claims)))
                if cur.fetchone() is not None:
                    card_visible = False

            if claims:
                non_uuid_claims = [c for c in sorted(claims)
                                   if not _UUID_DASHED_RE.match(c)]
                uuid_claims_all = [c for c in sorted(claims)
                                   if _UUID_DASHED_RE.match(c)]
                # Preserve distinct slots independently; only fill empty slots
                # from resolved operator aliases, never collapsing distinct
                # session/explicit values and never writing '' over a slot.
                seat_val = (
                    eff_seat
                    or (non_uuid_claims[0] if non_uuid_claims else None)
                    or (uuid_claims_all[0] if uuid_claims_all else None)
                )
                op_ref_val = (
                    eff_op_ref
                    or (non_uuid_claims[0] if non_uuid_claims else None)
                    or seat_val
                )
                op_id_val = (
                    eff_op_id
                    or (uuid_claims_all[0] if uuid_claims_all else None)
                )
                if seat_val is not None:
                    cur.execute(
                        "SELECT set_config('app.reader_seat', %s, true)",
                        (seat_val,),
                    )
                if op_ref_val is not None:
                    cur.execute(
                        "SELECT set_config('app.operator_ref', %s, true)",
                        (op_ref_val,),
                    )
                if op_id_val is not None:
                    cur.execute(
                        "SELECT set_config('app.reader_operator_id', %s, true)",
                        (op_id_val,),
                    )
                if exp_op_id is not None:
                    cur.execute(
                        "SELECT set_config('app.operator_id', %s, true)",
                        (exp_op_id,),
                    )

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

            if not card_visible or canonical_card_id is None:
                return None

            cur.execute(
                "SELECT step, model_id, model_version, confidence, "
                "       latency_ms, created_at, evidence_withheld, claim, "
                "       encode(prompt_hash, 'hex') AS prompt_hash "
                "FROM console.card_evidence WHERE card_id = %s "
                "ORDER BY step, created_at, model_id, model_version, "
                "         confidence NULLS LAST, latency_ms NULLS LAST, "
                "         evidence_withheld, encode(prompt_hash, 'hex') NULLS LAST, "
                "         claim NULLS LAST",
                (canonical_card_id,))
            cols = [d.name for d in cur.description]
            return [EvidenceRow(**dict(zip(cols, r))) for r in cur.fetchall()]
