"""The machine's half of the three-lock invariant: assess, then DRAFT.

This is the first orchestrator in the repo that walks a real card
through §5.5's six steps and hands the result to §5.6's composition —
discharging the "nothing calls §5.5's six steps" wound that every
vertical slice named. It is the BACK of the walking skeleton (G-22 seam
1a): a routed card in → a sealed `impact_snapshot` audience → a `draft`
notice out.

**IT STOPS AT THE DRAFT, AND THAT IS THE COVENANT, NOT A LIMITATION.**
§5.6's whole invariant is that a *named human* decides who a machine
may reach. So this function does everything the machine may do on its
own — compute who is affected, provably, and draft the notice — and
then STOPS. `record_approval` (a named human + a recorded reason) is a
different act, on a different surface (the operator console), and the
machine never performs it. A skeleton test drives the human half with a
fixture human; the code keeps the gate real.
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta

from packages.spine.criteria.expand import expand
from packages.spine.criteria.people import (
    NO_DOUBT_EXPANSION_CEILING, NO_MAGNITUDE_SEEDS, dedupe, resolve_people,
    seal_assessment, union_declared_dependencies)
from packages.spine.notify.compose import compose_notice
# **THE SINGLE LAWFUL DEFINITION OF "THE RELEASE IN FORCE"**, reused
# rather than re-implemented: a door already fixed a string-sort bug in
# it (`…/v10` losing to `…/v9`), and re-deriving the query here would
# re-create exactly that. Extract, don't reconstruct.
from packages.spine.route.resolve import _release_in_force
from packages.spine.tenancy import assert_session_tenant

#: §7d row 10 (D-048), RATIFIED: *"Dependency-edge depth bound | 4 hops
#: (truncation sealed + clocked)"*. Not invented — quoted.
DEPTH_BOUND = 4

#: The criteria engine version this orchestrator seals under.
CRITERIA_VERSION = "criteria/v1"

#: **NO RATIFIED VALUE (`people.py`: "there is no freshness-threshold
#: registry"), SUPPLIED VISIBLY — see Q-23.** It only stamps an
#: audience-quality flag ("this source's belief is stale"), never who is
#: included, so a supplied default is safe until the founder ratifies
#: one; naming it here beats fabricating a floor in silence.
FRESHNESS_THRESHOLD = timedelta(days=2)


def assess_and_draft(conn, *, tenant_id: str, card_id: str,
                     entities: list[str], owner_ref: str,
                     now: datetime) -> dict:
    """Walk §5.5's six steps for a routed card, then draft the notice.

    `entities` are the card's affected seeds — the SAME list routing
    resolved against, so the audience is computed over exactly what the
    card is about. Returns `{snapshot_id, notice_id, recipient_count}`.
    The notice is a `draft`: it cannot fly until a named human approves.
    """
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        # The release in force is the criteria engine's context too —
        # the same graph the routing walked, so the audience and the
        # owner are assessed against one world.
        release_id, ontology_release = _release_in_force(cur, tenant_id)

        # ── §5.5 step 1: expand across the ratified typed edges ──
        expansion = expand(cur, tenant_id=tenant_id, release_id=release_id,
                            ontology_release=ontology_release,
                            seeds=entities, max_depth=DEPTH_BOUND)

        # ── step 3: entities → people, valid in the impact window ──
        # The window brackets NOW: an access outage affects who is in
        # the place around now. It is the door-docketed residual (it
        # reaches no seal; §5.6 makes digest-verification the durable
        # property), so it is stated here rather than pretended sealed.
        window_start = now - timedelta(days=1)
        window_end = now + timedelta(days=7)
        audience = resolve_people(
            cur, tenant_id=tenant_id, card_id=card_id, expansion=expansion,
            window_start=window_start, window_end=window_end, now=now,
            freshness_threshold=FRESHNESS_THRESHOLD)

        # ── step 4: union declared dependencies (their holders are
        #    flagged high_need) ──
        audience = union_declared_dependencies(
            cur, tenant_id=tenant_id, card_id=card_id, expansion=expansion,
            audience=audience, ontology_release=ontology_release)

    # ── step 5: dedupe to a person set with inclusion-reason traces ──
    audience = dedupe(audience)

    # ── step 6: seal into impact.assessed (the only irreversible act) ──
    snapshot_id = seal_assessment(
        conn, audience=audience, criteria_version=CRITERIA_VERSION,
        registry_thresholds={
            # This computation consumes neither, and says so rather than
            # inventing a value — the `not_consumed()` discipline.
            "magnitude_seeds": NO_MAGNITUDE_SEEDS,
            "doubt_expansion_ceiling": NO_DOUBT_EXPANSION_CEILING})

    # ── §5.6 composition: a DRAFT, awaiting a named human ──
    with conn.cursor() as cur:
        # The notice hangs off an audience slot; the assessment IS what
        # defines slot 0 for this card, so ensure it exists. INSERT-only
        # elsewhere in the schema, but idempotent here for re-drafts.
        cur.execute(
            "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx) "
            "VALUES (%s,%s,0) ON CONFLICT DO NOTHING", (tenant_id, card_id))
    notice_id = compose_notice(
        conn, tenant_id=tenant_id, card_id=card_id, audience_idx=0,
        owner_ref=owner_ref)

    people = audience.people or ()
    return {"snapshot_id": snapshot_id, "notice_id": notice_id,
            "recipient_count": len(people)}
