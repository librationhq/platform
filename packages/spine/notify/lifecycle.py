"""D6 — THE ACTS THAT LET A NOTICE END (Q-30, the founder's ruled order).

Until this module, nothing in the system could end a notice: every
production writer of `spine.notices.state` stopped at `notice_active`, so
ops could clear a water outage in four hours and the institution's own
page said "in effect" for six more days — the 7-day seed clock was the
only ending, and the D3 third door named it the gravest honesty gap any
door had found. The four endings were ratified everywhere EXCEPT in an
act: states (0003), chain literals (0002), statespec edges, page
renderings. These are the acts.

**THE EDGES ARE THE STATESPEC'S, NOT MINE**, quoted from `model.py`:
resolve and expire from `notice_active` only — "the honest lifecycle end;
its audience is SERVED" (and, since #483, the clock's end of a dispatch that
never finished, `dispatching → dispatch_expired`, SERVED too, by the
founder's design A); withdraw AND reject (since D-081) both from
draft/pending_approval — "§5.9 (B-4): … a DRAFT-side terminal; terminates
the draft, NEVER the audience obligation."

**EVERY ENDING IS A NAMED HUMAN'S ACT WITH A REASON**, in
`record_approval`'s own shape: a blank actor refuses ("an approval signed
by nobody is a false record of who was in the loop") and a blank reason
refuses ("a signature with nothing above it" — that sentence is the
REASON's, and the first version of this docstring hung it on the actor).
Expiry is the one ending a MACHINE may also perform: the founder ruled
Q-35 (2026-08-08) that a sweeper (`expire_due_notices`) may move
notice_active → expired when the human-set clock passes — actor
`system_job`, the reason citing the expiry it enforces. The clock was a
human's act; the sweeper only makes it arrive on time.

**THE SAME CLOCK MAY END A DISPATCH THAT NEVER FINISHED (#483).** A due
`dispatching` notice moves to `dispatch_expired`: ~~the signed audience is
still unserved, even if a row already in `sending` later brings back provider
truth. The same `notice.expired` literal carries the original clock and
explicit from/to states, so the end does not claim the served meaning of
active expiry.~~ **its audience is SERVED at that end, in the same
transaction, exactly as `expired` serves it (the founder's decision of
2026-11-24, design A: *"the obligation to the audience ends with the notice,
as it does today when any notice expires, and every person the record does
not show reached is carried by a named human's last inch"*).** The struck
words left a DISPATCHED slot `unserved` with nothing in flight, which is the
shape "nobody was ever told" has always had: the case room told the operator
this campus had not told people the end's own seal shows reached, the
discharge sealed "never told, no longer owed" over them, and nothing could
serve the slot, so a card could be held by nobody's act (the law's
reviewer's two findings on #483). SERVED is the notice's lifecycle fact,
never reach (§5.9; main already serves a slot whose every leg failed): reach
is what the end's seal proves (`reached_at_end`, delivery ids), and every
signed person it does not show reached is owed a `dispatch_expired`
last-inch task (`restore_reach.py`), a person whose queued row this end
withdrew included. A late provider answer is recorded and proves nothing
about the end. The same `notice.expired` literal carries the original clock
and explicit from/to states, and no `served` word: main's seal never carried
one, and `to_state` with `reached_at_end` says exactly what is known. The
sweeper decides due-ness on the DATABASE's clock,
inclusively (`expiry <= clock_timestamp()`), under the notice's parent lock.

**~~NOT DONE HERE, SAID PLAINLY:~~ DONE HERE SINCE 2026-08-30 (THE LAST
MILE), old words kept:** ~~the statespec's `_serve` also marks the AUDIENCE
served (`spine.audiences.status` carries that vocabulary); these acts do not
touch it — nothing reads it today, and writing it deserves its own measured
slice rather than a rider (the audience tables carry signed-immutability laws
this module has not measured).~~ ~~Both halves of that deferral were false when
it was tested. **It IS read:** `obligations_met` is one of the four clauses of
`terminals_unblocked`, so an audience left `unserved` after the very notice
that served it resolved is a card that can NEVER reach a terminal — the exact
half-handshake this campaign exists to end.~~ **And the risk was measured:**
~~`spine.audiences` carries no trigger, no signed-immutability law and no
INSERT-only rule anywhere in 0003–0123; the one CHECK on it
(`discharge_is_sealed`) binds the DISCHARGED status alone.~~ This IS that
measured slice. `_end_notice` now marks the audience SERVED on the ~~two~~
honest lifecycle ends (three since #483: `dispatch_expired` with them) and on
nothing else (`_SERVES`, below), never
downgrading a DISCHARGED audience — that word is a named human's own ruling
and lives one module over, in `packages/spine/protect.py`.

**CORRECTED 2026-08-30, hours after it was written, on the door's F4 and
F11 — and the correction is the point, so the old words stand struck above
rather than vanishing.** *Retiring a prior hand's caution on a false ground
is worse than the caution.*

**ONE half of that deferral was false, not both.** *"Nothing reads it
today"* was **TRUE of the database column**, and this header's rebuttal
answered a different question. `obligations_met` reads
`CardState.audiences` — an IN-MEMORY axis that **no production path ever
hydrates**: `route/apply.py::commit_action`, `triage/ratify.py` and
`walk.py` each construct `CardState(base=…)` with every other axis at its
default, `audiences` defaults to `()`, and `all(...)` over an empty tuple is
`True`. So the clause is VACUOUS at every real write, which three other
files in this tree already say in their own prose (`route/apply.py`: *"a
guard clause reading `overlay`, `audiences`, `notices` or `stale_pending` is
evaluated against a fiction and passes vacuously"*; `triage/ratify.py` and
`api/console_api.py` each carry the same correction, struck the same way).
A clause that never fires is not a reader of `spine.audiences.status`.
**(R-1, 2026-09-24, door 4471 A3: `commit_action` hydrates the whole card
now — every slot and notice, under the card lock — so at every engine write
the clause reads real rows; `complete_protect` below is one of them.)**

**THE TRUE ARGUMENT WAS AVAILABLE AND IS THE ONE THIS SLICE RESTS ON:
`packages/spine/console/holds.py` — this same arc's own read — gives the
column its FIRST reader.** `GET /api/console/cards/{id}/holds` SELECTs
`status` from `spine.audiences` and renders every `unserved` slot to a named
operator as a standing hold with an act beneath it. Before that read the
column was write-dead AND read-dead and this write would have been a rider
on nothing; after it, an audience left `unserved` by the notice that served
it is a hold an operator is looking at, on a card they are being asked to
close. That is why the write belongs here — not the vacuous clause.
**Since 2026-09-24 (D-6) the column has a second reader, and the first that
ACTS on it:** `complete_protect` below reads it inside the compare-and-swap
that commits `protect_complete` — the law's row clauses over real rows,
where the vacuous clause still reads nothing.

**AND THE MEASUREMENT WAS RIGHT BUT THE CLAIM OVERREACHED (F11).** *"No
trigger … anywhere in 0003–0123"* is too wide: `0047`'s deliberately
table-agnostic `spine.harden_graph_ri()` walks EVERY tenant-scoped table's
internal RI triggers to `ENABLE ALWAYS`, and `spine.audiences` has a
`tenant_id` column and two foreign keys, so it is reached. The accurate
claim, which is the one this write actually needed and which the live schema
confirms (`AUD TRIGGERS: []`, `AUD RULES: []`, two CHECKs): **no
user-defined trigger, no immutability law and no INSERT-only rule** binds
`spine.audiences` in 0003–0123, and the one CHECK on it
(`discharge_is_sealed`) binds the DISCHARGED status alone. 0047's function
hardens referential integrity and constrains no status word.

**A RESOLVED NOTICE'S HELD ROWS END WITH IT, IN THE SAME TRANSACTION.**
The D3 machinery holds routine rows for morning; if the incident closes
overnight, those rows must be WITHDRAWN-NOT-SENT — moved to
`endpoint_suppressed` (0077's one added edge; the `declaration_revoked`
precedent already made that state the record's
withheld-never-sent-with-a-reason terminal) with the human's reason on
the row. The alternative was rows stranded `queued` forever behind a
state `verify_hold_epoch` refuses to drive — the indefinite hold canon
forbids, created by the ending itself.
"""
from __future__ import annotations

import json
import logging
import re
import uuid

from packages.spine.escalation import open_task
from packages.spine.notify.locking import lock_notice_parent
from packages.spine.reasons import has_visible_character
from packages.spine.route.apply import ActionRefused, commit_action
from packages.spine.statespec.model import TERMINALS
from packages.spine.tenancy import assert_session_tenant

# 0002's ratified actor vocabulary is ('human','ai_run','system_job') —
# a CHECK on the sealed chain itself. The first version wrote
# "named_human", a fifth word: every ending's seal would have raised at
# fold, been quarantined, marked folded, and NEVER retried — the one act
# that most needs to be provably a named human's, permanently absent from
# the chain, silently. record_approval says it in words: "the ACTOR is
# the NAMED HUMAN — actor_type='human'".

#: Each act: (the literal it seals, the states it may leave, the state it
#: enters, whether delivery rows may exist, whether it SUPERSEDES a sealed
#: approval). The vocabulary is 0002's and the edges are the statespec's —
#: nothing here is invented.
_ACTS = {
    "resolve": ("notice.resolved", ("notice_active",), "notice_resolved",
                True, False),
    "expire": ("notice.expired", ("notice_active",), "expired", True, False),
    "dispatch_expire": ("notice.expired", ("dispatching",),
                        "dispatch_expired", True, False),
    "withdraw": ("notice.withdrawn", ("draft", "pending_approval"),
                 "withdrawn", False, False),
    # D-081 (founder, 2026-08-14): **WIDEN REFUSE TO MATCH SIGN.** Reject left
    # `pending_approval` alone until this line — a state whose only non-test
    # writer is `reassess.py:196`, in a function with no caller — while
    # `record_approval` has always moved a `draft` too. On a real drafted
    # notice a human could SIGN and not REFUSE: the named-human seat had ONE
    # exit, which is a ratchet with a delay. The from-states are now byte-
    # identical to `withdraw`'s above, which is what §5.9 B-4 has always said
    # they are — both are DRAFT-side terminals, and its own prose speaks of "a
    # no-longer-needed or REJECTED DRAFT". `rows_may_exist` stays False: the
    # draft-side guard is unchanged and now covers the draft leg too.
    "reject": ("notice.rejected", ("draft", "pending_approval"), "rejected",
               False, False),
    # THE APPROVED-SIDE WITHDRAWAL (safety fork #1, founder ruling
    # 2026-08-12): a NAMED HUMAN ends an approved-but-undispatched notice, so
    # a wrong approval is RECALLABLE before it flies. It seals the SAME
    # ratified literal (0002's notice.withdrawn) and rides the statespec's own
    # new edge (approved → withdrawn — spec==code). rows_may_exist=False: an
    # approved notice has not dispatched, so the delivery-row guard doubles as
    # a safety check (a row means it already flew — refuse). supersedes_
    # approval=True: the sealed approval_id is cleared on the terminal row and
    # the withdrawal event points back at it — the approval event STANDS,
    # append-only (the reassess.py precedent, which clears approval_id the
    # same way when it supersedes an approval on an approved-exit).
    "withdraw_approved": ("notice.withdrawn", ("approved",), "withdrawn",
                          False, True),
}

#: **THE ~~TWO~~ THREE HONEST LIFECYCLE ENDS — `model.py::_serve`'s own
#: ~~pair~~ three**, and the ONLY endings that mark an audience SERVED.
#: ~~Both leave `notice_active`~~ **Two leave `notice_active` and one,
#: `dispatch_expired` (#483, design A, the founder's decision of 2026-11-24),
#: leaves `dispatching`** (the `_ACTS` table above says so), which is what
#: makes the marking true: a notice at `notice_active` ~~has~~ **or
#: `dispatching` has** DISPATCHED. SERVED is that lifecycle fact and never
#: reach; who was reached at a clock's end is its seal's `reached_at_end`, and
#: everyone else signed is owed a last inch. The draft-side terminals
#: (`withdrawn`, `rejected`) are deliberately absent — §5.9 B-4: they
#: terminate the DRAFT, never the audience obligation.
_SERVES = frozenset({"notice_resolved", "expired", "dispatch_expired"})
_TERMINAL_BASES = frozenset(b.value for b in TERMINALS)
_LOG = logging.getLogger(__name__)

#: Issue #844: when a clock-ended dispatch (`dispatch_expired`) serves its
#: audience slot but its signed audience cannot be read, the last-inch sweep
#: cannot open per-person tasks for it. Open a notice-naming card escalation
#: task in the same transaction so the card is held and the notice is named on
#: the signed-in console (`/holds` and `/stale`), never silently closed over.
UNREADABLE_AUDIENCE_KIND_PREFIX = "dispatch_expired_unreadable_audience:"


def unreadable_audience_kind(notice_id) -> str:
    """Canonical `spine.escalation_tasks.kind` for an unreadable clock-ended
    dispatch. Carries only the canonical notice UUID, never a person or
    untrusted artifact text."""
    return f"{UNREADABLE_AUDIENCE_KIND_PREFIX}{uuid.UUID(str(notice_id))}"


#: PostgreSQL `uuid_in` syntax (excluding Python-only forms such as
#: `urn:uuid:...`, nested `{{{...}}}`, and misplaced hyphens, which Python's
#: `uuid.UUID()` normalizes away while PostgreSQL's raw `::uuid` cast rejects).
_PG_UUID_RE = re.compile(
    r"^(?:"
    r"(?:[0-9a-fA-F]{32}|[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12})"
    r"|\{(?:[0-9a-fA-F]{32}|[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12})\}"
    r")\Z"
)


def _parse_snapshot_id(snapshot_ref) -> str | None:
    """Validate that an approval artifact's `snapshot_id` is a PostgreSQL-
    accepted UUID string and return it raw so PostgreSQL casts the exact
    stored text, or None when missing, non-string, or malformed."""
    if not isinstance(snapshot_ref, str) or not _PG_UUID_RE.match(snapshot_ref):
        return None
    return snapshot_ref


def _validated_trace_reason_refs(
        traces, *, recipient_count: int) -> tuple[bool, list[list[str]]]:
    """Validate that a snapshot's `inclusion_traces` can be read by
    `send._signed_audience` and `restore_reach._high_need` without refusing or
    silently dropping signed people. Returns `(readable, per_trace_raw_refs)`."""
    if not isinstance(recipient_count, int) or isinstance(recipient_count, bool):
        return False, []
    if not isinstance(traces, list):
        return False, []
    if len(traces) != recipient_count:
        return False, []
    per_trace: list[list[str]] = []
    for trace in traces:
        if not isinstance(trace, dict):
            return False, []
        if "high_need" not in trace or type(trace["high_need"]) is not bool:
            return False, []
        raw_refs = trace.get("reason_refs")
        if not isinstance(raw_refs, list) or not raw_refs:
            return False, []
        refs: list[str] = []
        for ref in raw_refs:
            if not isinstance(ref, str) or not _PG_UUID_RE.match(ref):
                return False, []
            refs.append(ref)
        per_trace.append(refs)
    return True, per_trace


def _signed_audience_readable(conn, cur, *, tenant_id: str,
                              approval_id) -> bool:
    """Whether a clock-ended dispatch's signed audience and high-need traces
    can be resolved by the last-inch sweep (`restore_reach.py`). Runs inside a
    savepoint so a malformed record cannot abort `_end_notice`'s transaction;
    re-raises if the connection itself died."""
    if approval_id is None:
        return False
    try:
        with conn.transaction():
            cur.execute(
                "SELECT a.artifact->>'snapshot_id' "
                "FROM spine.approvals a "
                "WHERE a.tenant_id = %s AND a.approval_id = %s",
                (tenant_id, approval_id))
            row = cur.fetchone()
            if row is None:
                return False
            snapshot_ref = _parse_snapshot_id(row[0])
            if snapshot_ref is None:
                return False
            cur.execute(
                "SELECT inclusion_traces, recipient_count "
                "FROM spine.impact_snapshots "
                "WHERE tenant_id = %s AND snapshot_id = %s::uuid",
                (tenant_id, snapshot_ref))
            snap = cur.fetchone()
            if snap is None:
                return False
            traces, recipient_count = snap
            ok, per_trace = _validated_trace_reason_refs(
                traces, recipient_count=recipient_count)
            if not ok:
                return False
            if not per_trace:
                return True
            all_refs = sorted({ref for refs in per_trace for ref in refs})
            cur.execute(
                "SELECT membership_id::text, member_ref "
                "FROM spine.memberships "
                "WHERE tenant_id = %s AND membership_id = ANY(%s::uuid[]) "
                "UNION "
                "SELECT dep_id::text, member_ref "
                "FROM spine.declared_dependencies "
                "WHERE tenant_id = %s AND dep_id = ANY(%s::uuid[])",
                (tenant_id, all_refs, tenant_id, all_refs))
            ref_to_members: dict[str, set[str]] = {}
            for ref_id, member_ref in cur.fetchall():
                ref_to_members.setdefault(ref_id, set()).add(member_ref)
            resolved_people: set[str] = set()
            for refs in per_trace:
                trace_people: set[str] = set()
                for ref in refs:
                    trace_people.update(
                        ref_to_members.get(str(uuid.UUID(ref)), ()))
                if len(trace_people) != 1:
                    return False
                resolved_people.update(trace_people)
            return len(resolved_people) == recipient_count
    except Exception:
        if getattr(conn, "closed", False):
            raise
        return False


def complete_protect(cur, *, tenant_id: str, card_id) -> bool:
    """`guiding → protect_complete` when THE PROTECT-DISCHARGE LAW holds over
    the card's REAL rows (ARCHITECTURE §5.9, cures FX-1; D-6): a ratified
    audience exists, NONE is still `unserved` — each was SERVED by a notice's
    honest end or DISCHARGED by a named human's seal — and no notice is in
    flight. `cur` rides the caller's transaction, whose session tenant the
    caller has asserted. Returns whether the card moved. It seals nothing:
    `protect_complete` is INTERNAL in the statespec, and the serve and
    discharge seals that ended each obligation are its record.

    ~~**THE ROW CLAUSES RIDE IN THE COMPARE-AND-SWAP, NOT IN A `CardState`.**
    `route/apply.py::commit_action` evaluates guards on a default-axes
    fiction, where `obligations_met` is `all()` over nothing. … one
    statement carrying the clauses is smaller, and atomic …~~ **R-1
    (2026-09-24, door 4471 A3): it rides the engine, which now reads the
    real card.** `commit_action` locks the card, hydrates every slot and
    notice, and asks the statespec's own `protect_complete` guard of them;
    the check-then-write is safe under that lock because every act that
    puts a notice in flight (`record_approval`, the confession) or seats a
    slot takes the same lock first, so nothing goes live in the gap. **The
    one strengthening stays, as the engine's `belt=`:** a RATIFIED slot
    must exist (door 4450: `all()` over none is the vacuity itself, and a
    zero-slot estimate ends by `no_impact_determination`, a named operator's
    act). A refusal is `False`, and the engine raises it only after its own
    savepoint has closed, so the caller's transaction keeps the lock — the
    second of two evaluators still waits for the first to commit.

    **NEVER ON DRAFT DISPOSAL.** A withdrawn or rejected draft ends the
    DRAFT (§5.9 B-4), ~~so the only callers are the acts that END an
    obligation: `_end_notice` on `_SERVES`, and — by D-6 —
    `protect.py::discharge_audience`, which does not call this yet.~~
    **and still never completes a card on its own account (U11f, doors
    4450 A3/A4): the callers are now `_end_notice` after EVERY ending and
    `protect.py::discharge_audience`.** ~~The statement~~ **The guard (R-1)**
    carries the whole law,
    so evaluating after a disposal is safe: a draft-side ending moves no
    audience and no flight, and completes only a card whose law was already
    met. And it is needed: a recall (`withdraw_approved`, approved →
    withdrawn) serves nobody yet can take the LAST notice out of flight —
    the act that makes the law true over obligations already ended.
    """
    try:
        commit_action(cur.connection, tenant_id, card_id, "protect_complete",
                      None, belt=lambda s: len(s.audiences) > 0)
    except ActionRefused:
        return False
    return True


def _end_notice(conn, *, tenant_id: str, notice_id: str, actor_ref: str,
                reason: str, act: str,
                actor_type: str = "human", require_due: bool = False,
                due_before=None) -> dict:
    literal, from_states, to_state, rows_may_exist, supersedes_approval = \
        _ACTS[act]
    if not has_visible_character(actor_ref):
        raise ValueError(
            f"a notice is {act}d by a NAMED human — an ending signed by "
            "nobody is a false record of who was in the loop")
    if not has_visible_character(reason):
        raise ValueError(
            f"{act} carries its reason: an ending nobody can explain is "
            "an ending nobody can appeal")
    with conn.transaction():
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            # PR-38: retain the parent before taking any child write lock.
            # The locator is revalidated; the CAS still owns lawful state
            # refusal and the missing notice still raises LookupError.
            lock_notice_parent(cur, tenant_id=tenant_id, notice_id=notice_id)
            # THE CAS DISCIPLINE: move only from a lawful state, refuse
            # with the actual state in the error otherwise — the same
            # shape every mover in this package uses.
            cur.execute(
                "UPDATE spine.notices SET state = %s "
                "WHERE tenant_id = %s AND notice_id = %s "
                "AND state = ANY(%s) "
                # THE SWEEPER'S CAS RE-CHECKS THE CLOCK IT SWEPT ON (#483):
                # the worker's own clock for an active notice when one is
                # passed (`due_before`, Q-35's rule, as before), and the
                # database's clock, inclusively, for everything else — always
                # for a dispatching notice, because the activation and the
                # wire handoff it races read that clock too.
                + (("AND expiry IS NOT NULL AND expiry < %s "
                    if due_before is not None else
                    "AND expiry IS NOT NULL AND expiry <= clock_timestamp() ")
                   if require_due else "")
                + "RETURNING card_id, approval_id, expiry",
                (to_state, tenant_id, notice_id, list(from_states))
                + ((due_before,) if require_due and due_before is not None
                   else ()))
            row = cur.fetchone()
            if row is None:
                cur.execute("SELECT state, expiry FROM spine.notices WHERE "
                            "tenant_id = %s AND notice_id = %s",
                            (tenant_id, notice_id))
                got = cur.fetchone()
                if got is None:
                    # NOT FOUND (or cross-tenant / RLS-hidden) is a distinct
                    # fact from a wrong-state refusal: LookupError so an acting
                    # route can answer the flat 404 the sibling reads use, and
                    # never leak "exists but wrong state" for an id the seat
                    # cannot see. The CAS (below) still owns the wrong-state
                    # refusal, which stays a ValueError.
                    raise LookupError(
                        f"no notice {notice_id!r} is readable in this tenant")
                if require_due and got[0] in from_states:
                    raise ValueError(
                        f"notice {notice_id!r} has no due expiry on the "
                        "sweeper's clock")
                raise ValueError(
                    f"notice {notice_id!r} cannot be {act}d: it is "
                    f"{got[0]!r} and {act} moves only "
                    f"from {'/'.join(from_states)} — the statespec's own "
                    "edge, not a preference")
            card_id, prior_approval_id, original_expiry = row
            if supersedes_approval:
                # SUPERSEDE THE SEALED APPROVAL (founder ruling 2026-08-12):
                # clear approval_id on the now-terminal row so it no longer
                # points at a live approval (0004's approval_before_flight
                # CHECK permits NULL once state is terminal), and carry the
                # superseded id into the withdrawal event below — the approval
                # row and its notice.approved event are INSERT-only and STAND.
                cur.execute(
                    "UPDATE spine.notices SET approval_id = NULL "
                    "WHERE tenant_id = %s AND notice_id = %s",
                    (tenant_id, notice_id))
            if not rows_may_exist:
                # §5.9 B-4: a DRAFT-side terminal. If delivery rows exist,
                # something already sent on this notice's authority and
                # the draft-side act would rewrite history.
                cur.execute("SELECT count(*) FROM "
                            "spine.delivery_projections WHERE "
                            "tenant_id = %s AND notice_id = %s",
                            (tenant_id, notice_id))
                if cur.fetchone()[0] != 0:
                    raise ValueError(
                        f"notice {notice_id!r} has delivery rows: {act} "
                        "is a draft-side terminal and cannot end a "
                        "notice that reached people — the audience "
                        "obligation is never terminated by it")
            # THE HELD-ROW HALF, same transaction: every still-queued row
            # ends with the notice — withdrawn before sending, its reason
            # on the row (0077's edge). `sending` rows are NOT touched:
            # the wire may already hold their bytes, and their outcome
            # arrives on its own honest path.
            withdrawn = 0
            if rows_may_exist:
                # Per-row endings, SEALED per row — the declaration_revoked
                # precedent's BOTH halves (the first version took the state
                # half and dropped the seal half, leaving the chain an
                # aggregate count while the projection knew 400 names). The
                # row keeps its hold reason AND gains its ending; the clock
                # moves, because a row that ends at 05:00 must not read as
                # withheld at dispatch.
                cur.execute(
                    "UPDATE spine.delivery_projections SET "
                    "state = 'endpoint_suppressed', "
                    "detail = COALESCE(detail || ' — ', '') || %s, "
                    "updated_at = now() "
                    "WHERE tenant_id = %s AND notice_id = %s "
                    "AND state = 'queued' "
                    "RETURNING recipient_ref, channel",
                    (f"notice {act}d: never sent — {reason.strip()}",
                     tenant_id, notice_id))
                ended = cur.fetchall()
                withdrawn = len(ended)
                for member_ref, channel in ended:
                    cur.execute(
                        "INSERT INTO spine.event_staging (tenant_id, "
                        "card_id, literal, payload) VALUES (%s,%s,"
                        "'delivery.endpoint_suppressed',%s)",
                        (tenant_id, card_id, json.dumps({
                            "notice_id": str(notice_id),
                            "member_ref": member_ref,
                            "channel": channel,
                            "why": f"notice_{act}d",
                            # the held-row ending carries the SAME actor as
                            # the notice ending — a sweeper-expired notice's
                            # withdrawn rows are the system job's act, not a
                            # human's.
                            "_actor": {"type": actor_type,
                                       "ref": actor_ref.strip()}})))
            # ── THE AUDIENCE'S OWN END, AT LAST — the statespec's `_serve`,
            # performed (THE LAST MILE, 2026-08-30). `model.py::_serve` has
            # always said that a notice reaching its honest lifecycle end
            # marks its audience SERVED, and this module's header used to
            # decline it: *"nothing reads it today, and writing it deserves
            # its own measured slice"*. ~~Both halves of that deferral are
            # now false. It IS read — `obligations_met` is a clause of
            # `terminals_unblocked`, so an audience left `unserved` after
            # the notice that served it resolved is a card that can never
            # close.~~ **ONE half was (corrected 2026-08-30, the door's F4;
            # the header carries the whole argument).** `obligations_met`
            # reads `CardState.audiences`, which NO production path
            # hydrates, so that clause is vacuous and reads nothing. What
            # DOES read the column is this arc's own
            # `console/holds.py` — the first reader it has ever had — where
            # every `unserved` slot renders to a named operator as a
            # standing hold with an act beneath it. And the stated risk was
            # MEASURED before this line was written: `spine.audiences`
            # carries no ~~trigger~~ **USER-DEFINED trigger**, no
            # signed-immutability law, no INSERT-only rule anywhere in
            # 0003–0123 — only the `discharge_is_sealed` CHECK, which binds
            # the DISCHARGED status alone and does not reach this one.
            # (0047's table-agnostic `spine.harden_graph_ri()` DOES reach
            # this table; it hardens RI triggers and constrains no status
            # word — F11.)
            #
            # `status = 'unserved'` in the predicate is the whole guard: a
            # DISCHARGED audience — a named human's own ruling, sealed with
            # their name (`protect.py`) — is never quietly re-spelled as
            # something a machine served. Only the ~~two~~ three honest
            # lifecycle ends reach here (`dispatch_expired` since #483's
            # design A); the draft-side terminals terminate the
            # DRAFT, never the audience obligation (§5.9 B-4).
            if to_state in _SERVES:
                cur.execute(
                    "UPDATE spine.audiences a SET status = 'served' "
                    "FROM spine.notices n "
                    "WHERE n.tenant_id = a.tenant_id "
                    "  AND n.card_id = a.card_id "
                    "  AND n.audience_idx = a.audience_idx "
                    "  AND n.tenant_id = %s AND n.notice_id = %s "
                    "  AND a.status = 'unserved'",
                    (tenant_id, notice_id))
            # ── AND THE LAW, after EVERY ending (D-6; U11f, door 4450 A4 —
            # not only `_SERVES`): if nothing is owed and nothing is in
            # flight, the protect track completes — same transaction, over
            # the rows this very act just wrote. A disposal cannot fake it
            # (the statement reads obligations, never drafts); a recall that
            # lands the last notice out of flight is what completes.
            complete_protect(cur, tenant_id=tenant_id, card_id=card_id)
            payload = {
                "notice_id": str(notice_id),
                "actor_ref": actor_ref.strip(),
                "reason": reason.strip(),
                "held_rows_withdrawn": withdrawn,
                "_actor": {"type": actor_type, "ref": actor_ref.strip()},
            }
            if require_due:
                # No `served` word (#483, design A): main's seal never
                # carried one, both sweeper ends serve, and beside
                # `reached_at_end: []` it would read as reach.
                payload.update({"from_state": from_states[0],
                                "to_state": to_state,
                                "expiry": original_expiry.isoformat()})
            if to_state == "dispatch_expired":
                # **THE REACH THIS END PROVES, SEALED WITH THE END (#483).**
                # Read under the parent lock this act holds. Every move that
                # can put a row AT the bar takes the same lock (`send._move`
                # with its notice): ~~the wire's answer in a drive,
                # `record_dlr` (so every delivery report and ESP event), and
                # `reconcile_ambiguous`'s accept.~~ since #512 (ruling 161)
                # that is `record_dlr` alone (every carrier report and ESP
                # event); the wire's answer in a drive and the reconcile's
                # accept land at `dispatched`, below the bar, and still take
                # the lock, so the record's order is the lock's. So
                # no such move lands
                # between this read and the end. Two moves take no parent
                # lock, and neither can make this seal untrue:
                # `mark_ambiguous` moves `sending → outcome_ambiguous`, a row
                # this end neither withdraws nor counts as reach; the resend
                # (`_resend_on_ambiguity`, and 0130's trigger) takes a share
                # lock on the notice row only, which this end's lock on that
                # row still orders. Only the rows at the bar NOW are proof
                # of reach; an answer that lands after this end is recorded
                # as the fact it is and proves nothing about it
                # (`restore_reach.py`, `_REACH_PROVEN`). Delivery ids, never
                # people.
                from packages.spine.notify.restore_reach import _REACHED
                cur.execute(
                    "SELECT delivery_id::text FROM "
                    "spine.delivery_projections WHERE tenant_id = %s "
                    "AND notice_id = %s AND state = ANY(%s) "
                    "ORDER BY delivery_id",
                    (tenant_id, notice_id, list(_REACHED)))
                payload["reached_at_end"] = [r[0] for r in cur.fetchall()]
                # **FAIL CLOSED ON AN UNREADABLE SIGNED AUDIENCE (#844).**
                # Design A serves the audience slot at this end so every
                # unreached person is carried by a last-inch follow-up. When
                # the signed audience pointer or traces cannot be read, the
                # last-inch sweep opens no per-person task; holding the card
                # with a notice-naming escalation task in this same
                # transaction ensures the notice is named on `/holds` and
                # `/stale` and no terminal closes the card over unseen people.
                if not _signed_audience_readable(
                        conn, cur, tenant_id=tenant_id,
                        approval_id=prior_approval_id):
                    cur.execute(
                        "SELECT base FROM spine.cards "
                        "WHERE tenant_id = %s AND card_id = %s",
                        (tenant_id, card_id))
                    card_row = cur.fetchone()
                    if card_row is not None and card_row[0] not in _TERMINAL_BASES:
                        open_task(
                            cur, tenant_id=tenant_id, card_id=str(card_id),
                            kind=unreadable_audience_kind(notice_id))
                    _LOG.error(
                        "expired dispatch %s has an unreadable signed "
                        "audience; card %s flagged for operator review",
                        notice_id, card_id)
            if supersedes_approval:
                # THE WITHDRAWAL POINTS BACK (founder ruling 2026-08-12): the
                # record reads "approved (via this approval_id), then withdrawn
                # by this human for this reason". from_state marks it as the
                # approved-side withdrawal, not a draft one, so the sealed
                # record distinguishes the two even though both seal
                # notice.withdrawn (the vocabulary door's PREFER-reuse).
                payload["from_state"] = from_states[0]
                payload["superseded_approval_id"] = (
                    str(prior_approval_id) if prior_approval_id else None)
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, %s, %s)",
                (tenant_id, card_id, literal, json.dumps(payload)))
    out = {"notice_id": str(notice_id), "state": to_state,
           "held_rows_withdrawn": withdrawn}
    if supersedes_approval:
        out["superseded_approval_id"] = (
            str(prior_approval_id) if prior_approval_id else None)
    return out


def resolve_notice(conn, *, tenant_id: str, notice_id: str, actor_ref: str,
                   reason: str) -> dict:
    """notice_active → notice_resolved: the incident is over and a named
    human says so, with the reason on the record. Still-held rows end
    with it — withdrawn, never sent, never stranded."""
    return _end_notice(conn, tenant_id=tenant_id, notice_id=notice_id,
                       actor_ref=actor_ref, reason=reason, act="resolve")


def expire_notice(conn, *, tenant_id: str, notice_id: str, actor_ref: str,
                  reason: str) -> dict:
    """notice_active → expired: the notice's window ended. Human-actored
    (Q-35 asks whether a sweeper may enforce the human's own clock)."""
    return _end_notice(conn, tenant_id=tenant_id, notice_id=notice_id,
                       actor_ref=actor_ref, reason=reason, act="expire")


def withdraw_notice(conn, *, tenant_id: str, notice_id: str,
                    actor_ref: str, reason: str) -> dict:
    """draft/pending_approval → withdrawn: the drafter abandons
    pre-approval. Refuses if any delivery row exists — §5.9 B-4
    terminates the draft, never the audience obligation."""
    return _end_notice(conn, tenant_id=tenant_id, notice_id=notice_id,
                       actor_ref=actor_ref, reason=reason, act="withdraw")


def reject_notice(conn, *, tenant_id: str, notice_id: str, actor_ref: str,
                  reason: str) -> dict:
    """draft/pending_approval → rejected: the approver declines, with the
    reason the covenant owes the drafter. Since D-081 the from-states are
    the SIGNATURE's — the machine drafts, so refusing to sign a MACHINE's
    draft is precisely what "the approver declines" means, and the seat's
    two exits finally leave from the same place."""
    return _end_notice(conn, tenant_id=tenant_id, notice_id=notice_id,
                       actor_ref=actor_ref, reason=reason, act="reject")


def withdraw_from_approved_notice(conn, *, tenant_id: str, notice_id: str,
                                  actor_ref: str, reason: str) -> dict:
    """approved → withdrawn: a NAMED HUMAN ends an approved-but-undispatched
    notice (safety fork #1, founder ruling 2026-08-12). Before this act, an
    approval was unrecallable — a wrong one flew and only another confession
    could answer it. Here the approval is SUPERSEDED (approval_id cleared,
    the superseded id carried into the withdrawal event) while the approval
    event itself STANDS: the record shows "approved by X, then withdrawn by Y
    for reason Z". Refuses a notice that is not 'approved' (the CAS), a blank
    withdrawer, and a blank reason; raises LookupError for a notice this
    tenant cannot see. The withdrawer is the acting route's session-witnessed
    operator, never a body field."""
    return _end_notice(conn, tenant_id=tenant_id, notice_id=notice_id,
                       actor_ref=actor_ref, reason=reason,
                       act="withdraw_approved")


def expire_due_notices(conn, *, tenant_id: str, now=None,
                       errors: list[dict] | None = None,
                       activated: list[dict] | None = None) -> list[dict]:
    """Q-35, ruled 2026-08-08: a SWEEPER MAY expire a notice on the clock
    a human already set. The expiry timestamp is itself a named human's
    act (set at dispatch, §5.6's triad); a sweeper ending the notice when
    that clock passes is the human's own decision arriving on time, and a
    notice that stays "active" past its own printed expiry is its own small
    dishonesty (the D6 door's Q-35 wire half: an un-swept notice's held rows
    would otherwise still drive at the next release).

    The actor is the SYSTEM JOB — ratified vocabulary (0002:
    'human','ai_run','system_job'), never a fifth word — and the reason
    says it was the notice's own signed expiry. Each expiry is the SAME
    ending act as a hand expiry (`expire_notice`'s machinery): the held rows
    end with the notice.

    **TWO ENDINGS, EACH ON THE CLOCK IT RACES (#483).** An active notice
    ends `expired` (served) when its expiry is before `now`, the worker's
    own wall clock (`worker._expire` passes it; Q-35's rule, unchanged; with
    no `now`, the database's clock decides, inclusively). A `dispatching`
    notice whose expiry reaches the DATABASE's clock, inclusively
    (`expiry <= clock_timestamp()`), ends `dispatch_expired` (~~unserved~~
    **served, as `expired` is — #483's design A, the founder's decision of
    2026-11-24 —** every person it did not reach owed a human's last inch)
    whatever `now` says:
    the activation and the wire handoff it races read that clock
    (`dispatch.NOTICE_UNEXPIRED`), so under the notice's parent lock the
    sweep, the activation and a handoff cannot both win. Each end re-checks
    its own clock in its CAS. Each failure is logged and appended to
    `errors` when supplied, so a bad notice cannot starve later ones or read
    as an unqualified clean sweep.

    **AN ACTIVATION THAT HELD THE LOCK FIRST IS NOT A FAILURE (#483).** The
    read above takes no lock. An activation admitted before the expiry (its
    own CAS reads the same clock, under the parent lock) may commit after
    this read: the end then finds the notice `notice_active`, not
    `dispatching`, and its CAS refuses. Nothing is wrong: the notice is
    active and ends on its own clock at a later sweep. It is appended to
    `activated` when supplied and logged as what it is, never counted as an
    error. Every other refusal is still an error.
    """
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT notice_id, state, expiry FROM spine.notices "
            "WHERE tenant_id = %(t)s AND expiry IS NOT NULL AND ("
            "  (state = 'notice_active' AND CASE WHEN %(now)s::timestamptz "
            "     IS NULL THEN expiry <= clock_timestamp() "
            "     ELSE expiry < %(now)s::timestamptz END) "
            "  OR (state = 'dispatching' AND expiry <= clock_timestamp())) "
            "ORDER BY expiry, notice_id", {"t": tenant_id, "now": now})
        due = cur.fetchall()
    expired = []
    for notice_id, state, expiry in due:
        dispatching = state == "dispatching"
        try:
            expired.append(_end_notice(
                conn, tenant_id=tenant_id, notice_id=str(notice_id),
                actor_ref="notify.expiry_sweeper",
                reason=(f"the notice's own expiry {expiry.isoformat()} passed "
                        "— a human set this clock at dispatch and the sweeper "
                        "enforces it"),
                act="dispatch_expire" if dispatching else "expire",
                actor_type="system_job", require_due=True,
                due_before=None if dispatching else now))
        except Exception as exc:
            # A second sweeper may have read the same due row before this
            # one's parent lock was acquired. Once the winner commits, the
            # losing CAS sees a terminal. That is an idempotent race, not a
            # malformed notice or an operator refusal.
            if isinstance(exc, ValueError):
                with conn.cursor() as cur:
                    cur.execute("SELECT state FROM spine.notices WHERE "
                                "tenant_id = %s AND notice_id = %s",
                                (tenant_id, notice_id))
                    latest = cur.fetchone()
                if latest and latest[0] in ("expired", "dispatch_expired"):
                    continue
                if dispatching and latest and latest[0] == "notice_active":
                    _LOG.info("notice %s became active before its end "
                              "reached it; it ends on its own clock at a "
                              "later sweep", notice_id)
                    if activated is not None:
                        activated.append({"notice_id": str(notice_id),
                                          "state": "notice_active"})
                    continue
            # A malformed notice cannot starve the rest of this campus.
            _LOG.exception("expiry refused notice %s; continuing", notice_id)
            if errors is not None:
                errors.append({"notice_id": str(notice_id),
                               "code": type(exc).__name__})
    return expired


# ── RULING 118 (2026-09-25): THE ZERO-AUDIENCE REST ─────────────────────────
#: *"A card whose audience count is zero after `protect_complete` rests as
#: `resolved_pending_proof` only when no draft is armed and no recall is in
#: flight; otherwise it stays active and says why"*. The two reasons, in the
#: machine voice, keyed by the notice state whose rail item is still live.
#: "Armed" is this tree's word for a `notice.dispatch` item on §5.7's rail
#: (`worker.py::_arm_approved`); live is `pending` or `claimed` — not yet
#: executed, not ended. A `pending_approval` notice was approved, armed, then
#: returned to the seat (`reassess.py`'s retouch): a DRAFT ARMED, which flies
#: on that item the moment a human signs it again. A `withdrawn` or
#: `rejected` notice had its approval superseded — the recall's own edge
#: (`withdraw_approved`), or a refusal after the retouch: a RECALL IN FLIGHT
#: until the rail lets its item go (`complete_recalls`, below).
_REST_REASON = {"pending_approval": "draft_armed",
                "withdrawn": "recall_in_flight",
                "rejected": "recall_in_flight"}
REST_HOLDS = ("draft_armed", "recall_in_flight")


def rest_holds(cur, *, tenant_id: str, card_id) -> list[dict]:
    """What holds a card AT THE REST GATE — `(active, verified_resolved,
    protect_complete)` — whose protection reached NOBODY (no audience slot
    `served`, every obligation discharged or none seated) from resting:
    each of its notices in one of `_REST_REASON`'s states (all outside the
    model's flight set) whose rail item is still live, as
    `{notice_id, state, reason}`. Empty for a card any slot of which was
    served — the ruling is the zero-audience card's alone — and for a card
    off the gate, which is not resting for a reason the four clauses (or
    the resolve track) already name (door 4613 A5). The terminal organ
    decides by this and `console/holds.py` shows it, so the hold and its
    reason are one read.

    The statespec has no rail axis, so this is a store-side clause beside
    `resolve_pending_proof`'s guard (the `belt=` precedent): it refuses
    more than the model, never less."""
    assert_session_tenant(cur, tenant_id)
    cur.execute(
        "SELECT n.notice_id::text, n.state FROM spine.notices n "
        "WHERE n.tenant_id = %s AND n.card_id = %s AND n.state = ANY(%s) "
        "AND EXISTS (SELECT 1 FROM spine.cards c "
        "  WHERE c.tenant_id = %s AND c.card_id = n.card_id "
        "    AND c.base = 'active' AND c.resolve = 'verified_resolved' "
        "    AND c.protect = 'protect_complete') "
        "AND NOT EXISTS (SELECT 1 FROM spine.audiences a "
        "  WHERE a.tenant_id = %s AND a.card_id = n.card_id "
        "    AND a.status = 'served') "
        "AND EXISTS (SELECT 1 FROM spine.outbox o "
        "  WHERE o.tenant_id = %s AND o.side_effect_type = 'notice.dispatch' "
        "    AND o.payload_ref->>'notice_id' = n.notice_id::text "
        "    AND o.state IN ('pending', 'claimed')) "
        "ORDER BY n.created_at, n.notice_id",
        (tenant_id, card_id, sorted(_REST_REASON), tenant_id, tenant_id,
         tenant_id))
    return [{"notice_id": n, "state": s, "reason": _REST_REASON[s]}
            for n, s in cur.fetchall()]


def complete_recalls(conn, *, tenant_id: str) -> int:
    """A recall reaches the rail: every PENDING `notice.dispatch` item whose
    notice's approval was superseded ends `dead_letter`, stamped. Returns how
    many. Such an item can never fly — `current_epoch` refuses a notice that
    is not `approved`, and nothing leaves `withdrawn` or `rejected` — so
    until this every beat's drain tried it and the claim refused it,
    forever, and a zero-audience card waiting on it never rested (ruling
    118). The terminal organ runs it, per tenant, before it reads the gate
    — never gated on the SMS seam, so a campus with no seam still completes
    a recall (door 4613 A3, its D5).

    `pending` only. A `claimed` item is a dispatcher's lease, possibly at
    the wire: its own fence refuses the superseded approval and releases it
    (`dispatch.py::_release`), and the next pass ends it here. A draft's arm
    (`pending_approval`) is never ended: a human may sign it again, and
    0097's one-item-per-notice index would then leave it no rail.

    ponytail: `dead_letter` is 0002's only never-delivered word, so a
    recalled item shares it with a failing one until the §8.1 page surface
    needs them apart (a `superseded` state is a migration); a claim whose
    dispatcher died is never released (dispatch.py's named no-reaper gap),
    so its recall stays in flight and says so."""
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "UPDATE spine.outbox o SET state = 'dead_letter', "
            "dead_lettered_at = now() FROM spine.notices n "
            "WHERE o.tenant_id = %s AND n.tenant_id = %s "
            "AND o.side_effect_type = 'notice.dispatch' "
            "AND o.state = 'pending' "
            "AND n.notice_id::text = o.payload_ref->>'notice_id' "
            "AND n.state = ANY(%s)",
            (tenant_id, tenant_id,
             sorted(s for s, r in _REST_REASON.items()
                    if r == "recall_in_flight")))
        return cur.rowcount
