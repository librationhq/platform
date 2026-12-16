"""The walk orchestrators — the seams that carry a real card across the
layer boundaries §5 draws. Seam 1b (here) is the FRONT: understand →
route. Seam 1a (`notify/draft.py::assess_and_draft`) is the back; 1c will
join them into one end-to-end walk.

**1b lives ABOVE the layers, never inside one.** `run_pipeline`
(understand) and `route_card` (route) do not know about each other; an
orchestrator that depends on both — and that neither depends on — is
where the wire belongs, so the layers stay independently true.
"""
from __future__ import annotations

import uuid
from collections.abc import Collection

from packages.spine.reasons import require_canonical_uuid
from packages.spine.route.apply import route_card
from packages.spine.statespec.model import Base, CardState, actions
from packages.spine.tenancy import assert_session_tenant
from packages.spine.understand.pipeline import (
    _READ_THE_GRAPH_RELEASE, _intake_distress_engaged, run_pipeline)


def _canonical_uuid(value: object, *, field: str) -> str:
    """Validate an exact ``uuid.UUID`` or PostgreSQL-accepted ``str`` UUID and
    return a fresh canonical lowercase RFC-4122 ``str`` without reflecting raw
    untrusted input."""
    if type(value) is uuid.UUID:
        try:
            raw_int = object.__getattribute__(value, "int")
        except AttributeError:
            raise ValueError(
                f"{field} must be a valid UUID (hyphenated, 32-hex, or braced)"
            ) from None
        if type(raw_int) is not int or not (0 <= raw_int < (1 << 128)):
            raise ValueError(
                f"{field} must be a valid UUID (hyphenated, 32-hex, or braced)"
            )
        return str(uuid.UUID(int=raw_int))
    try:
        return require_canonical_uuid(value, field=field)
    except (ValueError, TypeError, OverflowError, AttributeError):
        raise ValueError(
            f"{field} must be a valid UUID (hyphenated, 32-hex, or braced)"
        ) from None


def understand_and_route(conn, *, tenant_id: str, card_id: str, call,
                         prompts: dict, input_refs: list, model_for,
                         taxonomy_release: str, calendar_window: str, now,
                         health, provider: str | None = None,
                         graph_release=_READ_THE_GRAPH_RELEASE,
                         claim_steps_for_grading: Collection[str] = ()) -> dict:
    """Understand a `received` card, then route it IF the machine is
    confident. Returns `{route, ...}`.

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
    and hands `route_card` the three routing inputs the claims carry
    — plus, since F-010 (A), the `ai_runs` id of the U2 run those inputs
    came from, which `run_pipeline` now returns as `runs` —;
    the result adds `issue_class`, `entities`, `urgency`, and `outcome`
    (`Assignment | RoutingException`). For `triage_review` the pipeline
    has ALREADY parked the card for a named human — the machine stops,
    and nothing is routed.

    On a confident return before landing, `claim_steps_for_grading` selects
    which sealed claim objects to include for in-process grading.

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
        graph_release=graph_release)
    claims, route = result["claims"], result["route"]
    landed = bool(result.get("landed"))
    intake_distress = result.get("intake_distress") is True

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
        walked = {"route": "continue", "landed": True,
                  "outcome": None, "claims": claims}
        if intake_distress:
            walked["intake_distress"] = True
        return walked

    if route != "continue":
        # **THE MACHINE STOPS.** The pipeline moved the card to
        # `triage_review` (§5.9 `pipeline_abstain`) because a step
        # abstained, U1 gated it, U2 could not route it, or U3 was
        # ambiguous — and a NAMED HUMAN ratifies it (`operator_ratify`)
        # on a triage surface that does not exist yet. Auto-routing a
        # card the model was not confident about would be the
        # "guessed entity" §5.1 forbids, one layer up. Nothing is routed.
        walked = {"route": route, "landed": landed,
                  "outcome": None, "claims": claims}
        if intake_distress:
            walked["intake_distress"] = True
        return walked

    if _advance_to_triaged(conn, tenant_id=tenant_id, card_id=card_id) is True:
        intake_distress = True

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
    # **THE RUN THAT CHOSE THE LEAF RIDES WITH THE LEAF (F-010 (A), the
    # founder's ruling of 2026-09-02: the routing seal carries the run's
    # reference so a backfill is provable).** THIS IS THE SEAM THAT MAKES
    # IT POSSIBLE, and it is the only one: `route_card` has no run to
    # name, `run_pipeline` had one per step and threw all eight away
    # (`_seal`'s `_run_id`), and 1b is the orchestrator that holds both
    # halves — exactly the division this module's own header draws
    # ("`run_pipeline` and `route_card` do not know about each other").
    #
    # `runs["u2"]` IS SUBSCRIPTED, NOT `.get`, and the invariant is the
    # one `claims["u2"]` above already relies on: `route == "continue"`
    # means no step abstained but a structural skip, and `u5` is the only
    # structural skip there is (`STEPS_WITHOUT_AN_INPUT`); a U1 gate
    # breaks the round loop before u2 but routes `triage_review`, which
    # returns above. So a missing key here is a broken invariant and must
    # RAISE — sealing `None` would put "no run chose this leaf" into a
    # table that forbids repair, which is a lie about provenance rather
    # than the absence of one.
    # §5.1a deterministic intake distress floor (#2471): when a live emergency
    # overlay (`engaged` / `contact_attempted`) or `tripwire_lexicon` report
    # is present, model claims can never downgrade urgency below `critical` or
    # clear `safety_adjacent` (so routing receives tightest SLA/ack clocks and
    # downstream notice drafting keeps quiet-hours exemption + Q-38 opt-out
    # carve-out).
    effective_urgency = "critical" if intake_distress else u4.urgency
    effective_safety_adjacent = True if intake_distress else u4.safety_adjacent

    def _mark_distress() -> None:
        nonlocal intake_distress
        intake_distress = True

    outcome = route_card(
        conn, tenant_id=tenant_id, card_id=card_id, issue_class=u2.leaf,
        entities=entities, urgency=effective_urgency,
        calendar_window=calendar_window, now=now,
        issue_class_run=result["runs"]["u2"],
        on_distress=_mark_distress)
    if intake_distress:
        effective_urgency = "critical"
        effective_safety_adjacent = True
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
    walked = {"route": "continue", "landed": False,
              "issue_class": u2.leaf, "entities": entities,
              "urgency": effective_urgency,
              "safety_adjacent": effective_safety_adjacent,
              "outcome": outcome}
    if intake_distress:
        walked["intake_distress"] = True
    if claim_steps_for_grading:
        walked["claims"] = {step: claim for step, claim in claims.items()
                            if step in claim_steps_for_grading}
    return walked


def _advance_to_triaged(conn, *, tenant_id: str, card_id: str) -> bool:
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
    with conn.transaction():
        with conn.cursor() as cur:
            # Tenancy-first & canonical exact-str materialization (#3447):
            # prevents `CrossTenantStr`/`EvilUUID` UPDATE-vs-distress tenant
            # split-brain and avoids raw PostgreSQL 22P02 on non-canonical or
            # malformed identifiers.
            assert_session_tenant(cur, tenant_id)
            canonical_tenant_id = _canonical_uuid(tenant_id, field="tenant_id")
            canonical_card_id = _canonical_uuid(card_id, field="card_id")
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
                 canonical_tenant_id, canonical_card_id))
            if cur.rowcount != 1:
                cur.execute("SELECT base FROM spine.cards WHERE tenant_id = %s "
                            "AND card_id = %s",
                            (canonical_tenant_id, canonical_card_id))
                row = cur.fetchone()
                found = row[0] if row else None
                raise ValueError(
                    f"pipeline_complete expected the card in 'understanding' and "
                    f"found {found!r}: something else moved it, and 1b must not "
                    "write over whatever that was")
            return _intake_distress_engaged(
                cur, canonical_tenant_id, canonical_card_id)
