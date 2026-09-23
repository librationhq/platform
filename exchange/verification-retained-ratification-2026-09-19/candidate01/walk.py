"""The walk orchestrators — the seams that carry a real card across the
layer boundaries §5 draws. Seam 1b (here) is the FRONT: understand →
route. Seam 1a (`notify/draft.py::assess_and_draft`) is the back. The
prospective combined entry owns their deterministic tail after model work.

**1b lives ABOVE the layers, never inside one.** `run_pipeline`
(understand) and `route_card` (route) do not know about each other; an
orchestrator that depends on both — and that neither depends on — is
where the wire belongs, so the layers stay independently true.
"""
from __future__ import annotations

import psycopg

from appeal_security_fence import enter_security_admission

from packages.spine.notify.draft import assess_and_draft
from packages.spine.route.apply import route_card
from packages.spine.route.resolve import Assignment
from packages.spine.tenancy import (
    TenantContextError, assert_session_tenant, tenant_transaction)
from packages.spine.statespec.model import Base, CardState, actions
from packages.spine.understand.pipeline import (
    _READ_THE_GRAPH_RELEASE, run_pipeline)


def understand_route_and_draft(conn, *, tenant_id: str, card_id: str, call,
                               prompts: dict, input_refs: list, model_for,
                               taxonomy_release: str, calendar_window: str, now,
                               health, persistence_dsn: str, provider: str | None = None,
                               graph_release=_READ_THE_GRAPH_RELEASE) -> dict:
    """Understand, then atomically advance/route/assess/draft when allowed.

    This deliberately replaces the route-only entry; callers must migrate.
    run_pipeline returns before the deterministic tail owns a transaction.
    The tail invokes no provider call or wait; abandoned threads may survive.
    The returned `draft` is None when assessment did not run, or the actual
    assessment result (whose notice_id may be None for zero recipients).
    Tail results are returned only after owner commit and connection close.

    **`health` is REQUIRED — the caller DECIDES the breaker, and a
    production caller hands the DURABLE one** (`DbProviderHealth` under
    `HEALTH_PROVIDER`, founder ruling Q-14): outages must accumulate where
    §5.1a(iii)'s intake surface reads them, or `is_open` is structurally
    always-false and the 911 interstitial can never fire. A `health=None`
    default here silently manufactured a FRESH in-memory breaker per call —
    exactly the hole the old interstitial-debt tripwire named — so there is
    no default: every caller states its breaker, and the tripwire's
    successor (`test_pipeline`) pins this signature.

    `provider` (0105, D-094) is the `router.PROVIDERS` key `call` was built
    for, passed straight through to `run_pipeline`, which seals it into
    `ai_runs.provider` on every step. `None` is the legacy shape and seals
    NULL — a caller that carried no route is never back-filled with a guess.

    `run_pipeline` returns the sealed claims AND the route signal it
    already computed (`_needs_an_operator`/`_gated`, §5.1). For
    `route == "continue"` this advances the card understanding→triaged
    and hands `route_card` the three routing inputs the claims carry;
    the result adds `issue_class`, `entities`, `urgency`, and `outcome`
    (`Assignment | RoutingException`). Assignment also gets its first
    assessment/draft in the same transaction. For `triage_review` the pipeline
    has ALREADY parked the card for a named human — the machine stops,
    and nothing is routed.

    **THE FOUR ROUTE INPUTS ARE MEASURED, NOT INVENTED** (fix_plan 1b):
    `issue_class` = U2's leaf · `entities` = U3's TOP-RANKED resolved
    entity (exactly one — see the in-body note; §5.1's ambiguity gate is
    why) · `urgency` = U4's urgency · `calendar_window` has NO claim
    source and is the caller's clock+policy window (e.g.
    `business_hours`), passed in, never fabricated from a claim.
    """
    # `graph_release` RIDES THROUGH UNTOUCHED: one release per pass, the
    # one the caller read when it assembled the mind — the same discipline
    # `taxonomy_release` has always had (f89d4c7 F-1).
    result = run_pipeline(
        conn, tenant_id=tenant_id, card_id=card_id, call=call,
        prompts=prompts, input_refs=input_refs, model_for=model_for,
        taxonomy_release=taxonomy_release, health=health, provider=provider,
        graph_release=graph_release, persistence_dsn=persistence_dsn)
    claims, route = result["claims"], result["route"]
    run_refs = result["run_refs"]
    landed = bool(result.get("landed"))

    if route == "continue" and landed:
        # **HIS RULED SENTENCE, IMPLEMENTED VERBATIM (D-137 ruling 1):**
        # *"the route upgrades lawfully (triage_review → the mind's
        # verdict as an enrichment event)"* and *"landing is sticky;
        # operators are never yanked."* A landed card already sits with
        # an operator; the confident verdict ENRICHES it — the
        # conclusion seal carries `route: "continue"` +
        # `needs_operator: false` beside the claims — and the machine
        # neither advances the card out from under a human's hands nor
        # auto-routes it. The walk reports the mind's verdict honestly
        # (graders grade the JUDGMENT); the release is an operator act.
        # (The first D-137 door's F-1: without this leg the advance's
        # CAS raised a FALSE "something else moved it" on every
        # healthy-slow pass, and the tranche reported the cure as the
        # disease.)
        return {"route": "continue", "landed": True,
                "outcome": None, "claims": claims, "run_refs": run_refs, "draft": None}

    if route != "continue":
        # **THE MACHINE STOPS.** The pipeline moved the card to
        # `triage_review` (§5.9 `pipeline_abstain`) because a step
        # abstained, U1 gated it, U2 could not route it, or U3 was
        # ambiguous — and a NAMED HUMAN ratifies it (`operator_ratify`)
        # on a triage surface that does not exist yet. Auto-routing a
        # card the model was not confident about would be the
        # "guessed entity" §5.1 forbids, one layer up. Nothing is routed.
        return {"route": route, "landed": landed,
                "outcome": None, "claims": claims, "run_refs": run_refs, "draft": None}

    tail = _finish_machine_tail_owned(
        conn, tenant_id=tenant_id, card_id=card_id, claims=claims,
        u2_run_id=run_refs["u2"],
        persistence_dsn=persistence_dsn, calendar_window=calendar_window, now=now)
    return {**tail, "claims": claims, "run_refs": run_refs}


def _finish_machine_tail_owned(conn, *, tenant_id: str, card_id: str,
                                claims: dict, u2_run_id: str, persistence_dsn: str,
                                calendar_window: str, now) -> dict:
    """Own only the current pass's deterministic advance, route and first draft.

    No provider replay or durable pass identity is created here. A definite
    rollback leaves the earlier completion for the existing waiting-human
    recovery. An uncertain commit/close error does not prove rollback.
    """
    if not isinstance(persistence_dsn, str) or not persistence_dsn.strip():
        raise ValueError("Machine tail requires an explicit database DSN.")
    if (conn.closed or not conn.autocommit
            or conn.info.transaction_status != psycopg.pq.TransactionStatus.IDLE):
        raise TenantContextError("Machine tail requires an idle autocommit worker connection.")
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
    with psycopg.connect(persistence_dsn, autocommit=True) as work:
        with tenant_transaction(work, tenant_id=tenant_id):
            # X precedes advance's card lock and every route/assessment read.
            # The shared pipeline persistence helper must not own this unit.
            enter_security_admission(work, tenant_id=tenant_id)
            _advance_to_triaged(work, tenant_id=tenant_id, card_id=card_id)

            u2, u3, u4 = claims["u2"], claims["u3"], claims["u4"]
            # **U3'S RESOLVED ENTITY IS THE TOP-RANKED CANDIDATE, not the whole
            # candidate list.** §5.1 makes U3 a RANKED resolution whose gate is
            # the top-1/top-2 gap (`_ambiguous`): a confident ("continue") card is
            # one where the top candidate clearly won, so the lower-ranked ones
            # are the alternatives the model considered and DISCARDED — never
            # additional affected entities. A report that genuinely implicated two
            # entities at once would show a small top-1/top-2 gap, trip
            # `_ambiguous`, and route to a HUMAN — so the confident path resolves
            # exactly one entity. That is a property of §5.1's U3 gate, not a
            # choice made here.
            ranked = sorted(u3.candidates, key=lambda c: c.rank)
            entities = [ranked[0].entity_ref]
            outcome = route_card(
                work, tenant_id=tenant_id, card_id=card_id, issue_class=u2.leaf,
                entities=entities, urgency=u4.urgency,
                calendar_window=calendar_window, now=now,
                u2_run_id=u2_run_id)
            # **`safety_adjacent` RIDES OUT WITH `urgency`, AND IT WAS MISSING —
            # measured by ARC-δ's worker, which is the first thing that ever
            # carried this return on to §5.6's composition.** U4 answers TWO
            # questions about a card's class and only one of them was reaching a
            # caller: `notices.safety_adjacent` is the column Q-38's ratified
            # carve-out reads (a safety-adjacent notice overrides a member's
            # routine opt-out), so an orchestrator drafting from this dict could
            # only ever compose notices that were not safety-adjacent — a silent
            # narrowing of the one band that exists to reach someone in danger.
            # Adding the key changes no existing caller: a dict that grows a key
            # breaks nothing that does not ask for it.
            draft = None
            if isinstance(outcome, Assignment):
                draft = assess_and_draft(
                    work, tenant_id=tenant_id, card_id=card_id,
                    entities=entities, owner_ref=outcome.owner_ref, now=now,
                    urgency=u4.urgency, safety_adjacent=u4.safety_adjacent)
            result = {"route": "continue", "landed": False,
                    "issue_class": u2.leaf, "entities": entities,
                    "urgency": u4.urgency, "safety_adjacent": u4.safety_adjacent,
                    "outcome": outcome, "draft": draft}

    return result


def _advance_to_triaged(conn, *, tenant_id: str, card_id: str) -> None:
    """§5.9 `pipeline_complete`: understanding → triaged, for a confident
    card — the move `run_pipeline` DELIBERATELY defers to the orchestrator
    (its own comment: it builds only the `triage_review` transition, and
    "the rest of the machine is the orchestrator's").

    **IT RIDES THE PIPELINE'S ALREADY-SEALED EVENT; IT DOES NOT
    RE-SEAL.** `pipeline_complete`'s literal IS
    `understand.pipeline_completed` (statespec `REFINEMENT`), and the
    pipeline already stages exactly that — for the console, regardless of
    route, so it can tell "understood" from "declined." Sealing it again
    would be a SECOND `pipeline_completed` for one card, which the
    console reads. So this applies the statespec EFFECT (base + resolve +
    protect, computed from the model rather than hand-copied — the same
    source `route/apply.py` reads) via a compare-and-swap, and seals
    nothing.

    **RESIDUAL, STATED (fix_plan 1b; cost measured by the piece-3 door):**
    the pipeline's seal and this move are in different transactions. A
    crash between leaves the card in `understanding` with the event
    already staged. **THE NARROW RECOVERY IS THIS FUNCTION ALONE — never
    a re-run of the whole orchestrator:** the door measured the full
    re-run minting a SECOND `understand.pipeline_completed` (the exact
    duplicate this docstring forbids, into the INSERT-only chain the
    console reads) plus eight re-spent provider calls in immutable
    `ai_runs`. ~~"No automated recovery exists yet"~~ — RETIRED
    2026-08-28 (R-1): the recovery EXISTS and obeys this sentence —
    `worker._recover_sealed_strand` finds the staged completed event and
    calls `_advance_to_triaged` only, before any re-run can be
    considered (the degraded/triage_review routes move atomically with
    their seal, so a completed event beside an `understanding` card can
    only be this gap). The recovered card lands in the UNCLAIMED
    `triaged` backlog — counted by organ 6, worked by nothing,
    ~~"timed by no clock; the onward member is founder-lane and docketed
    in the R-1 banner"~~ — RETIRED 2026-08-29 (the 4AM council's R-1
    ruling, "(a) the waiting-clock arm"): `triaged` joined
    `escalation.py`'s `_CARD_WAITING_BASES`, so W14-4's birth-age clock
    now reaches these cards, and the onward member is no longer docketed
    but ruled. His ruling; this hand only corrects the sentence, which
    went false the hour the arm landed — and corrects it by STRIKING,
    the form its own neighbour six lines above uses, because the old
    words are kept for the reason they were right (the helper says
    this plainly at the call). A stricter design would fold seal and move into
    one transaction, which would require the pipeline to defer the seal
    too.
    """
    # Computed from the statespec, never hand-copied: a second copy of a
    # state machine is a second thing to keep true, and the one that
    # moves real cards wins when they disagree (route/apply.py's lesson).
    act = next(a for a in actions() if a.name == "pipeline_complete")
    before = CardState(base=Base("understanding"))
    if not act.guard(before):
        raise ValueError(
            "the statespec forbids pipeline_complete from 'understanding'")
    after = act.effect(before)
    with conn.cursor() as cur:
        # **COMPARE-AND-SWAP on `understanding`** — the lesson `commit_action`
        # and `enter_understanding` each earned from a door: on an
        # autocommit connection a SELECT-then-UPDATE lets a concurrent
        # writer slip between the read and the write. If the card is not
        # in `understanding`, something else moved it and 1b must not
        # write over whatever that was.
        cur.execute(
            "UPDATE spine.cards SET base = %s, resolve = %s, protect = %s "
            "WHERE tenant_id = %s AND card_id = %s AND base = 'understanding'",
            (after.base.value, after.resolve.value, after.protect.value,
             tenant_id, card_id))
        if cur.rowcount != 1:
            cur.execute("SELECT base FROM spine.cards WHERE tenant_id = %s "
                        "AND card_id = %s", (tenant_id, card_id))
            row = cur.fetchone()
            found = row[0] if row else None
            raise ValueError(
                f"pipeline_complete expected the card in 'understanding' and "
                f"found {found!r}: something else moved it, and 1b must not "
                "write over whatever that was")
