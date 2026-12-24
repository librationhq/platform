"""§5.9's TRIAGE EXITS — the two doors out of `triage_review`, and the
first hands this machine has ever had on a card.

**WHY THIS FILE EXISTS.** Until 2026-08-27 no route anywhere moved a card
out of ANY base state. Every card the mind could not finish — and, since
D-137's two-phase landing, very nearly every card at production latency —
went to `triage_review` and stopped there forever. `walk.py` said so in
its own voice: *"a NAMED HUMAN ratifies it (`operator_ratify`) **on a
triage surface that does not exist yet.**"* This is that surface's half
below the API. The Vision's six verbs are *report, understand, route, fix,
guide, prove*; three of them could not complete, and the seam was here.

**THE ACT IS THE HUMAN'S, THE ROUTING IS THE MACHINE'S — and that split
is the statespec's, not a convenience.** `operator_ratify` moves
`triage_review → triaged` and NOTHING further: §5.9 models
`triaged → active` as its own transition, performed by
`route/apply.py::route_card` against the campus calendar (which seat is
answering *now*). So a named human ratifies the CLAIMS the mind could not
reach, and the deterministic graph resolves the OWNER — E6.1's ladder
ending exactly where it says it ends: *"ratified (a named human owned
it)"*. The worker's beat carries a ratified card onward.

**NOTHING HERE INVENTS A TRANSITION, A LITERAL, OR A ROW SHAPE.** Both
acts and both literals were law before this file existed —
`statespec/model.py` declares `operator_ratify` and `early_not_campus`
with their guards and effects, and `REFINEMENT` already maps them to
`claim.ratified` and `report.dispositioned`. The state change is computed
by the statespec's own effect function, through the same
`commit_action` engine routing uses, so there is no second copy of the
state machine here.

**THE PAYLOAD SEALS TO THE CHAIN AND NOWHERE ELSE — founder ruling,
THE THIRTEENTH COUNCIL (2026-08-27), ruling ②.** `spine.assertion_
ratifications` exists but its FK points at `spine.approvals`, which is
notice-shaped (`rendering_hash` and `artifact` both NOT NULL); a triage
ratification has neither a rendering nor an audience artifact.
`store/fold.py:55` refused to guess a row shape nobody had specified, and
that refusal was right. So the ratified claims, the ratifier and the
reason ride in the event's own payload — the `workorder/store.py`
precedent, which seals straight into `event_staging` and consults
`REFINEMENT` zero times. The chain IS the record; a queryable projection
may follow later if a read ever needs one.
"""
from __future__ import annotations

from contextlib import contextmanager
from unittest.mock import Base as _MockBase
import uuid

try:
    from psycopg.pq import TransactionStatus as _PgTransactionStatus
    _PG_TX_IDLE = _PgTransactionStatus.IDLE
    _PG_TX_INTRANS = _PgTransactionStatus.INTRANS
except ImportError:  # pragma: no cover — stdlib-only zero-DB test runs
    _PgTransactionStatus = None
    _PG_TX_IDLE = None
    _PG_TX_INTRANS = None

from packages.spine.notify.correction import active_correction_holds
from packages.spine.reasons import (
    require_canonical_uuid,
    require_visible_single_line,
)
from packages.spine.route.apply import ActionRefused, _action, commit_action
from packages.spine.statespec.model import REFINEMENT, Base, CardState
from packages.spine.tenancy import assert_session_tenant

#: U4's ratified vocabulary (`understand/contracts.py`) — restated at this
#: boundary for the reason every sibling restates its column's: a value the
#: statespec's consumers cannot read must come back as a refusal that says
#: so, never as a row nobody can act on.
URGENCIES = ("routine", "elevated", "urgent", "critical")


_MISSING = object()


def _is_mock_sentinel(value: object) -> bool:
    return issubclass(type(value), _MockBase)


def _safe_canonical_uuid(value: object, *, field: str) -> str:
    """Canonicalize UUID input without invoking untrusted `__repr__`, echoing
    raw invalid caller values, or crashing on uninitialized/out-of-range
    `uuid.UUID` objects (#3496, #3641)."""
    if type(value) is uuid.UUID:
        try:
            v_int = value.int
        except AttributeError:
            raise ValueError(
                f"{field} must be a valid UUID, got malformed UUID"
            ) from None
        if type(v_int) is not int or not (0 <= v_int < (1 << 128)):
            raise ValueError(
                f"{field} must be a valid UUID, got malformed UUID"
            )
        return str(uuid.UUID(int=v_int))
    if type(value) is not str:
        raise ValueError(
            f"{field} must be a valid UUID, got {type(value).__name__}"
        )
    try:
        return require_canonical_uuid(value, field=field)
    except ValueError:
        raise ValueError(
            f"{field} must be a valid UUID (hyphenated, 32-hex, or braced)"
        ) from None


def _flag_is_set(val: object) -> bool:
    """Fail-closed check for boolean/integer connection flags (`closed`, `broken`):
    admits only absent (`_MISSING`), genuine `unittest.mock.Base` sentinels,
    exact `False`, or exact `int` `0` (#3496, #3641)."""
    if val is _MISSING or _is_mock_sentinel(val):
        return False
    if type(val) is bool:
        return val is not False
    if type(val) is int:
        return val != 0
    return True


def _check_conn_usable(conn, *, action: str = "triage ratify"):
    """Single-read connection health preflight: fails closed on None, closed,
    broken, non-bool autocommit, missing/None info, spoofed mock-module objects,
    or unhealthy transaction_status before opening a transaction or cursor
    (#3319, #3496, #3641). Returns `(info, tx_status, autocommit)`."""
    if conn is None:
        raise RuntimeError(f"{action} refused: connection is None")
    if _flag_is_set(getattr(conn, "closed", _MISSING)):
        raise RuntimeError(f"{action} refused: connection is closed")
    if _flag_is_set(getattr(conn, "broken", _MISSING)):
        raise RuntimeError(f"{action} refused: connection is broken")
    autocommit = getattr(conn, "autocommit", _MISSING)
    if autocommit is not _MISSING and not _is_mock_sentinel(autocommit):
        if type(autocommit) is not bool:
            raise RuntimeError(
                f"{action} refused: connection autocommit state is invalid "
                f"({type(autocommit).__name__})"
            )
    info = getattr(conn, "info", _MISSING)
    if info is None:
        raise RuntimeError(f"{action} refused: connection info is None")
    tx_status = _MISSING
    if info is not _MISSING:
        tx_status = getattr(info, "transaction_status", _MISSING)
        if _is_mock_sentinel(info) and _is_mock_sentinel(tx_status):
            tx_status = None
        elif _PgTransactionStatus is not None:
            if not (
                type(tx_status) is _PgTransactionStatus
                and (tx_status is _PG_TX_IDLE or tx_status is _PG_TX_INTRANS)
            ):
                status_desc = (
                    tx_status.name
                    if type(tx_status) is _PgTransactionStatus
                    else type(tx_status).__name__
                )
                raise RuntimeError(
                    f"{action} refused: connection transaction_status is "
                    f"{status_desc} (expected IDLE or INTRANS)"
                )
    return info, tx_status, autocommit


def _safe_label(val: object) -> str:
    if type(val) is str:
        return repr(val)
    return f"<{type(val).__name__}>"


def _assert_conn_ready(conn, *, action: str) -> None:
    """Fail closed with `RuntimeError` when `conn` is None, closed, broken,
    missing info, or in an unhealthy transaction_status (#3319, #3496)."""
    _check_conn_usable(conn, action=action)


@contextmanager
def _read_snapshot(conn, *, action: str):
    """Wrap `autocommit=False, IDLE` pre-reads in `REPEATABLE READ, READ ONLY`
    with zero `IDLE -> INTRANS` leak while preserving caller `INTRANS` and
    `MagicMock` compatibility (#3319, #3496, #3641)."""
    _info, tx_status, autocommit = _check_conn_usable(conn, action=action)
    if (
        _PgTransactionStatus is not None
        and type(tx_status) is _PgTransactionStatus
        and tx_status is _PG_TX_IDLE
        and autocommit is False
    ):
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"
                )
            yield
        return
    yield


def _named(actor_ref: str, act: str) -> str:
    return require_visible_single_line(
        actor_ref,
        empty_message=(
            f"{act} needs a named human: E6.1's ladder ends at 'ratified — "
            "a named human owned it', and an unnamed ratification owns "
            "nothing"
        ),
        field="actor_ref",
    )


def _reasoned(reason: str, act: str) -> str:
    return require_visible_single_line(
        reason,
        empty_message=(
            f"{act} needs a recorded reason: a blank string is not a reason "
            "— it is the absence of one wearing the shape of a field"
        ),
        field="reason",
    )


def ratify(conn, *, tenant_id: str, card_id: str, issue_class: str,
           entity_ref: str, urgency: str, safety_adjacent: bool,
           actor_ref: str, reason: str) -> None:
    """`operator_ratify` — a named human completes the claims the mind
    could not, and the card leaves triage.

    The three ratified claims are exactly §5.1's three the pipeline could
    not close: U2's issue class, U3's ONE resolved entity, U4's urgency.
    They are what `route_card` consumes, so ratifying them is what makes
    the card routable.

    **`safety_adjacent` IS THE HUMAN'S, DELIBERATELY.** It is not a
    restatement of urgency: `notices.safety_adjacent` is the column Q-38's
    ratified carve-out reads, and it overrides a member's ROUTINE opt-out
    so a person in danger is still reached. A machine default of `False`
    here would silently un-reach exactly the people the carve-out exists
    for, so the person who owns the verdict declares it.

    Raises `ValueError` if the actor or reason is blank, or if the card is
    standing in a base §5.9 does not allow this act from; raises from
    `commit_action` if its CAS refuses — since F2 (2026-08-29) the card
    row's lock makes movement between the read and the write impossible
    for this act, so the CAS is the wall for every OTHER writer and the
    belt behind the lock here.

    **TWO LAWFUL BASES since 2026-08-29 (his ⌁, BOOK DELTAS 3 row 5):**
    `triage_review` — the mind asking for a human — and `triaged`, the
    unratified limbo his R-1 ruling gave a clock and no lever. From there
    the only acts were `early_not_campus` and `merge`, both gated behind
    the very escalation that clock opens. A human can now say "yes, this
    is ours, here is what it is, carry it on."

    **AND THE SECOND RATIFICATION SAYS SO — `claim.reratified`, his
    ruling 2026-08-29 on the road-walk door's F-T1; 0123 is the versioned
    schema act.** That widen made `TRIAGED → TRIAGED` a SELF-LOOP, and a
    compare-and-swap cannot refuse a self-loop: `UPDATE … SET
    base='triaged' … WHERE base='triaged'` returns rowcount 1. Driven live
    before this cure existed, on a throwaway database:

        after ratify #1: triaged ['claim.ratified']
        SECOND RATIFY SUCCEEDED (no refusal)
        after ratify #2: triaged ['claim.ratified', 'claim.ratified']
        organ 6 routes with (newest wins):
            {'urgency': 'routine', 'safety_adjacent': False}

    Operator A's `urgency='critical', safety_adjacent=True` was SILENTLY
    overwritten by operator B's `routine/False` — `safety_adjacent` being
    the very flag the paragraph above says exists so a person in danger is
    still reached. Given the three shapes (refuse the second · revert the
    widen · **name the supersession**) the founder ruled the third:
    *allow the second, but make it explicit — a new event literal that
    points back at the ratification it supersedes, the way
    `notice_withdraw_approved` already does.* So the ACT is unchanged —
    one action, one guard, one effect — and only the WORD moves: first
    ratification seals `claim.ratified`, every one after seals
    `claim.reratified` with `supersedes_seq` beside it.
    `worker.py::_ratified_claims` keeps NEWEST-WINS, which is right; what
    changed is that the record now says what was replaced, by whom, and
    why, instead of the older claim vanishing.

    **THE POINTER IS `seq`, NOT `event_id`, and the reason is the reader's
    not ours.** `verifier/EXPORT_FORMAT.md` puts `seq` INSIDE the
    canonical bytes every row hash covers, and says of the other one:
    *"`event_id` is **not** part of the canonical bytes, and it is hashed
    nowhere else either… It is a transport identifier"*, so *"a relabel
    applied consistently to both tables is invisible to the proof"*. A
    pointer a reader-side verifier cannot resolve against proof-bound
    content is decoration. NO NEW COLUMN either — the payload suffices,
    exactly as ruling ② put the claims there. **~~The one honest gap~~ THE
    COMMON CASE, named rather than papered over** (RE-SIZED 2026-08-29,
    the arc's own door F1; old words struck — it was called a gap while
    the code was not even taking it): `seq` is assigned at FOLD time
    (`store/fold.py`), so a supersession staged while the act it replaces
    is ITSELF still staged-and-unfolded carries `supersedes_seq: None` —
    the chain has not placed that act yet, and a number invented for it
    would be the false record this arc exists to refuse. The fold runs on
    a 30-second beat (`worker.py`'s `BEAT_SECONDS`), so **every
    self-correction inside one beat carries a null pointer.** That is not
    an edge; it is what a hurried operator's second thought looks like,
    and the reader-side rule for resolving it is specified in
    `verifier/EXPORT_FORMAT.md` rather than left in this docstring where
    no reader of a bundle will ever meet it.

    ~~Fold order preserves stage order, so the superseded act is still the
    card's immediately-preceding ratification event by `seq` in any bundle
    carrying both.~~ — CORRECTED 2026-08-29 (the same door): that promises
    more than the data supports. The fold orders `ORDER BY created_at,
    staging_seq` and `created_at` DEFAULTs to `now()` = TRANSACTION START,
    so it preserves stage order WITHIN one transaction and only within
    one. Two operators correcting one card concurrently both BEGIN before
    either takes this act's row lock, so the fold can seat the SECOND
    operator's act at a LOWER `seq` than the first's — measured. The
    immediately-preceding-ratification rule is therefore a RESCUE, sound
    on the single-writer path that produces almost every null and not a
    guarantee under concurrency; EXPORT_FORMAT.md says exactly that to the
    reader who has to apply it.
    """
    tenant_id = _safe_canonical_uuid(tenant_id, field="tenant_id")
    _check_conn_usable(conn, action="triage.ratify.ratify")
    # WHICH base this card is standing in — READ, then re-asserted by the
    # CAS. `commit_action` takes ONE base (it builds `Base(base_now)` and
    # puts that value in the WHERE clause), so a tuple would be a type
    # error dressed as a widening. The pattern is `dispose_not_campus`'s,
    # for the same reason: the read is a LAWFULNESS check, never the
    # authority — and here it runs under the card row's lock (F2, below),
    # so nothing can move the card between this read and the write; the
    # CAS re-asserted at the write is the wall for every OTHER writer,
    # belt behind the lock on this path.
    #
    # AND — **THE ONE PRE-READ THAT IS NOT A SECOND SPELLING OF THE CAS**
    # (his supersession ruling, 2026-08-29; 0123): whether this card is
    # ALREADY ratified. A CAS re-asserts a card's BASE, and this act's own
    # widened edge is `TRIAGED → TRIAGED` — a self-loop, where the base
    # before and after are the same value and there is nothing for a CAS
    # to disagree with. "Has this card been ratified before" is not a fact
    # about the base at all, so no compare-and-swap in any spelling can
    # answer it. Both halves in ONE round trip: the newest ratification
    # already IN THE CHAIN (its `seq` — the pointer), and whether one is
    # STAGED AND NOT YET FOLDED (which has no `seq` to point at, and would
    # otherwise let two acts inside one beat both call themselves the
    # first).
    #
    # **AND THAT ROUND TRIP IS NOW INSIDE THE WRITE'S OWN TRANSACTION,
    # UNDER THE CARD ROW'S LOCK — the arc's own door, F2, 2026-08-29.**
    # ~~the pre-read ran on its own autocommit round trip before
    # `commit_action` opened `conn.transaction()`~~ — and because
    # `TRIAGED → TRIAGED` is a self-loop the CAS returned rowcount 1 for
    # BOTH racers, so nothing anywhere refused the loser. Driven, two
    # threads released off a `threading.Barrier` onto one `triaged` card
    # with no ratification:
    #
    #     outcomes: {'operator-B': 'OK', 'operator-A': 'OK'}
    #     seq 1 claim.ratified operator-B routine  /false  (no pointer)
    #     seq 2 claim.ratified operator-A critical /true   (no pointer)
    #
    # Two `claim.ratified`, no `claim.reratified`, no pointer — the F-T1
    # harm intact THROUGH the cure that named itself its end. (Same class
    # on an already-ratified card: two `claim.reratified` pointing at the
    # same predecessor and neither at the other, measured in the same
    # run.) **It is the WIDEN's defect, not the supersession's** — the
    # control leg proved it at diagnosis: the same race, run then from
    # `triage_review`, refused the loser by CAS, because that edge is not
    # a self-loop. The arc claimed to close it, so it is cured here —
    # both legs now serialize on this lock, and the race's loser seals a
    # named supersession instead of dying on the CAS.
    #
    # `SELECT … FOR UPDATE` on the card, inside the same transaction as
    # the write, is the whole fix: the row lock makes the read that
    # decides the WORD and the POINTER unovertakeable, and psycopg
    # nests `commit_action`'s own `conn.transaction()` as a SAVEPOINT
    # inside this one (measured on psycopg 3.3.4 — an inner rollback
    # leaves the outer alive, and the outer `BEGIN` really is issued on
    # an autocommit connection), so §5.7's one-transaction law is
    # untouched. Measured: the waiting racer blocks on the lock 1.02s
    # behind a holder that sleeps 1.0s.
    #
    # **WHAT THIS DOES NOT FIX, said plainly.** The lock serializes the
    # DECISION, not the CHAIN ORDER. `event_staging.created_at` defaults
    # to `now()` = TRANSACTION START (0096/0093's ruled ordering), and
    # both racers BEGIN before either takes the lock — so the fold's
    # `ORDER BY created_at, staging_seq` can seat the second operator's
    # act at a LOWER `seq` than the first operator's. The words stay
    # right (exactly one `claim.ratified`); the chain positions can
    # invert. Curing that means changing what the fold orders by, which
    # is a shipped migration's ruled semantics and a bigger act than
    # this cure. It is disclosed in `verifier/EXPORT_FORMAT.md` where a
    # reader meets it, and witnessed in `test_triage_exits.py`.
    with conn.transaction():
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            card_id = _safe_canonical_uuid(card_id, field="card_id")
            actor_ref = _named(actor_ref, "a ratification")
            reason = _reasoned(reason, "a ratification")
            if type(urgency) is not str or urgency not in URGENCIES:
                raise ValueError(
                    "urgency must be one of U4's ratified bands "
                    f"{URGENCIES!r} — an urgency outside the closed vocabulary "
                    "sets no clock and names no band the rest of the machine "
                    "can read")
            if type(safety_adjacent) is not bool:
                raise ValueError(
                    "safety_adjacent must be an explicit boolean (True or False)")
            entity_ref = require_visible_single_line(
                entity_ref,
                empty_message=(
                    "a ratification names the ONE entity the report is about: "
                    "§5.1's U3 resolves exactly one on the confident path, and "
                    "routing traverses from it — an unnamed entity reaches no "
                    "owner"
                ),
                field="entity_ref",
            )
            issue_class = require_visible_single_line(
                issue_class,
                empty_message=(
                    "a ratification names the issue class: it is what routing "
                    "matches a duty seat against, and a blank one owns nobody"
                ),
                field="issue_class",
            )
            payload = {
                "issue_class": issue_class,
                "entities": [entity_ref],
                "urgency": urgency,
                "safety_adjacent": safety_adjacent,
                # AS TYPED. No `.strip()` anywhere on this path, edge to store: a
                # padded visible reason is lawful and is sealed byte-for-byte the
                # way the operator wrote it. `reasons.py`'s own law — "refuse or
                # accept, never silently mutate" — and a guard that quietly
                # deleted characters out of a sentence about to be sealed would be
                # the same false record by a politer route.
                "ratification_reason": reason,
                # THE ACTOR IS A NAMED HUMAN, never a system job — the whole point
                # of this act. `route/apply.py` seals `system_job` everywhere the
                # graph decided; here a person did, and the record must be able to
                # tell those two apart forever.
                "_actor": {"type": "human", "ref": actor_ref},
            }
            cur.execute("SELECT base FROM spine.cards WHERE tenant_id = %s "
                        "AND card_id = %s FOR UPDATE", (tenant_id, card_id))
            row = cur.fetchone()
            cur.execute(
                "SELECT (SELECT max(seq) FROM spine.events "
                "        WHERE tenant_id = %s AND card_id = %s "
                "          AND literal = ANY(%s)), "
                "       (SELECT count(*) FROM spine.event_staging s "
                "        WHERE s.tenant_id = %s AND s.card_id = %s "
                "          AND s.folded = false AND s.literal = ANY(%s) "
                "          AND NOT EXISTS ("
                "              SELECT 1 FROM spine.staging_quarantine q "
                "              WHERE q.tenant_id = s.tenant_id "
                "                AND ("
                "                    q.staging_row->>'staging_id' = s.staging_id::text "
                "                    OR ("
                "                        CASE WHEN q.staging_row->>'staging_id' ~* "
                "                        '\\A([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
                "|[0-9a-f]{32}"
                "|\\{[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\\}"
                "|\\{[0-9a-f]{32}\\})\\Z' "
                "                        THEN (q.staging_row->>'staging_id')::uuid END"
                "                    ) = s.staging_id"
                "                )"
                "          ))",
                (tenant_id, card_id, list(RATIFICATION_LITERALS),
                 tenant_id, card_id, list(RATIFICATION_LITERALS)))
            sealed_seq, staged_count = cur.fetchone()
        if row is None:
            raise ValueError(
                f"card {_safe_label(card_id)} is not readable in this campus — "
                "there is nothing to ratify")
        base = row[0]
        if type(base) is not str or base not in _RATIFY_BASES:
            raise ValueError(
                f"a card in {_safe_label(base)} cannot be ratified; §5.9 allows it from "
                f"{_RATIFY_BASES!r}. `triage_review` is the mind asking for a "
                "human; `triaged` is the unratified limbo his 2026-08-29 "
                "ruling gave a clock and this act gives a lever")
        literal = RATIFICATION_LITERALS[0]
        if sealed_seq is not None or staged_count:
            literal = RATIFICATION_LITERALS[1]
            # THE POINTER, and `None` is an answer rather than a hole:
            # ~~the prior act is staged and the chain has not placed it
            # yet.~~ — CORRECTED 2026-08-29 (the arc's own door, F1; old
            # words kept, because the sentence said what this line was
            # SUPPOSED to do and the LINE was the liar). The line read
            # `payload["supersedes_seq"] = sealed_seq` unconditionally,
            # and `sealed_seq` is `max(seq)` over FOLDED ratifications
            # ONLY. `staged_count` was fetched on the same round trip and
            # used only to choose the WORD, never to qualify the POINTER.
            # So a card carrying one FOLDED ratification and a second act
            # STAGED-but-unfolded sealed its THIRD act pointing at the
            # FIRST. Driven through `ratify()` and `fold_staging()` on a
            # throwaway database, NO concurrency:
            #
            #     seq 1  claim.ratified    operator-A  routine  /false
            #     seq 2  claim.reratified  operator-B  critical /TRUE  → 1
            #     seq 3  claim.reratified  operator-C  routine  /false → 1
            #
            # The record says C superseded A. C superseded **B** — the act
            # that set `safety_adjacent=True`. A reader following pointers
            # concludes B's `True` was never superseded while the organ
            # routes with C's `False`: this arc's own harm one layer in,
            # and WORSE than the disclosed null, because a null invites
            # the rescue rule and a wrong number is trusted. Reachable on
            # the ordinary production route — two corrections inside one
            # 30-second fold beat, on a card ratified in an earlier beat.
            # The cure is the variable already in hand: a STAGED
            # predecessor has no chain position, so the honest answer for
            # it is `None`.
            #
            # Never `event_id` — EXPORT_FORMAT.md binds `seq` inside the
            # canonical bytes and calls `event_id` a transport identifier
            # the proof does not cover, so it is the one of the two a
            # reader-side verifier can actually resolve.
            payload["supersedes_seq"] = None if staged_count else sealed_seq
        commit_action(conn, tenant_id, card_id, "operator_ratify", payload,
                      expect_base=base, literal=literal)


def _lawful_bases(action_name: str) -> tuple[str, ...]:
    """Every base the STATESPEC lets `action_name` leave from — ASKED, never
    copied. This module's header says "nothing here invents a transition",
    and a hand-written tuple of bases would have been exactly that: a second
    copy of a state machine, which `route/apply.py` warns decays into
    decoration the moment the two disagree."""
    act = _action(action_name)
    return tuple(b.value for b in Base
                 if act.guard(CardState(base=b)))


#: **ALL FOUR LAWFUL BASES ARE DRIVEN, and `triaged` is why.** The first cut
#: hardcoded `triage_review`, and a door measured the consequence:
#: `ratify()` moves a card to `triaged`, whose only machine exit is
#: `route_card` — which cannot run until a campus calendar is wired. So a
#: ratified card had NO door at all, and the act meant to end one dead end
#: created a worse one. A human must always be able to say "this is not
#: ours", from wherever the card is standing.
_NOT_CAMPUS_BASES = _lawful_bases("early_not_campus")

#: **ASKED, NEVER HARDCODED — the same law, applied to this act.** The
#: first cut wrote `expect_base="triage_review"` as a literal, which is
#: the second copy of a state machine this module's header forbids. When
#: his 2026-08-29 ⌁ widened the guard to reach `triaged`, a literal would
#: have silently kept the old door while the statespec advertised a new
#: one. This asks.
_RATIFY_BASES = _lawful_bases("operator_ratify")

#: **THE TWO WORDS THIS ACT MAY SEAL — ASKED FOR THE SAME REASON THE
#: BASES ARE** (`REFINEMENT` is the H-5 map: each action → the real §5.7
#: literals its runtime transaction seals). Order is the model's own and
#: is load-bearing: `[0]` is the first ratification, `[1]` the
#: supersession his 2026-08-29 ruling minted (0123). A hand-written pair
#: here would be the second copy of a vocabulary — the same defect one
#: constant up, one namespace over. PUBLIC because `worker.py` reads the
#: chain back with exactly this set and the two must never drift: a read
#: that asked for one word while the writer sealed the other would hand
#: routing the ratification a human has since superseded.
RATIFICATION_LITERALS = REFINEMENT["operator_ratify"]


def dispose_not_campus(conn, *, tenant_id: str, card_id: str,
                       actor_ref: str, reason: str) -> None:
    """`early_not_campus` — **the honest second exit.** "This is not
    ours," said by a name, with a reason, and recorded.

    Without this door, ratification is the ONLY way out of triage, and a
    report that is genuinely not the campus's would have to be falsely
    ratified to leave — a lie entering an append-only store. ARCHITECTURE
    §5.9 is explicit that this is operator-ratified and that **rejection is
    a verdict too**.

    **THE EMERGENCY-OVERLAY REFUSAL IS THE DATABASE'S, NOT THE STATESPEC'S,
    and saying otherwise was wrong.** This docstring used to credit the
    act's `terminals_unblocked` guard. A door executed it: `commit_action`
    evaluates guards against `CardState(base=...)` with every other axis at
    its DEFAULT, so `terminals_unblocked` is vacuously true for every card
    and that guard never fires here. What actually refuses an engaged-
    overlay card is the CHECK constraint `overlay_blocks_terminals`
    (migration 0003), which raises at the write. The refusal is real and
    correct; only the attribution was false, and a caller who believed the
    wrong layer would have caught the wrong exception — which is exactly
    what happened one file over.

    **R-1 (2026-09-24, door 4471 A3): the statespec's guard IS the refusal
    again, and the CHECKs are its belt.** The engine reads the real card
    under its lock, so `terminals_unblocked` refuses a live overlay, an open
    escalation, an owed audience and a live notice here — the last two
    never had a CHECK — as `ActionRefused`, a `ValueError`; the console
    keeps the overlay's and the escalation's own sentences (`_a_refusal`).
    """
    tenant_id = _safe_canonical_uuid(tenant_id, field="tenant_id")
    with _read_snapshot(conn, action="triage.ratify.dispose_not_campus"):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            card_id = _safe_canonical_uuid(card_id, field="card_id")
            actor_ref = _named(actor_ref, "a disposition")
            reason = _reasoned(reason, "a disposition")
            cur.execute("SELECT base FROM spine.cards WHERE tenant_id = %s "
                        "AND card_id = %s", (tenant_id, card_id))
            row = cur.fetchone()
    if row is None:
        raise ValueError(
            f"card {_safe_label(card_id)} is not readable in this campus — there is "
            "nothing to dispose")
    base = row[0]
    if type(base) is not str or base not in _NOT_CAMPUS_BASES:
        raise ValueError(
            f"a card in {_safe_label(base)} is past the point where 'not ours' is an "
            f"early disposition; §5.9 allows it from {_NOT_CAMPUS_BASES!r}. "
            "A card already routed or notified is ended by the acts that "
            "own those tracks, never by re-classing its origin")
    payload = {
        "disposition": "not_campus",
        "disposition_reason": reason,
        "_actor": {"type": "human", "ref": actor_ref},
    }
    def _no_harm_correction_holds(_card) -> bool:
        holds = active_correction_holds(
            conn, tenant_id=tenant_id, card_id=card_id)
        if holds:
            parts = []
            for h in holds:
                reason_code = h["reason"]
                people = h["people"]
                if type(people) is int and people > 0:
                    parts.append(
                        f"{reason_code} ({people} "
                        f"{'person' if people == 1 else 'people'})"
                    )
                else:
                    parts.append(reason_code)
            summary = "; ".join(parts)
            raise ActionRefused(
                f"this card still carries active harm-correction hold(s) "
                f"({summary}) — it cannot be closed not_campus until "
                "those harmed people are confessed to and reached",
                _card,
                ("harm_correction",),
            )
        return True

    # The read above is a LAWFULNESS check, never the authority: the CAS
    # inside `commit_action` re-asserts `base` at the write, so a card that
    # moved in between is refused rather than written over, and the belt
    # enforces active harm-correction / HR-2 holds under the card lock (#2849).
    commit_action(conn, tenant_id, card_id, "early_not_campus", payload,
                  expect_base=base, belt=_no_harm_correction_holds)
