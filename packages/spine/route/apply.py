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
                  implicated_refs=None, literal=None, expect_resolve=None):
    """One transaction, §5.7: the card moves and its proof event stages
    together, or neither happens.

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
                cur.execute(
                    "INSERT INTO spine.event_staging (tenant_id, card_id, "
                    "literal, payload) VALUES (%s, %s, %s, %s)",
                    (tenant_id, card_id, literal, json.dumps(payload)))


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


def route_card(conn, *, tenant_id: str, card_id: str, issue_class: str,
               entities: list[str], urgency: str, calendar_window: str,
               now, issue_class_run: str | None = None
               ) -> Assignment | RoutingException:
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
        "_actor": {"type": "human", "ref": actor_ref},
    }
    commit_action(conn, tenant_id, card_id, "manual_route", payload,
            expect_base="routing_exception")
