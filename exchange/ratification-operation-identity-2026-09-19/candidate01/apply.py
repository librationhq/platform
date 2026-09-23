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

from appeal_security_fence import enter_security_admission, enter_source_write

import json
from uuid import UUID

from packages.spine.reasons import has_visible_character
from packages.spine.route.resolve import Assignment, RoutingException, resolve
from packages.spine.statespec.model import (
    Base, CardState, INTERNAL_ACTIONS, Protect, Resolve, REFINEMENT, actions)


def _action(name):
    for act in actions():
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


def _guard_and_effect(action_name, base_now, resolve_now=None):
    """Ask the statespec what this action requires and produces.

    `resolve_now` widens the fiction by exactly the one axis the caller
    EXPECTS (and `commit_action`'s CAS re-asserts at the write) — it is
    a caller's claim, never a read; every other axis stays at its
    default, so the ⚠ contract below still governs."""
    act = _action(action_name)
    if resolve_now is None:
        before = CardState(base=Base(base_now))
    else:
        before = CardState(base=Base(base_now), resolve=Resolve(resolve_now))
    if not act.guard(before):
        raise ValueError(
            f"the statespec forbids {action_name!r} from {base_now!r}"
            + (f" (resolve {resolve_now!r})" if resolve_now else ""))
    after = act.effect(before)
    return after


def commit_action(conn, tenant_id, card_id, action_name, payload, expect_base,
                  implicated_refs=None, literal=None, expect_resolve=None, *,
                  staging_id: UUID | None = None) -> UUID | None:
    """One transaction, §5.7: the card moves and its proof event stages
    together, or neither happens.

    Returns the UUID returned by the actual staging INSERT, or None for an
    INTERNAL action. Omission keeps the database's staging-ID default; an
    explicit UUID never requests upsert, reconciliation or silent deduplication.
    A successful return identifies the pending row in this transaction. The
    enclosing typed tenant owner may still roll back: callers expose a result
    only after that owner exits successfully. This is not publication proof.

    **PUBLIC because it is the statespec's engine, not routing's private
    helper** (renamed from `_commit`, 2026-08-27). It computes the state
    change from `statespec/model.py`'s own effect function and seals the
    literal `REFINEMENT` maps, and §5.9's triage exits (`triage/ratify.py`)
    drive it too.

    **⚠ ITS CONTRACT IS NARROWER THAN "ANY DECLARED ACTION", and the first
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
    is not made in passing. The
    alternative was a second copy of the CAS-and-seal, which this module's
    own header calls out: "A second copy of a state machine is a second
    thing to keep true; when they disagree, the one that moves real cards
    wins and the proven one becomes decoration."

    **`expect_resolve=` — THE ONE-AXIS WIDENING, still a CAS (2026-09-01,
    the G-18 ③ arc: acknowledgment drives `resolve_ack`).** The resolve
    track's own actions guard on `s.resolve`, which the fiction above
    defaulted to `none` — so the engine refused the very transitions the
    statespec declares. `expect_resolve` is the same shape `expect_base`
    has always been: a caller's EXPECTATION, fed to the guard's fiction
    AND re-asserted in the UPDATE's `WHERE`, never a read — the cost of
    the CAS is unchanged. When it is passed, `protect` is left untouched
    at the write (a resolve-axis effect computed from the fiction would
    otherwise overwrite the card's REAL protect with the fiction's
    default — the exact clobber the ⚠ paragraph predicts), and an action
    whose effect DOES move protect is refused rather than half-applied.
    Every other axis keeps the ⚠ contract: the DATABASE is its guard.
    **The foot-gun this leaves, named (the door, 2026-09-01):** the two
    modes write protect DIFFERENTLY for the SAME base-only action —
    driven, `early_not_campus` with `expect_resolve=None` writes the
    fiction's `none` over a real `guiding` (HEAD's exact behavior, kept
    on purpose: legacy diffs measured 0), while `expect_resolve='none'`
    preserves it. Passing `expect_resolve` to a base-only action changes
    what that action writes; a caller reaching for it must mean to.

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
    and the lesson is not re-earned here.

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
    # A supplied identity is an internal typed association, never permission.
    # Validate before acquiring a fence or changing the card. INTERNAL actions
    # have no staging row to identify; they retain their None return.
    if staging_id is not None and not isinstance(staging_id, UUID):
        raise TypeError("staging_id must be a UUID or None.")
    if staging_id is not None and action_name in INTERNAL_ACTIONS:
        raise ValueError("An INTERNAL action has no staging identity.")
    enter_source_write(conn, tenant_id=tenant_id)
    after = _guard_and_effect(action_name, expect_base, expect_resolve)
    if action_name in INTERNAL_ACTIONS:
        if literal is not None:
            raise ValueError(
                f"{action_name!r} is an INTERNAL action: it seals nothing "
                "itself — its record is the surrounding act's own seal, "
                "staged by the caller in the same transaction — so there "
                "is no refinement row to check a word against, and a "
                "caller does not get to mint one at the write")
    elif literal is None:
        literal = _literal(action_name)
    elif literal not in REFINEMENT[action_name]:
        raise ValueError(
            f"{action_name!r} seals one of {REFINEMENT[action_name]!r} and "
            f"{literal!r} is not one of them: the statespec's refinement "
            "map is the law for what an action seals, and a caller does not "
            "get to add a word to it at the write")
    protect_value = after.protect.value
    if expect_resolve is not None:
        # The fiction's protect is its DEFAULT (`none`): writing it back
        # would clobber the card's real protect axis. A resolve-expecting
        # call therefore leaves protect untouched — and an action whose
        # effect DID move protect off the default is refused whole rather
        # than half-applied.
        if after.protect is not Protect.NONE:
            raise ValueError(
                f"{action_name!r} moves the protect axis, which an "
                "expect_resolve call deliberately does not write: this "
                "engine will not half-apply an effect")
        protect_value = None
    with conn.transaction():
        with conn.cursor() as cur:
            # `implicated_refs=None` means DO NOT TOUCH — the COALESCE
            # keeps one static statement instead of a branching UPDATE.
            # The only caller passing a value is the elevated refusal
            # (0038): the scope rides the same CAS transaction as the
            # state move and the seal, or none of the three happen.
            # `protect` and `resolve` ride the same COALESCE shape:
            # a NULL protect_value preserves the card's own protect, and
            # a NULL expect_resolve asserts nothing (the column is
            # NOT NULL by 0003, so `resolve = resolve` is always true).
            cur.execute(
                "UPDATE spine.cards SET base = %s, resolve = %s, "
                "protect = COALESCE(%s, protect), "
                "implicated_refs = COALESCE(%s, implicated_refs) "
                "WHERE tenant_id = %s AND card_id = %s "
                "AND base = %s AND resolve = COALESCE(%s, resolve)",
                (after.base.value, after.resolve.value, protect_value,
                 implicated_refs, tenant_id, card_id, expect_base,
                 expect_resolve))
            if cur.rowcount != 1:
                cur.execute("SELECT base, resolve FROM spine.cards WHERE "
                            "tenant_id = %s AND card_id = %s",
                            (tenant_id, card_id))
                row = cur.fetchone()
                # The sentence names only the axes the caller ASSERTED:
                # a legacy (base-only) call reads exactly as it did
                # before `expect_resolve` existed — `'triaged'` and
                # `'active'`, never `('triaged', None)` — and a
                # resolve-expecting call names both halves.
                if expect_resolve is None:
                    expected, found = expect_base, (row[0] if row else None)
                else:
                    expected = (expect_base, expect_resolve)
                    found = tuple(row) if row else None
                raise ValueError(
                    f"{action_name!r} expected the card in {expected!r} "
                    f"and found {found!r}: something else has moved it, and "
                    "routing must not write over whatever that was")
            if literal is not None:
                if staging_id is None:
                    cur.execute(
                        "INSERT INTO spine.event_staging (tenant_id, card_id, "
                        "literal, payload) VALUES (%s, %s, %s, %s) "
                        "RETURNING staging_id",
                        (tenant_id, card_id, literal, json.dumps(payload)))
                else:
                    cur.execute(
                        "INSERT INTO spine.event_staging (staging_id, tenant_id, "
                        "card_id, literal, payload) VALUES (%s, %s, %s, %s, %s) "
                        "RETURNING staging_id",
                        (staging_id, tenant_id, card_id, literal, json.dumps(payload)))
                return cur.fetchone()[0]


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



def _machine_issue_basis(conn, *, tenant_id: str, card_id: str, leaf: str,
                        u2_run_id: str) -> dict:
    """Validate the supplied, actually recorded U2 identity; never find one.

    The walk supplies this pass's committed record_step return. Producer-time
    validation establishes the stored step/card/leaf association before the
    route is sealed, not served-model quality or
    an authenticated human decision. It grants no recovery or legacy backfill.
    """
    enter_security_admission(conn, tenant_id=tenant_id)
    if not isinstance(leaf, str) or not has_visible_character(leaf):
        raise ValueError("Machine routing requires its recorded issue leaf.")
    if not isinstance(u2_run_id, str):
        raise ValueError("Machine routing requires its actual U2 run reference.")
    try:
        run_id = str(UUID(u2_run_id))
    except (ValueError, TypeError, AttributeError) as exc:
        raise ValueError("Machine routing requires a valid U2 run reference.") from exc
    with conn.cursor() as cur:
        cur.execute(
            "SELECT output->>'leaf', output->>'abstained' FROM spine.ai_runs "
            "WHERE tenant_id = %s AND card_id = %s AND run_id = %s AND step = 'u2'",
            (tenant_id, card_id, run_id))
        row = cur.fetchone()
    if row is None or row[0] != leaf or row[1] == "true":
        raise ValueError("The supplied U2 run does not establish this card's routed leaf.")
    return {"leaf": leaf, "leaf_source": "machine", "u2_run_id": run_id}


def route_card(conn, *, tenant_id: str, card_id: str, issue_class: str,
               entities: list[str], urgency: str, calendar_window: str,
               now, u2_run_id: str | None = None) -> Assignment | RoutingException:
    """Resolve, then move the card and seal the reason — atomically.

    The card must be in `triaged`: §5.9 rules routing out of triage, and
    a card further along belongs to whatever moved it. An explicit U2 run
    reference is this machine pass's actual record_step result (F-010). Human
    and direct callers omit it; no run is guessed and no machine attribution
    is manufactured for their route.
    """
    # `resolve` reads through the routing views and takes a CURSOR; this
    # takes a connection because it must own a transaction for §5.7's
    # atomicity. The first version handed `conn` straight through and
    # psycopg said so immediately — the kind of mistake a type checker
    # would have caught and a comment would not.
    enter_security_admission(conn, tenant_id=tenant_id)
    basis = ({"leaf": issue_class} if u2_run_id is None else
             _machine_issue_basis(conn, tenant_id=tenant_id, card_id=card_id,
                                 leaf=issue_class, u2_run_id=u2_run_id))
    with conn.cursor() as cur:
        outcome = resolve(cur, tenant_id=tenant_id, issue_class=issue_class,
                          entities=entities, urgency=urgency,
                          calendar_window=calendar_window, now=now)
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
            "implicated_scope": scope,
            "implicated_scope_basis": "presumed_from_resolved_chain",
            "reached": list(outcome.reached),
            "unknown_entities": list(outcome.unknown_entities),
            "graph_release": outcome.release_id,
            **_actor("route.resolve"),
        }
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
            **basis,
            "owner_ref": outcome.owner_ref,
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
            **_actor("route.resolve"),
        }
        commit_action(conn, tenant_id, card_id, "routing_success", payload,
                expect_base="triaged")
    else:
        payload = {
            "reason": outcome.reason,
            "reached": list(outcome.reached),
            "partial_path": [list(step) for step in outcome.partial_path],
            "unknown_entities": list(outcome.unknown_entities),
            "graph_release": outcome.release_id,
            **_actor("route.resolve"),
        }
        commit_action(conn, tenant_id, card_id, "routing_exception", payload,
                expect_base="triaged")
    return outcome


def override(conn, *, tenant_id: str, card_id: str, owner_ref: str,
             actor_ref: str, reason: str) -> None:
    """§5.2's "a human can always override (override recorded with
    reason)" — `manual_route`, out of `routing_exception`.

    **THE REASON IS REQUIRED, AND EMPTINESS IS REFUSED.** An override
    with a blank reason is the same record as no reason at all, and the
    sentence in §5.2 is not "an override may carry a reason". A field
    that may be empty teaches every caller that it is optional.

    The actor is a NAMED HUMAN, not a system job. Everything else in this
    module seals `{"type": "system_job"}` because the graph decided;
    here a person did, and the record must be able to tell those apart.
    """
    enter_source_write(conn, tenant_id=tenant_id)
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
        "_actor": {"type": "human", "ref": actor_ref},
    }
    commit_action(conn, tenant_id, card_id, "manual_route", payload,
            expect_base="routing_exception")
