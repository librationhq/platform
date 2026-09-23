"""Apply implemented scalar state-machine actions to the actual stored tuple.

The model owns guards, effects and refinement membership. Surrounding performers
own child mutations, human authority, first/reratification meaning and proof
finalization. This engine stages events; it does not itself fold or seal them.
"""
from __future__ import annotations

import json
from dataclasses import fields
from uuid import UUID

from packages.spine.reasons import has_visible_character
from packages.spine.route.resolve import Assignment, RoutingException, resolve
from packages.spine.statespec.model import (
    Aud, Base, CardState, INTERNAL_ACTIONS, Notice, NoticeObj, Overlay,
    Protect, Resolve, REFINEMENT, actions, live_notice, obligations_met)
from packages.spine.terminal_holds import lock_hold_cards

# The inspected runtime callers implement these actions. A model action being
# declared does not implement its child, correction, transfer or proof performer.
SUPPORTED_ACTIONS = frozenset({
    'operator_ratify', 'routing_success', 'routing_exception', 'manual_route',
    'early_not_campus', 'resolve_ack', 'resolve_start', 'resolve_work_done',
    'resolve_verified',
})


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


def _guard_and_effect(action_name: str, before: CardState) -> CardState:
    """Evaluate one implemented action; never discard an unimplemented effect."""
    if action_name not in SUPPORTED_ACTIONS:
        raise ValueError(f'{action_name!r} has no implemented performer in this engine')
    act = _action(action_name)
    if not act.guard(before):
        raise ValueError(
            f'the statespec forbids {action_name!r} from {before.base.value!r} '
            f'(resolve {before.resolve.value!r}, protect {before.protect.value!r}, '
            f'overlay {before.overlay.value!r}, obligations_met={obligations_met(before)}, '
            f'live_notice={live_notice(before)}, stale_pending={before.stale_pending})')
    after = act.effect(before)
    if not isinstance(after, CardState):
        raise ValueError('The model effect did not produce a CardState')
    unsupported = [field.name for field in fields(CardState)
                   if field.name not in {'base', 'resolve', 'protect'}
                   and getattr(before, field.name) != getattr(after, field.name)]
    if unsupported:
        raise ValueError(f'{action_name!r} changes unimplemented axes {unsupported!r}; '
                         'the effect must be applied whole by its performer')
    return after


def _load_state(cur, tenant_id, card_id) -> CardState:
    """Parent gate first, then plain committed child reads without child locks."""
    try:
        row = lock_hold_cards(cur, tenant_id=tenant_id, card_ids=[card_id])[
            str(UUID(str(card_id)))]
    except LookupError as exc:
        # Existing commit_action callers translate ValueError as a refusal.
        raise ValueError('No card is readable in this campus for this action') from exc
    cur.execute('SELECT audience_idx,status FROM spine.audiences '
                'WHERE tenant_id=%s AND card_id=%s ORDER BY audience_idx',
                (tenant_id, card_id))
    audiences = cur.fetchall()
    positions = {idx: i for i, (idx, _) in enumerate(audiences)}
    cur.execute('SELECT audience_idx,state FROM spine.notices '
                'WHERE tenant_id=%s AND card_id=%s ORDER BY notice_id',
                (tenant_id, card_id))
    notices = []
    for idx, state in cur.fetchall():
        if idx not in positions:
            raise ValueError('A notice audience is not readable on this card; '
                             'the complete state cannot be evaluated')
        notices.append(NoticeObj(Notice(state), positions[idx]))
    base, resolve_now, protect, overlay, prior, stale = row
    return CardState(Base(base), Resolve(resolve_now), Protect(protect),
                     Overlay(overlay), tuple(Aud(status) for _, status in audiences),
                     tuple(notices), Base(prior) if prior is not None else None, stale)


def commit_action(conn, tenant_id, card_id, action_name, payload, expect_base,
                  implicated_refs=None, literal=None, expect_resolve=None):
    """Read, guard, apply and stage in one READ COMMITTED transaction.

    Expected base and optional resolve assert the actual post-lock state; neither
    supplies missing axes or changes effect semantics. Parent locks persist to
    the outer transaction's end. Children are read without row locks: the shared
    committed-hold protocol serializes their commits against this parent gate.

    Only base/resolve/protect effects are implemented here. Other axes must remain
    identical. early_not_campus retains its existing entry with real hold checks;
    this does not implement its outstanding complete terminal proof/reporting act.

    INTERNAL actions stage nothing and reject a literal override. Other actions
    stage exactly a declared REFINEMENT member. Multi-literal actions require the
    caller's choice: triage.ratify owns the first-versus-reratification chain read
    under its existing outer card lock. Membership here does not prove that choice.
    """
    if action_name not in SUPPORTED_ACTIONS:
        raise ValueError(f'{action_name!r} has no implemented performer in this engine')
    if action_name in INTERNAL_ACTIONS:
        if literal is not None:
            raise ValueError(f'{action_name!r} is INTERNAL and stages no literal')
    elif literal is None:
        literal = _literal(action_name)
    elif literal not in REFINEMENT[action_name]:
        raise ValueError(f'{literal!r} is not in REFINEMENT[{action_name!r}]')
    with conn.transaction():
        with conn.cursor() as cur:
            before = _load_state(cur, tenant_id, card_id)
            if before.base.value != expect_base or (expect_resolve is not None
                                                    and before.resolve.value != expect_resolve):
                expected = expect_base if expect_resolve is None else (expect_base, expect_resolve)
                found = before.base.value if expect_resolve is None else (before.base.value, before.resolve.value)
                raise ValueError(f'{action_name!r} expected the card in {expected!r} '
                                 f'and found {found!r}: something else has moved it')
            after = _guard_and_effect(action_name, before)
            if after.base != before.base and after.base.value in {
                    'resolved','closed_unverified','closed_not_campus','merged'}:
                cur.execute('SELECT spine.card_has_receipt_work(%s,%s)',(tenant_id,card_id))
                if cur.fetchone()[0]:
                    raise ValueError('Current emergency engagement remains owed.')
            cur.execute(
                'UPDATE spine.cards SET base=%s,resolve=%s,protect=%s, '
                'implicated_refs=COALESCE(%s,implicated_refs) '
                'WHERE tenant_id=%s AND card_id=%s AND base=%s AND resolve=%s',
                (after.base.value, after.resolve.value, after.protect.value,
                 implicated_refs, tenant_id, card_id, before.base.value,
                 before.resolve.value))
            if cur.rowcount != 1:
                raise ValueError('The actual card state changed before its effect was applied')
            if literal is not None:
                cur.execute(
                    'INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) '
                    'VALUES(%s,%s,%s,%s)',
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
               now) -> Assignment | RoutingException:
    """Resolve, then move the card and seal the reason — atomically.

    The card must be in `triaged`: §5.9 rules routing out of triage, and
    a card further along belongs to whatever moved it.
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
