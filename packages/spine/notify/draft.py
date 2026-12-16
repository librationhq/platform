"""The machine's half of the three-lock invariant: assess, then DRAFT.

This is the first orchestrator in the repo that walks a real card
through §5.5's criteria steps and hands the result to §5.6's
composition — discharging the "nothing calls §5.5's six steps" wound
that every vertical slice named. **It runs FIVE of the six: step 2
(doubt-margin expansion) is not invoked — its decision machinery is
unbuilt — so the audience is certain-edge-only and the draft says so
(`margin_expanded=False`), a disclosed narrowing rather than the silent
floor a door refused.** It is the BACK SEAM of the walking skeleton
(G-22 seam 1a): a routed card in → a sealed `impact_snapshot` audience →
a `draft` notice out (domain state; nothing is folded into the proof
chain here — arc steps 2-5).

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
from types import MappingProxyType

from packages.spine.criteria.expand import expand
from packages.spine.criteria.people import (
    NO_DOUBT_EXPANSION_CEILING, NO_MAGNITUDE_SEEDS, dedupe, resolve_people,
    seal_assessment, union_declared_dependencies)
from packages.spine.notify.compose import (
    OFF_SPAN, URGENCY_CLASSES, _is_non_autocommit_idle,
    _require_idle_for_compose, compose_notice)
# **THE SINGLE LAWFUL DEFINITION OF "THE RELEASE IN FORCE"**, reused
# rather than re-implemented: a door already fixed a string-sort bug in
# it (`…/v10` losing to `…/v9`), and re-deriving the query here would
# re-create exactly that. Extract, don't reconstruct.
from packages.spine.reasons import (
    require_canonical_uuid, require_visible_single_line)
from packages.spine.route.apply import _intake_distress_engaged
from packages.spine.route.resolve import _release_in_force
from packages.spine.statespec.model import Base, CardState, Protect, actions
from packages.spine.tenancy import assert_session_tenant

_URGENCY_CANONICAL: MappingProxyType[str, str] = MappingProxyType(
    {u: u for u in URGENCY_CLASSES}
)


def _require_read_committed(cur) -> None:
    """Require PostgreSQL READ COMMITTED isolation before assessment, distress
    checks, or composition so REPEATABLE READ / SERIALIZABLE cannot commit
    partial Tx 1 / Tx 2 state before `compose_notice` aborts Tx 3 (#3400)."""
    cur.execute("SHOW transaction_isolation")
    iso_row = cur.fetchone()
    got = iso_row[0] if iso_row else None
    if type(got) is not str or got != "read committed":
        raise ValueError(
            "assess_and_draft requires READ COMMITTED isolation "
            f"(got {got!r}) so assessment, distress checks, and "
            "compose_notice never commit partial state under a stale snapshot"
        )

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

#: The impact window around `now` — (before, after) — that step 3 reads
#: memberships in: ONE reading, used by the first look (`_assess`) and by the
#: living-audience comparison (`living_audience.py`, RA-1), never a copy.
#: Its magnitude is the T0 default step 3's comment names.
IMPACT_WINDOW = (timedelta(days=1), timedelta(days=7))


def assess_and_draft(conn, *, tenant_id: str, card_id: str,
                     entities: list[str], owner_ref: str,
                     now: datetime, urgency: str | None = None,
                     safety_adjacent: bool = False) -> dict:
    """Walk five of §5.5's six criteria steps for a routed card, then
    draft the notice. **Step 2 (the doubt-margin) is not run** — see the
    step-2 note below; the audience is certain-edge-only, and the draft
    says so.

    `entities` are the card's affected seeds — the SAME list routing
    resolved against, so the audience is computed over exactly what the
    card is about. Returns `{snapshot_id, notice_id, recipient_count,
    margin_expanded}`; `notice_id` is `None` when nobody is affected (a
    §5.5 no-impact determination is sealed, but no notice is drafted to
    nobody). The notice is a `draft`: it cannot fly until a named human
    approves.
    """
    # **PREFLIGHT BEFORE ANY WORK (#3400):** enforce an IDLE connection, then
    # inside a preflight transaction enforce tenancy FIRST
    # (`assert_session_tenant` + canonical `tenant_id`), READ COMMITTED
    # isolation (matching `compose_notice` so REPEATABLE READ / SERIALIZABLE
    # never commits Tx 1 / Tx 2 before Tx 3 aborts), and exact-type argument
    # validation (`card_id`, `owner_ref`, `safety_adjacent`, `urgency`) so
    # hostile subclasses (e.g. `str` subclasses spoofing `"routine"` or
    # `owner_ref`) and bad callers are refused before `_assess()` for both
    # empty and non-empty audiences.
    _require_idle_for_compose(conn)
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
        _require_read_committed(cur)
        card_id = require_canonical_uuid(card_id, field="card_id")
        owner_ref = require_visible_single_line(
            owner_ref,
            empty_message=(
                "§5.6's notice carries an accountable OWNER: a draft owned by "
                "nobody is a notice with no one answerable for the reach"
            ),
            field="owner_ref",
        )
        if type(safety_adjacent) is not bool:
            raise ValueError(
                f"safety_adjacent must be a strict bool, got "
                f"{type(safety_adjacent).__name__}"
            )
        if urgency is not None:
            if type(urgency) is not str:
                raise ValueError(
                    f"urgency must be an exact str in canon U4's classes "
                    f"{URGENCY_CLASSES}, got {type(urgency).__name__}"
                )
            canonical_urgency = _URGENCY_CANONICAL.get(urgency)
            if canonical_urgency is None:
                raise ValueError(
                    f"urgency {urgency!r} is not one of canon U4's classes "
                    f"{URGENCY_CLASSES} — a notice's class is a ratified "
                    "vocabulary, not free text"
                )
            urgency = canonical_urgency
    assessed = _assess(conn, tenant_id=tenant_id, card_id=card_id,
                       entities=entities, now=now)
    snapshot_id = assessed["snapshot_id"]
    margin_expanded = assessed["margin_expanded"]
    recipient_count = assessed["recipient_count"]

    # **§5.5 FORBIDS A SILENT ZERO: an empty result is a RECORDED
    # determination, never a default.** The seal above records it —
    # recipient_count 0, with the audience's `entities_without_people` /
    # `..._all_excluded` saying WHY — so "nobody" is an auditable fact.
    # (§5.5's stronger disposition `no_impact_beyond_repair` is an
    # operator judgement this orchestrator does not make; it seals the
    # count-0 assessment and drafts NO notice to nobody.) A door found the
    # first version drafting to an empty audience anyway.
    if recipient_count == 0:
        with conn.transaction():
            _estimate_and_guide(conn, tenant_id=tenant_id, card_id=card_id,
                                audiences=0)
        return {"snapshot_id": snapshot_id, "notice_id": None,
                "recipient_count": 0, "margin_expanded": margin_expanded}

    # ── §5.6 composition: a DRAFT, awaiting a named human ──
    # **RE-RUNNING IS NOT IDEMPOTENT (named residual, F4):** a second
    # call seals a second snapshot and drafts a second notice on slot 0.
    # The lawful second-assessment path is `reassess.py` (Q-19, RULED,
    # BUILT): a second look at an APPROVED notice goes there — this
    # orchestrator stays single-assessment. Stacked drafts remain a
    # residual, not an UNAUTHORIZED-reach hazard: a STALE draft (bound to
    # an older snapshot) fails closed at the dispatch fence's
    # signed-snapshot leg. It is also not atomic across
    # producers (F6): `seal_assessment` and `compose_notice` each commit
    # their own transaction, so a crash between leaves a harmless orphan
    # snapshot with no notice — nothing a re-run cannot supersede.
    # PR-38: the earlier assessment and later composition remain separate
    # acts. Seat and applicable protect movement now commit together while
    # holding the real parent, so a completed/terminal winner owes no new slot.
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        _require_read_committed(cur)
        cur.execute("SELECT base, protect FROM spine.cards WHERE tenant_id = %s "
                    "AND card_id = %s FOR NO KEY UPDATE", (tenant_id, card_id))
        parent = cur.fetchone()
        if parent is None:
            raise ValueError(f"no card {card_id!r} in this tenant")
        cur.execute("SELECT status FROM spine.audiences WHERE tenant_id = %s "
                    "AND card_id = %s AND audience_idx = 0", (tenant_id, card_id))
        slot = cur.fetchone()
        if slot is None and (parent[0] in OFF_SPAN
                             or parent[1] == Protect.PROTECT_COMPLETE.value):
            raise ValueError(f"card {card_id!r} has ended this audience track; no new duty is seated")
        # Existing served/discharged slots and lawful guiding/triaged reruns
        # retain their status. This does not invent an active-only guard.
        cur.execute(
            "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx) "
            "VALUES (%s,%s,0) ON CONFLICT DO NOTHING", (tenant_id, card_id))
        _estimate_and_guide(conn, tenant_id=tenant_id, card_id=card_id,
                            audiences=1)
        # Non-door check under the already-held `spine.cards FOR NO KEY UPDATE`
        # lock: `compose_notice()` performs the authoritative pre-insert
        # `member_web` door probe so `assess_and_draft()` never holds
        # `member_web` SHARED twice back-to-back across Tx 2 and Tx 3 (#842,
        # #2581).
        if _intake_distress_engaged(
            cur, tenant_id, card_id,
            lock=True, lock_mode="FOR NO KEY UPDATE", check_door=False,
        ):
            urgency = "critical"
            safety_adjacent = True
    # **`entities` NOW RIDES INTO THE COMPOSITION (D-086 piece 1), AND IT
    # IS THE SAME LIST THIS FUNCTION ALREADY ASSESSED AGAINST.** The
    # notice's `{place}` is the label of the card's resolved entity, so
    # the place a member reads and the place the audience was computed
    # over are the same fact by construction rather than by agreement.
    # `compose_notice` raises `NoLawfulTemplate` if no ratified sentence
    # covers this notice's shape — the draft is refused whole rather than
    # sent in words nobody ruled.
    notice_id = compose_notice(
        conn, tenant_id=tenant_id, card_id=card_id, audience_idx=0,
        owner_ref=owner_ref, entities=entities, urgency=urgency,
        safety_adjacent=safety_adjacent)

    return {"snapshot_id": snapshot_id, "notice_id": notice_id,
            "recipient_count": recipient_count,
            "margin_expanded": margin_expanded}


def _estimate_and_guide(conn, *, tenant_id: str, card_id: str,
                        audiences: int) -> None:
    """§5.9's protect track, moved BY THE STATESPEC'S OWN EFFECTS (D-6):
    `impact_estimated_{k}aud` (impact_assessing → impact_estimated), then
    `guide` (→ guiding) when the estimate names an audience. A zero-audience
    estimate RESTS at `impact_estimated`: its ending is
    `no_impact_determination`, the operator's judgement this orchestrator
    does not make (the recipient_count-0 note in `assess_and_draft`).

    **IT RIDES `impact.assessed`, WHICH `seal_assessment` ALREADY STAGED; IT
    DOES NOT RE-SEAL** — `walk.py::_advance_to_triaged`'s precedent:
    `impact_estimated_` refines to exactly that literal and `guide` is
    INTERNAL, so a second seal would be a duplicate in the INSERT-only chain.
    It runs BEFORE the draft because the model's `notice_draft_aud{i}` is
    guarded on a track that has reached `guiding` — seal → guide → draft is
    the statespec's own order — and a draft that then fails
    (`NoLawfulTemplate`) leaves an honest `guiding` card whose owed audience
    the holds read shows and a human can discharge.

    **A COMPARE-AND-SWAP ON (active, impact_assessing); A MISS MOVES
    NOTHING AND RAISES NOTHING.** The snapshot has already committed, and a
    card anywhere else — a re-run on a card already guiding, a triage-stage
    fixture — is not this function's to move.
    """
    # ponytail: ~~the seal and this move are two transactions (walk.py's own
    # residual) — a crash between leaves a sealed card at impact_assessing;
    # move this UPDATE inside `seal_assessment`'s transaction if one is seen.~~
    # FOUR transactions on an autocommit connection (U11f, door 4450 A6):
    # the seal, the slot-0 INSERT, this move, the draft. A crash after the
    # seal leaves a sealed card at impact_assessing — with an owed slot row
    # too if the INSERT landed — and a crash after this move leaves an
    # honest `guiding` card owing a notice nobody drafted. NO automated
    # recovery exists, unlike walk.py's seal/move gap (`worker.py::
    # _recover_sealed_strand`); re-running `assess_and_draft` heals the axis
    # (the slot INSERT is ON CONFLICT DO NOTHING, this CAS still matches) at
    # the cost of F4's second snapshot. One transaction would mean moving
    # the slot and this UPDATE into `seal_assessment`, which the reassessment
    # and the confession mint share — do it (or add a recovery beside that
    # one) if a strand is ever seen.
    # PR-38 narrows the four-transaction history above: nonempty seating
    # and this move are one transaction; assessment and composition remain
    # separate. Zero-audience behavior is unchanged.
    acts = {a.name: a for a in actions(max_audiences=audiences)}
    s = CardState(base=Base.ACTIVE, protect=Protect.IMPACT_ASSESSING)
    for name in (f"impact_estimated_{audiences}aud", "guide"):
        if acts[name].guard(s):
            s = acts[name].effect(s)
    with conn.cursor() as cur:
        cur.execute(
            "UPDATE spine.cards SET protect = %s WHERE tenant_id = %s "
            "AND card_id = %s AND base = %s AND protect = %s",
            (s.protect.value, tenant_id, card_id, Base.ACTIVE.value,
             Protect.IMPACT_ASSESSING.value))


def _assess(conn, *, tenant_id: str, card_id: str, entities: list[str],
            now: datetime, criteria_version: str = CRITERIA_VERSION) -> dict:
    """§5.5 steps 1-6, ONCE, for both orchestrators — `assess_and_draft`
    (the first look) and `reassess.py::reassess_notice` (Q-19's second
    look). Extracted rather than copied: a second copy of this
    orchestration is a second thing to keep true, and the one that moves
    real audiences wins when they disagree (`route/apply.py`'s lesson).
    Returns `{snapshot_id, audience, margin_expanded, recipient_count}`.
    """
    def _read_and_expand():
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            canonical_tid = require_canonical_uuid(tenant_id, field="tenant_id")
            # The release in force is the criteria engine's context too —
            # the same graph the routing walked, so the audience and the
            # owner are assessed against one world.
            release_id, ontology_release = _release_in_force(cur, canonical_tid)

            # ── §5.5 step 1: expand across the ratified typed edges ──
            expansion = expand(cur, tenant_id=canonical_tid, release_id=release_id,
                                ontology_release=ontology_release,
                                seeds=entities, max_depth=DEPTH_BOUND)

            # ── §5.5 step 2 (doubt-margin expansion): NOT RUN — a DISCLOSED
            #    narrowing, not a silent floor. `expand` was called
            #    `doubt=False`, computing the CERTAIN-EDGE closure only.
            #    Running the margin needs step 2's decision machinery — which
            #    doubt-relations a given issue class opens (§5.5's "water
            #    intrusion: include floor below"), bounded by §7d row 9's
            #    population ceiling — and that machinery is unbuilt
            #    (`NO_DOUBT_EXPANSION_CEILING`, `expand.py`). So this
            #    orchestrator neither expands nor pretends it did: the
            #    certain-edge scope rides out on the result as
            #    `margin_expanded`, and the seal records
            #    `doubt_expansion:{doubt:false}` (bound by `snapshot_commitment`,
            #    so the approver's signature covers it). A door refused the
            #    first commit here for calling this "the six §5.5 steps". ──

            # ── step 3: entities → people, valid in the impact window ──
            # The window brackets NOW: an access outage affects who is in the
            # place around now. **The ±1d/+7d magnitude is a T0 default that
            # assumes a generic campus** — §5.5 makes the window an INPUT, and
            # a multi-week closure under-includes members whose validity
            # begins past +7d. The operator-supplied window is front-seam /
            # console work (1b). It also reaches no seal (§5.6 makes
            # digest-verification the durable property, not window replay), so
            # it is stated here rather than pretended sealed.
            window_start = now - IMPACT_WINDOW[0]
            window_end = now + IMPACT_WINDOW[1]
            audience = resolve_people(
                cur, tenant_id=canonical_tid, card_id=card_id, expansion=expansion,
                window_start=window_start, window_end=window_end, now=now,
                freshness_threshold=FRESHNESS_THRESHOLD)

            # ── step 4: union declared dependencies (their holders are
            #    flagged high_need) ──
            audience = union_declared_dependencies(
                cur, tenant_id=canonical_tid, card_id=card_id, expansion=expansion,
                audience=audience, ontology_release=ontology_release)
            return expansion, audience

    if _is_non_autocommit_idle(conn):
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute("SET TRANSACTION READ ONLY")
            expansion, audience = _read_and_expand()
    else:
        expansion, audience = _read_and_expand()

    # ── step 5: dedupe to a person set with inclusion-reason traces ──
    audience = dedupe(audience)

    # ── step 6: seal into impact.assessed (the only irreversible act) ──
    # The seeds ride into the row (0129) so a later look at a standing
    # notice expands from exactly these, never from a guess (RA-1).
    # 2026-10-29, a dated line: not 0129; on `main` that migration is 0139.
    snapshot_id = seal_assessment(
        conn, audience=audience, criteria_version=criteria_version,
        registry_thresholds={
            # This computation consumes neither, and says so rather than
            # inventing a value — the `not_consumed()` discipline.
            "magnitude_seeds": NO_MAGNITUDE_SEEDS,
            "doubt_expansion_ceiling": NO_DOUBT_EXPANSION_CEILING},
        seeds=list(entities))

    # **THE DISCLOSED SCOPE (F1): certain-edge-only.** This return and
    # the seal derive from ONE source — `expansion.thresholds`, which
    # `resolve_people` copies into `audience.thresholds` and
    # `seal_assessment` seals — so they are consistent by construction.
    # The covenant rests on the narrower, stronger fact: the value the
    # APPROVER signs is the SEALED one (`snapshot_commitment` over
    # `threshold_versions`), which does not read this return at all, so
    # even a wrong `margin_expanded` here cannot corrupt the signature.
    # A verification door noted the witness only checks this at
    # `doubt=False` — a consistency check, not a divergence proof, since
    # the orchestrator produces no other value until step 2's machinery
    # exists — so it is named as that, not overclaimed.
    margin_expanded = bool(
        expansion.thresholds.get("doubt_expansion", {}).get("doubt", False))

    people = audience.people or ()
    return {"snapshot_id": snapshot_id, "audience": audience,
            "margin_expanded": margin_expanded,
            "recipient_count": len(people)}
