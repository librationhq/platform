"""§5.2's remaining sentences: the seals, the state machine, the override.

    Ownership is a typed assignment: `{owner_ref, accepted_sla,
    ack_deadline}`; acknowledgment clocks start at assignment;
    `route.resolved` / `route.exception` sealed. … a human can always
    override (override recorded with reason).

**NOTHING HERE INVENTS A TRANSITION OR A LITERAL.** Both were already
law before this file existed, and reading the repo rather than
reproducing it has now saved this goal three times:

  * `spine.event_literals` (0002) already contains `route.resolved` and
    `route.exception` — the vocabulary is closed and they were in it.
  * `statespec/model.py` already defines `routing_success`,
    `routing_exception` and `manual_route`, each with its guard and its
    effect, and `REFINEMENT` already maps each to the literal it seals
    (including `manual_route → route.resolved`, which I would have
    guessed wrong).

So the state change below is **computed by the statespec's own effect
function** and then written, rather than hand-copied into an UPDATE. A
second copy of a state machine is a second thing to keep true; when they
disagree, the one that moves real cards wins and the proven one becomes
decoration.
"""
from __future__ import annotations

import json
from types import SimpleNamespace

from packages.spine.reasons import has_visible_character
from packages.spine.route.resolve import Assignment, RoutingException, resolve
from packages.spine.statespec.model import (
    Aud, Base, CardState, INTERNAL_ACTIONS, NOTICE_IN_FLIGHT, Notice,
    NoticeObj, OVERLAY_LIVE, Overlay, Protect, Resolve, REFINEMENT, actions,
    live_notice, obligations_met)
from packages.spine.tenancy import assert_session_tenant
from packages.spine.understand.contracts import (CLAIM_TYPES,
                                                 person_implicating)


def _action(name, max_audiences=1, max_notices=1):
    # The audience and notice bounds are the EXPLORER's (model.py calls them
    # model bounds, never §5.9 citations); the engine sizes them to the real
    # card so a bound drawn for the proof never refuses a lawful move.
    for act in actions(max_audiences, max_notices):
        if act.name == name:
            return act
    raise KeyError(
        f"the statespec has no action {name!r}. It is the law for what a "
        "card may do; a routing path that names a transition the model "
        "does not define is a path the explorer has never proved")


def _literal(action_name: str) -> str:
    """The proof literal this action seals, READ FROM `REFINEMENT`.

    `manual_route` seals `route.resolved`, not some `route.overridden` I
    would have invented — an operator routing by hand still resolves the
    route, and the model already said so."""
    lits = REFINEMENT[action_name]
    if len(lits) != 1:
        raise ValueError(
            f"{action_name!r} refines to {lits!r}; this path seals exactly "
            "one literal and will not choose for you")
    return lits[0]


class ActionRefused(ValueError):
    """The statespec refused this act on the card AS IT STANDS — the card
    under the engine's lock did not meet the caller's expectation, the
    action's guard, or the caller's belt — and nothing was written.

    A `ValueError`, so every caller that already refuses by that class
    still does. `state` is the card the engine read (None: no row in this
    tenant); `holds` names the terminal gate's clauses standing on it, so a
    surface can say which hold refused without parsing a sentence. The
    sentence carries the card's own words and counts, never a caller's."""

    def __init__(self, sentence: str, state: CardState | None = None,
                 holds: tuple[str, ...] = ()):
        super().__init__(sentence)
        self.state, self.holds = state, holds


def _real_state(cur, tenant_id, card_id) -> CardState | None:
    """The card's tuple from ITS ROWS, the card row locked FOR NO KEY UPDATE
    first (the strength its own UPDATE takes, and the lock every mover of
    these axes holds): every later read is its own statement at READ
    COMMITTED, so it sees every act that committed before the lock was
    granted and none can commit under it. All the card's slots in slot
    order, all its notices with their slot's POSITION (the model indexes
    audiences by tuple position, the store by `audience_idx`), and the
    escalation axis as the column OR an open task — U11e's `_real_state`
    reading, whose open-task half 0115's CHECK cannot see."""
    cur.execute("SELECT base, resolve, protect, overlay, prior_terminal, "
                "stale_pending FROM spine.cards WHERE tenant_id = %s "
                "AND card_id = %s FOR NO KEY UPDATE", (tenant_id, card_id))
    row = cur.fetchone()
    if row is None:
        return None
    base, resolve_, protect, overlay, prior, stale = row
    cur.execute("SELECT audience_idx, status FROM spine.audiences "
                "WHERE tenant_id = %s AND card_id = %s "
                "ORDER BY audience_idx", (tenant_id, card_id))
    slots = cur.fetchall()
    position = {idx: i for i, (idx, _status) in enumerate(slots)}
    cur.execute("SELECT state, audience_idx FROM spine.notices "
                "WHERE tenant_id = %s AND card_id = %s "
                "ORDER BY created_at, notice_id", (tenant_id, card_id))
    notices = tuple(NoticeObj(Notice(state), position[idx])
                    for state, idx in cur.fetchall())
    cur.execute("SELECT EXISTS (SELECT 1 FROM spine.escalation_tasks "
                "WHERE tenant_id = %s AND card_id = %s "
                "AND resolved_at IS NULL)", (tenant_id, card_id))
    return CardState(
        base=Base(base), resolve=Resolve(resolve_), protect=Protect(protect),
        overlay=Overlay(overlay),
        audiences=tuple(Aud(status) for _idx, status in slots),
        notices=notices, prior_terminal=Base(prior) if prior else None,
        stale_pending=stale or cur.fetchone()[0])


def _guard_and_effect(action_name, before, belt=None):
    """Ask the statespec what this action requires OF THIS CARD and what it
    produces — the same `actions()` table the explorer walks, never a second
    rule. `before` is the card as read; a bare base string builds the
    base-only card (exact for a guard that reads `base` alone, and how
    `test_route` asks the model directly). `belt` is a caller's store-side
    strengthening, read off the same card (`complete_protect`'s ratified
    slot, door 4450). Refuses with `ActionRefused`, naming the terminal gate's
    clauses that hold the card."""
    if isinstance(before, str):
        before = CardState(base=Base(before))
    act = _action(action_name, len(before.audiences) + 1,
                  len(before.notices) + 1)
    if act.guard(before) and (belt is None or belt(before)):
        return act.effect(before)
    held = [(name, words) for name, on, words in (
        ("overlay", before.overlay in OVERLAY_LIVE,
         f"the emergency overlay ({before.overlay.value})"),
        ("owed", not obligations_met(before),
         f"{sum(a is Aud.UNSERVED for a in before.audiences)} audience(s) "
         "still owed"),
        ("in_flight", live_notice(before),
         f"{sum(n.state in NOTICE_IN_FLIGHT for n in before.notices)} "
         "notice(s) in flight"),
        ("escalation", before.stale_pending, "an open escalation")) if on]
    why = ("the statespec forbids" if not act.guard(before)
           else "the store's belt refuses")
    raise ActionRefused(
        f"{why} {action_name!r} from {before.base.value!r} (resolve "
        f"{before.resolve.value!r}, protect {before.protect.value!r})"
        + (" — the card still holds " + ", ".join(w for _n, w in held)
           if held else ""),
        before, tuple(n for n, _w in held))


def commit_action(conn, tenant_id, card_id, action_name, payload,
                  expect_base=None, implicated_refs=None, literal=None,
                  expect_resolve=None, belt=None, rides=None):
    """One transaction, §5.7: the card moves and its proof event stages
    together, or neither happens. Returns the card's state after the move.

    **PUBLIC because it is the statespec's engine, not routing's private
    helper** (renamed from `_commit`, 2026-08-27). It computes the state
    change from `statespec/model.py`'s own effect function and seals the
    literal `REFINEMENT` maps, and §5.9's triage exits (`triage/ratify.py`)
    drive it too.

    **IT READS THE REAL CARD (R-1, 2026-09-24; door 4471 A3).** Under the
    card lock, in its own transaction (a savepoint inside a caller's), it
    hydrates every axis from the rows (`_real_state`), holds the caller's
    expectations to that card, asks the model's guard of that card, and
    writes the effect: `base`, `resolve`, `protect`, `overlay` and
    `prior_terminal` in ONE statement whose WHERE asserts all five as read
    — an axis the effect does not move is written back as the value just
    read under the lock, so no default can land and 0003's
    `prior_terminal_discipline` sees base and origin move together — and
    each owed slot the effect appends seated at the next `audience_idx`.
    An effect that moves an axis this engine does not write (the notice
    sub-object, a seated slot's status, the escalation axis's waiting task)
    is refused whole rather than half-applied: those acts have their own
    writers. A refusal (`ActionRefused`) is raised only AFTER the engine's
    transaction has closed without writing, so a caller's transaction keeps
    the card lock the engine took — a savepoint rolled back would release
    it, and a second evaluator would then read the first's uncommitted
    ending as still live.
    **DATED NOTE, 2026-10-12 (AC-16 round 3; door 5029 A5, its round-1
    A8): TWO CALLERS NARROW THE PROMISE ABOVE.** `route_card` and
    `override` now wrap this engine in their own `with conn.transaction()`
    (the AC-16 raise rides the same transaction as the move), so when THEIR
    caller is already inside a transaction, a refusal unwinds that outer
    savepoint and releases the card lock this paragraph says the caller
    keeps. It is latent: every production caller is autocommit
    (`worker.py`'s, `api/app.py`'s and `api/console_api.py`'s connections),
    the beat opens no transaction around its organs ("there is no
    transaction open here — the organs own theirs"), and the two organs
    that route (`_understand` through the walk, `_route_ratified`) call in
    with none open. The cure —
    open the outer transaction only when the caller's connection is idle —
    is a separate unit, not taken here.
    ~~**⚠ ITS CONTRACT IS NARROWER THAN "ANY DECLARED ACTION", and the first
    version of this paragraph said otherwise.** `_guard_and_effect` builds
    `CardState(base=Base(base_now))` — every axis but `base` at its DEFAULT
    — so a guard clause reading `overlay`, `audiences`, `notices` or
    `stale_pending` is evaluated against a fiction and passes vacuously.
    `early_not_campus` is exactly such an action: its `terminals_unblocked`
    clause never fires here, and an engaged-overlay card is refused by the
    store's CHECK instead (0003, `overlay_blocks_terminals`) — a real
    refusal at a layer whose exception class is not `ValueError`. So: this
    engine is correct for actions whose guard reads `base` alone, and every
    other action must know that the DATABASE is its guard. Widening it
    means reading the whole card, which is a change to what a CAS costs and
    is not made in passing.~~ **Made, R-1: the whole card is read, and
    `early_not_campus` now refuses an owed audience, a live notice, a live
    overlay or an open escalation itself (the two CHECKs stay behind it).**
    The
    alternative was a second copy of the CAS-and-seal, which this module's
    own header calls out: "A second copy of a state machine is a second
    thing to keep true; when they disagree, the one that moves real cards
    wins and the proven one becomes decoration." **The four hand-rolled
    movers that copy grew — `complete_protect`, the terminal's
    `resolve_pending_proof`, the confession's `audience_added`, the reopen —
    ride this engine now.**

    **`expect_base=` / `expect_resolve=` ARE THE CALLER'S CLAIMS**, held to
    the card as read under the lock and refused by name ("expected … found
    …") when they miss; either may be omitted, and the guard is the law
    either way. ~~**`expect_resolve=` — THE ONE-AXIS WIDENING, still a CAS
    (2026-09-01, the G-18 ③ arc: acknowledgment drives `resolve_ack`).** The
    resolve track's own actions guard on `s.resolve`, which the fiction
    above defaulted to `none` — so the engine refused the very transitions
    the statespec declares. … When it is passed, `protect` is left untouched
    at the write … and an action whose effect DOES move protect is refused
    rather than half-applied. … **The foot-gun this leaves, named (the door,
    2026-09-01):** the two modes write protect DIFFERENTLY for the SAME
    base-only action …~~ **Retired with the fiction (R-1): every axis is the
    card's own, so there is no default to clobber with and no mode in which
    one action writes two ways.**

    **`belt=`** is a caller's store-side strengthening, read off the same
    card under the same lock — `complete_protect`'s "a ratified slot exists"
    (door 4450: stronger than the guard, equal on every state the model
    reaches). **`rides=`** names the word the model maps this action to
    when the SURROUNDING act has already staged it — `audience_added` rides
    the confession mint's `impact.assessed` (U11f-b) — so the engine checks
    the word is the action's own and stages nothing: one seal, never two.
    **`payload=`** may be a function of the card as read, called only once
    the guard has passed (the reopen seals the base it left; the terminal's
    seal names a checkpoint only for a card its guard admits).

    **INTERNAL actions stage NOTHING, and that is the model's own law.**
    `INTERNAL_ACTIONS` declares moves whose seals ride the SURROUNDING
    act (`resolve_ack`'s record is `assign/store.py`'s ratified
    `assign.acknowledged`, staged by the caller in the SAME transaction
    this call nests into as a savepoint) — so for them the state moves
    and no literal lands here, `payload` is ignored (pass None), and a
    caller passing `literal=` is refused: `REFINEMENT` has no row to
    check it against, and minting a word for a sealless action would be
    exactly the vocabulary invention this module's header forbids. §5.7's
    together-or-not-at-all holds at the OUTER transaction, where the
    surrounding act's seal lives.

    **COMPARE-AND-SWAP, not select-then-update.** On an AUTOCOMMIT
    connection each statement is its own transaction, so a `SELECT … FOR
    UPDATE` releases before the UPDATE runs and a concurrent writer can
    slip between them. `enter_understanding` learned that from a door
    and the lesson is not re-earned here. **(R-1: the lock and the reads
    now sit inside the engine's own transaction, and the UPDATE still
    re-asserts every axis it read.)**

    **`literal=` — THE CALLER MAY CHOOSE, BUT ONLY FROM WHAT THE MODEL
    DECLARED (2026-08-29, his supersession ruling; 0123).** One action can
    honestly seal more than one word: `operator_ratify` seals
    `claim.ratified` the first time a card is ratified and
    `claim.reratified` every time after, because the widened guard makes
    `TRIAGED → TRIAGED` a self-loop no compare-and-swap can refuse and the
    founder ruled the second act NAMED rather than refused. `REFINEMENT`'s
    type has always been a TUPLE of literals; `_literal` still refuses to
    CHOOSE for a caller that says nothing, and a word outside the action's
    declared tuple is refused here — so the model stays the authority for
    WHAT may be sealed, and only WHICH of its declared words is the
    caller's.

    **AND THAT IS THE WHOLE OF WHAT THIS GUARD MODELS: WHAT may be
    sealed, never WHICH WORD MEANS WHAT** (recorded 2026-08-29, the
    arc's own door F5 — a limit named where a caller meets it rather
    than left to be discovered). The membership check is real and
    unbypassable: a word outside `REFINEMENT[action_name]` is refused
    here, and `_literal` refuses to CHOOSE for a caller that passes
    nothing, so there is no wrong default to fall into. What it does NOT
    know is that `claim.ratified` means FIRST. Nothing in this engine
    stops `commit_action(..., literal="claim.ratified")` on a card that
    has been ratified for a week; that condition is read from the chain
    in `triage/ratify.py`, under the card row's lock, and it lives
    NOWHERE ELSE.

    **Why it was not moved here, decided rather than defaulted.** This
    engine serves 44 declared actions and is deliberately narrow — the
    ⚠ paragraph above says widening it "means reading the whole card,
    which is a change to what a CAS costs and is not made in passing."
    A first-versus-subsequent test is a per-literal chain read; teaching
    it to this function makes every routing seal pay for one act's
    vocabulary and puts `claim.*` semantics inside the statespec's
    generic engine. The database was the other candidate — a partial
    unique index on `spine.events` for `literal = 'claim.ratified'` —
    and it is refused for a sharper reason than cost: `spine.events` is
    written by the FOLD, not by this transaction, so the constraint
    would fire a beat later as a quarantined row, AFTER the operator was
    told 200. A refusal that arrives after the answer is not the
    refusal the caller needed. So the rule stays at the one writer that
    can enforce it at the write, and this paragraph is here so the
    SECOND writer of a multi-literal action reads it before inventing
    the same hole. `triage/ratify.py` is that writer today, and it is
    the only one.
    """
    refused = None
    with conn.transaction():
        with conn.cursor() as cur:
            # the card is READ WHOLE now — slots and notices are sets — so
            # the session must be able to see this tenant (tenancy.py).
            assert_session_tenant(cur, tenant_id)
            before = _real_state(cur, tenant_id, card_id)
            expected = (expect_base if expect_resolve is None
                        else (expect_base, expect_resolve))
            if before is None or (
                    expect_base is not None
                    and before.base.value != expect_base) or (
                    expect_resolve is not None
                    and before.resolve.value != expect_resolve):
                # The sentence names only the axes the caller ASSERTED: a
                # base-only call reads `'triaged'`, never `('triaged',
                # None)`, and a resolve-expecting call names both halves.
                found = (None if before is None
                         else before.base.value if expect_resolve is None
                         else (before.base.value, before.resolve.value))
                refused = ActionRefused(
                    f"{action_name!r} expected the card in {expected!r} "
                    f"and found {found!r}: something else has moved it, "
                    "and routing must not write over whatever that was",
                    before)
            else:
                try:
                    after = _guard_and_effect(action_name, before, belt)
                except ActionRefused as exc:
                    refused = exc
            if refused is None:
                added = _added_slots(action_name, before, after)
                literal = _seal_word(action_name, literal, rides)
                if literal is not None and callable(payload):
                    payload = payload(before)
                _write(cur, tenant_id, card_id, action_name, before, after,
                       implicated_refs, added)
                if literal is not None:
                    cur.execute(
                        "INSERT INTO spine.event_staging (tenant_id, "
                        "card_id, literal, payload) VALUES (%s, %s, %s, %s)",
                        (tenant_id, card_id, literal, json.dumps(payload)))
    if refused is not None:
        raise refused
    return after


def _seal_word(action_name, literal, rides):
    """The word this move stages here — `None` for an INTERNAL action and
    for one whose word the surrounding act already staged (`rides=`)."""
    internal = action_name in INTERNAL_ACTIONS
    if internal and (literal is not None or rides is not None):
        raise ValueError(
            f"{action_name!r} is an INTERNAL action: it seals nothing "
            "itself — its record is the surrounding act's own seal, "
            "staged by the caller in the same transaction — so there "
            "is no refinement row to check a word against, and a "
            "caller does not get to mint one at the write")
    for word in (literal, rides):
        if word is not None and word not in REFINEMENT[action_name]:
            raise ValueError(
                f"{action_name!r} seals one of {REFINEMENT[action_name]!r} "
                f"and {word!r} is not one of them: the statespec's "
                "refinement map is the law for what an action seals, and a "
                "caller does not get to add a word to it at the write")
    if internal or rides is not None:
        return None
    return literal if literal is not None else _literal(action_name)


def _added_slots(action_name, before, after) -> int:
    """How many owed slots the effect appends — or a refusal, before
    anything is written, of an effect this engine cannot write."""
    kept = len(before.audiences)
    added = after.audiences[kept:]
    if (after.notices != before.notices
            or after.stale_pending != before.stale_pending
            or after.audiences[:kept] != before.audiences
            or any(a is not Aud.UNSERVED for a in added)):
        raise ValueError(
            f"{action_name!r} moves an axis this engine does not write — the "
            "notice sub-object, a seated slot's status or the escalation "
            "axis's waiting task — and it will not half-apply an effect: "
            "that move belongs to its own act")
    return len(added)


def _write(cur, tenant_id, card_id, action_name, before, after,
           implicated_refs, added):
    """Write `after` over `before`: the five scalar axes in one statement,
    then each appended owed slot."""
    # `implicated_refs=None` means DO NOT TOUCH — the COALESCE keeps one
    # static statement. The only caller passing a value is the elevated
    # refusal (0038): the scope rides the same transaction as the state
    # move and the seal, or none of the three happen.
    cur.execute(
        "UPDATE spine.cards SET base = %s, resolve = %s, protect = %s, "
        "overlay = %s, prior_terminal = %s, "
        "implicated_refs = COALESCE(%s, implicated_refs) "
        "WHERE tenant_id = %s AND card_id = %s AND base = %s "
        "AND resolve = %s AND protect = %s AND overlay = %s "
        "AND prior_terminal IS NOT DISTINCT FROM %s",
        (after.base.value, after.resolve.value, after.protect.value,
         after.overlay.value,
         after.prior_terminal and after.prior_terminal.value,
         implicated_refs, tenant_id, card_id, before.base.value,
         before.resolve.value, before.protect.value, before.overlay.value,
         before.prior_terminal and before.prior_terminal.value))
    if cur.rowcount != 1:
        # Unreachable under the lock `_real_state` took; the belt behind it.
        raise ValueError(
            f"{action_name!r}: the card moved under the engine's own lock — "
            "nothing was written")
    for _slot in range(added):
        cur.execute(
            "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx) "
            "SELECT %s, %s, COALESCE(MAX(audience_idx), -1) + 1 "
            "FROM spine.audiences WHERE tenant_id = %s AND card_id = %s",
            (tenant_id, card_id, tenant_id, card_id))


def _actor(ref: str) -> dict:
    return {"_actor": {"type": "system_job", "ref": ref}}


def _card_is_elevated(conn, tenant_id, card_id) -> bool:
    """CARD-scoped, the same aggregation the queue uses. 0016 was
    written against the mixed-scope defect — a card judged by its
    representative row while a sibling report was elevated — and that
    defect must not be rebuilt here: a card's shield is `bool_or` over
    ALL its reports."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT bool_or(shield_level = 'elevated') FROM spine.reports "
            "WHERE tenant_id = %s AND card_id = %s", (tenant_id, card_id))
        row = cur.fetchone()
    return bool(row and row[0])


#: The caller judged nothing, so `route_card`/`override` raise nothing (the
#: shield already on the reports still governs). Every PRODUCTION caller
#: hands a determination instead — `test_reporter_shield` F8 censuses them.
NOT_JUDGED = object()

#: The U-steps whose claim type carries TRV-1's field, read off the types.
_IMPLICATING_STEPS = tuple(step for step, kind in CLAIM_TYPES.items()
                           if "person_implicating" in kind.model_fields)


def card_implicating(conn, *, tenant_id: str, card_id: str) -> bool | None:
    """AC-16's predicate for one card: `contracts.person_implicating` — THE
    predicate, never a second one — over the card's SEALED U1/U4 rows.

    Every pass's rows are read, so a later pass can never lower an earlier
    raise (TRV-1: any step may RAISE; no step may LOWER). `None` means no
    step answered (abstained, or never run): elevation's fail-safe, never
    "no" (contracts.py: "THE `None` IS THE WHOLE P0")."""
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute("SELECT output FROM spine.ai_runs WHERE tenant_id = %s "
                    "AND card_id = %s AND step = ANY(%s)",
                    (tenant_id, card_id, list(_IMPLICATING_STEPS)))
        outputs = [o for (o,) in cur.fetchall()]
    return person_implicating(*(
        SimpleNamespace(person_implicating=o.get("person_implicating"))
        for o in outputs if isinstance(o, dict)))


#: THE RETURN THAT DISOWNS (J-1.outsider, ruling 117): the word
#: `reopen_verdict_error` seals, asked of the model's REFINEMENT. It is also
#: `reterminalize`'s word, and on a `triaged` card that changes nothing: no
#: other act returns a card to `triaged`, so a return newer than a
#: ratification on a `triaged` card is always the verdict error's.
_REENTRY = _literal("reopen_verdict_error")

#: DOES CARD `c` CARRY A LIVE RATIFICATION — one spelling, asked by the window
#: and the backlog count in `worker._route_ratified`, by `worker._ratified_
#: claims` and (AC-16 round 5) by `human_lane_implicating` below, so they
#: cannot answer one card two ways (the RATIFICATION_LITERALS lesson). Moved
#: here from `worker.py`; the worker imports it. `_REENTRY` and the predicate
#: are byte-for-byte the worker's; `_LIVE_PARAMS` is the same value, spelled
#: through `REFINEMENT["operator_ratify"]` (which `RATIFICATION_LITERALS`
#: names in `triage/ratify.py`) — door 5028's A4 of round 5.
#: Live: a ratification with no return sealed AFTER it (the seal the verdict
#: error leaves, which disowns every ratification before it), and no return
#: STAGED and not yet folded (an unfolded row is newer than every sealed one:
#: `seq` is assigned at the fold). Parameters: `_LIVE_PARAMS`.
#: ponytail: a return the fold QUARANTINES is marked folded and never sealed,
#: so it would disown nothing; the fold quarantines no row `commit_action`
#: stages today — read `spine.staging_quarantine` here the day one does.
_LIVE_RATIFICATION = (
    "EXISTS (SELECT 1 FROM spine.events e WHERE e.tenant_id = c.tenant_id "
    "AND e.card_id = c.card_id AND e.literal = ANY(%s) AND NOT EXISTS "
    "(SELECT 1 FROM spine.events r WHERE r.tenant_id = c.tenant_id "
    "AND r.card_id = c.card_id AND r.literal = %s AND r.seq > e.seq)) "
    "AND NOT EXISTS (SELECT 1 FROM spine.event_staging s "
    "WHERE s.tenant_id = c.tenant_id AND s.card_id = c.card_id "
    "AND s.literal = %s AND NOT s.folded)")
_LIVE_PARAMS = (list(REFINEMENT["operator_ratify"]), _REENTRY, _REENTRY)


def human_answers(conn, *, tenant_id: str, card_id: str) -> list:
    """Every LIVE ratification's TRV-2 answer on the card, oldest first —
    `True`/`False` only (an unanswered claim says nothing). Sealed
    ratifications are live by the worker's own test (`_LIVE_RATIFICATION`)
    and no return sealed after the one read; a ratification still staged
    and unfolded is live until a return is staged after it."""
    lits = list(REFINEMENT["operator_ratify"])
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT e.payload -> 'person_implicating' FROM spine.cards c "
            "JOIN spine.events e ON e.tenant_id = c.tenant_id "
            "AND e.card_id = c.card_id WHERE c.tenant_id = %s "
            "AND c.card_id = %s AND e.literal = ANY(%s) AND NOT EXISTS "
            "(SELECT 1 FROM spine.events x WHERE x.tenant_id = c.tenant_id "
            "AND x.card_id = c.card_id AND x.literal = %s AND x.seq > e.seq) "
            "AND " + _LIVE_RATIFICATION + " ORDER BY e.seq",
            (tenant_id, card_id, lits, _REENTRY, *_LIVE_PARAMS))
        sealed = [v for (v,) in cur.fetchall()]
        cur.execute(
            "SELECT s.payload -> 'person_implicating' FROM spine.event_staging "
            "s WHERE s.tenant_id = %s AND s.card_id = %s AND s.literal = "
            "ANY(%s) AND NOT s.folded AND NOT EXISTS (SELECT 1 FROM "
            "spine.event_staging t WHERE t.tenant_id = %s AND t.card_id = %s "
            "AND t.literal = %s AND (t.created_at, t.staging_seq) > "
            "(s.created_at, s.staging_seq)) ORDER BY s.created_at, "
            "s.staging_seq",
            (tenant_id, card_id, lits, tenant_id, card_id, _REENTRY))
        staged = [v for (v,) in cur.fetchall()]
    return [v for v in sealed + staged if isinstance(v, bool)]


def human_lane_implicating(conn, *, tenant_id: str, card_id: str):
    """The determination the two HUMAN lanes hand on — the ratified card
    (`worker._route_ratified`) and the manual placement (the console's
    `/route`). RULING 266 (2026-10-13, fork F-1), his selected option: "The
    operator's ratified claim carries the determination, as ARCHITECTURE
    §5.0 promised; until a human ratifies, the card is elevated and the
    machine drafts no notice."

    THE MAXIMUM OF THE ANSWERS ON RECORD — the hand's decision under ruling
    259 class 2 (door 5029's B1, option 1 of its three; round 5): a ratified
    `False` NEVER lowers a sealed machine `True` (U1/U4) or an earlier
    human `True`; a human may raise, or answer an abstention. TRV-1's "may
    raise, never lower" carried onto the human lane. So: any `True` — the
    machine's or a live ratification's — wins; else any `False`; else
    `None`, which fails SAFE in `route_card`/`override`. The machine never
    presumes "no" for the reporter, and one operator's "no" never sends a
    report the machine or a colleague judged implicating to its chain."""
    on_record = shield_answers(conn, tenant_id=tenant_id, card_id=card_id)
    machine, answers = on_record["machine"], on_record["human"]
    if machine is True or True in answers:
        return True
    if machine is False or False in answers:
        return False
    return None


def shield_answers(conn, *, tenant_id: str, card_id: str) -> dict:
    """Both answers on record, as every routing seal carries them (door
    5028's A2): the machine's sealed U1/U4 determination (`card_implicating`:
    True/False/None) and every live human answer, oldest first — so a
    verifier sees what the machine had said beside what a human ratified."""
    return {"machine": card_implicating(conn, tenant_id=tenant_id,
                                        card_id=card_id),
            "human": human_answers(conn, tenant_id=tenant_id,
                                   card_id=card_id)}


def fails_safe(conn, *, tenant_id: str, card_id: str) -> bool:
    """True when the human lanes will raise this card's shield for want of
    a determination (ruling 266): it carries a report, and neither a human
    nor a U-step has answered whether the report implicates someone."""
    if human_lane_implicating(conn, tenant_id=tenant_id,
                              card_id=card_id) is not None:
        return False
    with conn.cursor() as cur:
        cur.execute("SELECT EXISTS (SELECT 1 FROM spine.reports WHERE "
                    "tenant_id = %s AND card_id = %s)", (tenant_id, card_id))
        return bool(cur.fetchone()[0])


def _judged(implicating) -> str:
    """The determination a routing seal carries as `shield_judged` (door
    5028 A6): a lane that judged nothing says so, so a card routed WITHOUT
    a determination is never read as one judged "no"."""
    if implicating is NOT_JUDGED:
        return "not_judged"
    if implicating is None:
        return "no_determination"
    return "implicating" if implicating is not False else "not_implicating"


def _raises(implicating) -> bool:
    """§5.0: retro-elevation fires on a person-implicating report; `None`
    (no determination) fails SAFE; only a sealed `False` keeps default."""
    return implicating is not NOT_JUDGED and implicating is not False


def _raise_shield(conn, tenant_id, card_id, implicating) -> dict | None:
    """RAISE every `default` report on the card to `elevated` — the only
    write of `shield_level` in the tree (0006 decided the column mutable:
    "shield_level re-evaluates at route"). It NEVER lowers: the WHERE names
    `default` and no statement anywhere writes `default`. Returns the fact
    the caller seals beside the move, or None when nothing rose.

    OWN-CHAIN IS UNESTABLISHED: the store relates no reporter to a duty
    seat, so the resolved chain cannot be shown to be the reporter's own,
    and §5.0's "elevation stays the fail-safe on genuine ambiguity" decides
    it — sealed as such, presumed never shown as confirmed (0038's form).
    ponytail: the basis becomes `established` the day a reporter-to-seat
    relation exists (member identity, Phase 2)."""
    with conn.cursor() as cur:
        cur.execute("UPDATE spine.reports SET shield_level = 'elevated' "
                    "WHERE tenant_id = %s AND card_id = %s "
                    "AND shield_level = 'default' RETURNING report_id",
                    (tenant_id, card_id))
        raised = sorted(str(r[0]) for r in cur.fetchall())
    if not raised:
        return None
    return {"reports": raised,
            "person_implicating": None if implicating is None else True,
            "own_chain": "unestablished_fail_safe"}


def shield_holder(conn, *, tenant_id: str) -> str | None:
    """Who resolves an elevated case NOW — ARCHITECTURE §5.0's "designated
    shield officer in the tenant registry — who has a named backup (an
    elevated report never deadlocks when the officer is out)", seated by
    ruling 140 on the fictional campus (0129). The officer's handle while
    that seat is active, else the named backup's, else None: the deadlock
    NAMED, never hidden.

    ponytail: "out" is the seat's `active` flag (0092: a seat that has left
    is disabled, never deleted); an availability column the day the
    officer's real rota exists."""
    with conn.cursor() as cur:
        cur.execute("SELECT handle FROM spine.operators WHERE tenant_id = %s "
                    "AND active AND shield_seat IS NOT NULL "
                    "ORDER BY shield_seat = 'backup' LIMIT 1", (tenant_id,))
        row = cur.fetchone()
    return row[0] if row else None


def route_card(conn, *, tenant_id: str, card_id: str, issue_class: str,
               entities: list[str], urgency: str, calendar_window: str,
               now, issue_class_run: str | None = None,
               implicating=NOT_JUDGED) -> Assignment | RoutingException:
    """Resolve, then move the card and seal the reason — atomically.

    The card must be in `triaged`: §5.9 rules routing out of triage, and
    a card further along belongs to whatever moved it.

    **THE LEAF IT ROUTED ON IS SEALED — F-010 (A), the founder's ruling
    of 2026-09-02.** `issue_class` rides into the payload of ALL THREE
    sealing branches below, because the leaf is a fact of the ROUTING
    ACT whether the walk resolved an owner or excepted: the same card,
    excepted here and placed by a human through `override`, was still
    routed on this leaf, and the record that forgets which one cannot be
    repaired. Before this, the machine-confident path
    (`walk.py::understand_and_route`) routed on U2's leaf and sealed it
    nowhere a card reader could see — it lived only in `ai_runs` — so
    `verification.py::attest_verification` refused every machine-routed
    card. It now reads this key when no ratification exists; a
    ratification, when present, always wins.

    **`issue_class_run` IS THE RUN THAT CHOSE THE LEAF, NOT THE ROUTING**
    (the same ruling's residue clause: *"the routing seal also carries
    the run's reference so a backfill is provable"*). Routing is not a
    model act; this is the `spine.ai_runs` row id whose U2 claim the leaf
    came from, so a reader can prove the sealed class against the
    immutable row that produced it. `None` is LAWFUL and means the leaf
    came from somewhere other than a run of this pass — `worker.py::
    _route_ratified` routes on a leaf a NAMED HUMAN ratified, whose proof
    is the `claim.ratified` seal already on the card's chain. It is never
    back-filled with a guess, the discipline `ai_runs.provider` already
    has.

    **`implicating` IS AC-16's RETRO-ELEVATION (§5.0, TCR-1).** When an
    owner resolves and the determination is not a sealed `False`, the
    card's reports RISE to `elevated` in the same transaction as the move,
    and the elevated branch below then refuses the chain — the raise sealed
    in its payload as `shield_raised`. `NOT_JUDGED` (the default) raises
    nothing.
    """
    # `resolve` reads through the routing views and takes a CURSOR; this
    # takes a connection because it must own a transaction for §5.7's
    # atomicity. The first version handed `conn` straight through and
    # psycopg said so immediately — the kind of mistake a type checker
    # would have caught and a comment would not.
    with conn.cursor() as cur:
        outcome = resolve(cur, tenant_id=tenant_id, issue_class=issue_class,
                          entities=entities, urgency=urgency,
                          calendar_window=calendar_window, now=now)
    answers = shield_answers(conn, tenant_id=tenant_id, card_id=card_id)
    # ONE transaction from the raise to the seal: a refused move takes the
    # raise back with it (commit_action nests as a savepoint).
    with conn.transaction():
        return _route_resolved(conn, tenant_id, card_id, outcome,
                               issue_class, issue_class_run, implicating,
                               answers)


def _route_resolved(conn, tenant_id, card_id, outcome, issue_class,
                    issue_class_run, implicating, answers):
    """`route_card`'s three sealing branches, inside its transaction."""
    raised = (_raise_shield(conn, tenant_id, card_id, implicating)
              if isinstance(outcome, Assignment) and _raises(implicating)
              else None)
    if isinstance(outcome, Assignment) and _card_is_elevated(
            conn, tenant_id, card_id):
        # **W6-3's EXISTENCE-SCOPING, the routing half (0038).** The
        # resolved chain — owner + backups, the seats that would have
        # RECEIVED the card — is the PRESUMPTIVE implicated chain of an
        # elevated report, derived from the actual walk and never
        # hand-picked. Handing the card to that chain is the maximal
        # existence leak, so the machine refuses: `routing_exception`,
        # with the reason, the scope, and the scope's BASIS sealed —
        # presumed is never shown as confirmed, and a named human takes
        # it from there (§5.2's override path is untouched by design:
        # the machine binds its own power, never the human's).
        scope = sorted({outcome.owner_ref, *outcome.backups})
        reason = (
            "elevated card: the resolved chain is presumptively "
            "implicated (W6-3), and no shield-cleared assignment "
            "surface exists yet (0015) — a named human must place this "
            "card")
        payload = {
            "reason": reason,
            "issue_class": issue_class,
            "issue_class_run": issue_class_run,
            "implicated_scope": scope,
            "implicated_scope_basis": "presumed_from_resolved_chain",
            "reached": list(outcome.reached),
            "unknown_entities": list(outcome.unknown_entities),
            "graph_release": outcome.release_id,
            "shield_judged": _judged(implicating),
            "shield_answers": answers,
            **_actor("route.resolve"),
        }
        if raised:
            payload["shield_raised"] = raised
        # AC-16 leg 4: the case is ASSIGNED, in its sealed record, to the
        # shield seat that holds now (officer, else the named backup).
        payload["shield_holder"] = shield_holder(conn, tenant_id=tenant_id)
        commit_action(conn, tenant_id, card_id, "routing_exception", payload,
                expect_base="triaged", implicated_refs=scope)
        # `partial_path=()` on purpose: returning the walk would hand
        # the caller the chain hop by hop. The sealed record names the
        # protected set exactly once, as `implicated_scope`, where the
        # audit needs it — a return value is not the audit.
        return RoutingException(
            reason=reason, reached=outcome.reached, partial_path=(),
            release_id=outcome.release_id,
            unknown_entities=outcome.unknown_entities)

    if isinstance(outcome, Assignment):
        payload = {
            "owner_ref": outcome.owner_ref,
            "issue_class": issue_class,
            "issue_class_run": issue_class_run,
            "backups": list(outcome.backups),
            "accepted_sla_minutes": int(
                outcome.accepted_sla.total_seconds() // 60),
            "ack_deadline": outcome.ack_deadline.isoformat(),
            "graph_release": outcome.release_id,
            # **THE RULE PATH IS SEALED, NOT JUST RETURNED.** §5.2 asks
            # for routing to be "explainable and replayable"; a reason
            # that lives only in a return value explains nothing to
            # anyone reading the record a year later.
            "rule_path": [list(step) for step in outcome.rule_path],
            # **THE SEALED SUCCESS RECORD USED TO CLAIM A COMPLETENESS
            # IT DID NOT HAVE.** The refusal branch below has always
            # sealed both buckets; this one sealed neither, so a card
            # that named two assets — one owned, one the release has
            # never heard of — sealed as a clean routing with no trace
            # that half the report was invisible. In a table that
            # forbids repair.
            #
            # That is *presumed versus confirmed* at the routing layer:
            # the record reads as "this was routed" when what happened
            # was "the part of this we could see was routed". An
            # operator reading it a year later cannot tell the
            # difference, and the person who reported the second asset
            # is the one who pays.
            "reached": list(outcome.reached),
            "unknown_entities": list(outcome.unknown_entities),
            "shield_judged": _judged(implicating),
            "shield_answers": answers,
            **_actor("route.resolve"),
        }
        commit_action(conn, tenant_id, card_id, "routing_success", payload,
                expect_base="triaged")
    else:
        payload = {
            "reason": outcome.reason,
            "issue_class": issue_class,
            "issue_class_run": issue_class_run,
            "reached": list(outcome.reached),
            "partial_path": [list(step) for step in outcome.partial_path],
            "unknown_entities": list(outcome.unknown_entities),
            "graph_release": outcome.release_id,
            "shield_judged": _judged(implicating),
            "shield_answers": answers,
            **_actor("route.resolve"),
        }
        commit_action(conn, tenant_id, card_id, "routing_exception", payload,
                expect_base="triaged")
    return outcome


#: Fork F-2's refusal, read by the placing operator (console 409). Class 3:
#: DRAFT until the founder's weekly lock (ruling 147; ruling 259).
SHIELD_PLACEMENT_REFUSED = (
    "{actor} may not place this shielded card: only the campus shield "
    "officer or its named backup may. (DRAFT, not locked)")


def _refuse_unless_a_shield_seat(conn, tenant_id, actor_ref) -> None:
    """FORK F-2, decided by the hand under ruling 265 (delegation), on
    ARCHITECTURE §7.1's words: "only the tenant's designated shield officer
    resolves them". An elevated card is placed by the shield seat's holder
    or its named backup — an ACTIVE seat holding `shield_seat` (0129) — and
    by no one else; the refusal names the seat. 0038's "the HUMAN override
    path is untouched BY DESIGN" stands for the shield holder: the boundary
    is who, and the machine still binds only its own power.
    ponytail: the seats are 0129's fictional pair until REG-1's campus
    registry (ruling 259, class 5) seats them."""
    with conn.cursor() as cur:
        cur.execute("SELECT EXISTS (SELECT 1 FROM spine.operators WHERE "
                    "tenant_id = %s AND handle = %s AND active AND "
                    "shield_seat IS NOT NULL)", (tenant_id, actor_ref))
        if not cur.fetchone()[0]:
            raise ValueError(SHIELD_PLACEMENT_REFUSED.format(
                actor=actor_ref))


def override(conn, *, tenant_id: str, card_id: str, owner_ref: str,
             actor_ref: str, reason: str, implicating=NOT_JUDGED) -> None:
    """§5.2's "a human can always override (override recorded with
    reason)" — `manual_route`, out of `routing_exception`.

    **THE REASON IS REQUIRED, AND EMPTINESS IS REFUSED.** An override
    with a blank reason is the same record as no reason at all, and the
    sentence in §5.2 is not "an override may carry a reason". A field
    that may be empty teaches every caller that it is optional.

    The actor is a NAMED HUMAN, not a system job. Everything else in this
    module seals `{"type": "system_job"}` because the graph decided;
    here a person did, and the record must be able to tell those apart.

    **THIS ACT SEALS NO LEAF, AND THAT IS DELIBERATE (F-010 (A)).**
    `route_card` above seals the `issue_class` it routed on; an operator
    naming an OWNER is not naming an issue CLASS, and a payload that
    carried one here would be this act asserting a verdict its human
    never gave. The consequence is load-bearing for
    `verification.py::attest_verification` and is stated there too:
    `manual_route` refines to `route.resolved` — the SAME literal the
    routing success seals — so an excepted-then-overridden card has a
    NEWER `route.resolved` carrying no leaf in front of the
    `route.exception` that carries one. Attestation therefore selects on
    the KEY'S PRESENCE, never on the literal alone; reading "the newest
    route seal" would find this payload and refuse a card whose leaf is
    two rows back.

    **OWNERSHIP RESOLVING HERE IS AC-16's LATER RESOLUTION.** A card that
    reached `routing_exception` with no owner had no chain to raise against;
    the human's placement names one, so `implicating` raises the shield now,
    sealed in this payload as `shield_raised`. ~~The placement itself is
    never refused (the machine binds its own power, never the human's —
    0038)~~ — CHANGED 2026-10-13 (fork F-2, ruling 265's delegation): an
    elevated card — elevated before, or by this placement's own raise — is
    placed only by a shield seat (`_refuse_unless_a_shield_seat`); every
    other placement is untouched. A placement away never lowers anything.

    **`actor_ref` IS TRUSTED AS GIVEN (door 5029's A5, round 5).** This
    function cannot tell who called it: the shield-seat check above asks
    whether the HANDLE it was handed holds an active seat, not whether that
    seat's holder is the caller. The authenticated boundary is the
    console's `/route` (`api/console_api.py`), which passes the signed-in
    session's handle and no caller-chosen actor (`ManualRouteIn` forbids
    extra fields). Any new caller must take `actor_ref` from an
    authenticated seat the same way.
    ponytail: the trust is in the caller; a signed actor token is the
    upgrade if a second, unauthenticated caller ever appears.
    """
    if not has_visible_character(reason):
        raise ValueError(
            "an override needs a recorded reason: §5.2 says the override "
            "IS recorded with one, and a blank string is not a reason — it "
            "is the absence of one wearing the shape of a field")
    if not has_visible_character(actor_ref):
        raise ValueError(
            "an override needs a named human: 'a human can always "
            "override' is only a governance fact if the record says WHICH")
    if not has_visible_character(owner_ref):
        raise ValueError(
            "an override places the card ON a named desk: a blank owner_ref "
            "would seal a placement owned by nobody into an unrepairable "
            "record — the same absence-wearing-a-field's-shape this function "
            "already refuses in a reason")
    payload = {
        "owner_ref": owner_ref,
        "override_reason": reason,
        "overrides": "routing_exception",
        "shield_judged": _judged(implicating),
        "shield_answers": shield_answers(conn, tenant_id=tenant_id,
                                         card_id=card_id),
        "_actor": {"type": "human", "ref": actor_ref},
    }
    with conn.transaction():
        raised = (_raise_shield(conn, tenant_id, card_id, implicating)
                  if _raises(implicating) else None)
        if raised:
            payload["shield_raised"] = raised
        if _card_is_elevated(conn, tenant_id, card_id):
            _refuse_unless_a_shield_seat(conn, tenant_id, actor_ref)
        commit_action(conn, tenant_id, card_id, "manual_route", payload,
                expect_base="routing_exception")
