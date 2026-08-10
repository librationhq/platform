"""harm_correction PIECE C1a — THE CONFESSION'S AUDIENCE, sealed against the
exact guidance that harmed.

When our guidance harmed people, `correction.py` (piece B) records the
`correction.issued` event that NAMES them (`harmed_recipients`). This piece
turns that naming into a sealed audience the re-notify can fly: it mints an
`impact_snapshot` of the harmed people — the last and ONLY irreversible step
(`spine.impact_snapshots` is INSERT-only under an ENABLE ALWAYS trigger, so a
wrong Audience sealed here is PERMANENT).

**THE AUDIENCE IS NAMED, NOT COMPUTED, AND THAT IS THE AUTHORITY.** A normal
audience is the criteria engine's answer to *"who is affected?"* — a graph
walk (§5.5 steps 1-6). A confession's audience is a HUMAN's answer to *"who
did we harm?"*, stated in the correction. So this does NOT re-run the graph
walk; it builds the Recipients directly from the harmed members' REAL
membership rows and lets `seal_assessment` derive the digest and traces from
that real evidence. Hand-faking the digest or the traces would seal a lie.

**THE CONFESSION IS SEALED AGAINST THE GUIDANCE THAT HARMED — THE COVENANT
POINT.** It borrows the corrected notice's OWN approved snapshot: its graph
release, its ontology release, its criteria version, and its full
Registry-threshold context. The confession is therefore assessed under the
identical world the harmful guidance was signed under, not a fresh one that
might have drifted. A correction pointed at guidance no human ever signed
(no approved snapshot) is REFUSED — you cannot confess against a release
that was never chosen.

**A HARMED MEMBER WITH NO RESOLVABLE MEMBERSHIP FAILS LOUD.** Not a silent
drop, and never a fabricated `reason_ref`: a Recipient with no real
membership row is a person the seal cannot honestly say why it reached. That
person is C2/D-034's reach-ref territory (the ruled-but-unbuilt retention),
and until it exists the honest act is to refuse the whole confession rather
than seal a guess into a row that cannot be corrected.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from packages.spine.criteria.people import (
    Audience, Recipient, dedupe, seal_assessment)
from packages.spine.notify.compose import compose_notice, record_approval
from packages.spine.tenancy import assert_session_tenant

#: The keys a sealed `threshold_versions` carries that THIS audience supplies
#: back to `seal_assessment` — the two a criteria step wrote into
#: `Audience.thresholds` (`_AUDIENCE_THRESHOLD_KEYS`) and the three the seal
#: writes from typed Audience fields (`_SEAL_TYPED_KEYS`). Everything ELSE in
#: the borrowed set is registry-side and is handed back as
#: `registry_thresholds`. Splitting the borrowed set exactly this way
#: reproduces it byte-for-byte through the seal — so the confession's sealed
#: threshold context IS the harm's, and a witness can assert their equality.
_AUDIENCE_THRESHOLD_KEYS = ("depth_bound", "doubt_expansion")
_SEAL_TYPED_KEYS = ("freshness_threshold_seconds", "ontology_release",
                    "rules_applied")


def mint_correction_audience(conn, *, tenant_id: str, card_id: str,
                             corrected_notice_id: str,
                             harmed_recipients) -> str:
    """Seal the NAMED harmed people into an `impact_snapshot`, against the
    corrected notice's own signed release. Returns the snapshot_id.

    `harmed_recipients` are the member refs the human named in the correction
    — the authority for this audience. They are deduped (one person named
    twice is one recipient). Refuses if none are named, if the corrected
    notice has no approved snapshot, or if any named-harmed member has no
    resolvable membership.
    """
    harmed = sorted({h for h in (harmed_recipients or []) if (h or "").strip()})
    if not harmed:
        # The safety floor never fails quiet (the same law `issue_correction`
        # carries): a confession that knows no one it is owed to is not a
        # confession.
        raise ValueError(
            "a confession must know who it is owed to — no harmed member was "
            "named")

    with conn.cursor() as cur:
        # The reads below rely on RLS to scope to this tenant; an unset GUC
        # would return ZERO rows and read as 'the notice was never signed'.
        # Fail loud on the missing context instead (the `resolve_people`
        # idiom), never on a silent zero.
        assert_session_tenant(cur, tenant_id)

        # ① THE CORRECTED NOTICE → ITS APPROVED SNAPSHOT. The join walks
        #    notice → approval → the snapshot the human actually signed
        #    (`send.py`'s own resolution: `a.artifact->>'snapshot_id'`). A
        #    DRAFT notice has a NULL `approval_id` and joins to nothing —
        #    which is the refusal, not an error. `n.card_id = %s` keeps the
        #    confession and the guidance it corrects on ONE card.
        cur.execute(
            "SELECT s.graph_release_ref, s.criteria_version, "
            "       s.threshold_versions "
            "FROM spine.notices n "
            "JOIN spine.approvals a ON a.tenant_id = n.tenant_id "
            "  AND a.approval_id = n.approval_id "
            "JOIN spine.impact_snapshots s "
            "  ON s.tenant_id = n.tenant_id "
            "  AND s.snapshot_id = (a.artifact->>'snapshot_id')::uuid "
            "WHERE n.tenant_id = %s AND n.notice_id = %s AND n.card_id = %s",
            (tenant_id, corrected_notice_id, card_id))
        signed = cur.fetchone()
        if signed is None:
            raise ValueError(
                f"corrected notice {corrected_notice_id!r} has no approved "
                "impact snapshot on this card: a confession is sealed "
                "against the exact graph release whose guidance harmed, and "
                "guidance no named human approved was never signed to "
                "confess against")
        release_id, criteria_version, sealed_thresholds = signed

        # ② EACH NAMED-HARMED MEMBER → THEIR REAL MEMBERSHIP ROW(S). Queried
        #    by member (the human named PEOPLE), not by entity, and limited
        #    to the institution's current belief (`superseded_at IS NULL`).
        #    A member with no row cannot be given an honest Recipient.
        cur.execute(
            "SELECT member_ref, entity_ref, relation, source, as_of, "
            "       membership_id "
            "FROM spine.memberships "
            "WHERE tenant_id = %s AND member_ref = ANY(%s) "
            "  AND superseded_at IS NULL "
            "ORDER BY member_ref, entity_ref, relation, source",
            (tenant_id, harmed))
        rows = cur.fetchall()

    resolved = {r[0] for r in rows}
    unresolvable = [h for h in harmed if h not in resolved]
    if unresolvable:
        # FAIL LOUD — never a fabricated reason_ref, never a silent drop.
        raise ValueError(
            f"harmed members {unresolvable} have no resolvable membership in "
            "this tenant: a confession's Recipients are built from REAL "
            "membership evidence, so a person with none cannot be sealed "
            "honestly. That is C2/D-034's reach-ref territory (the "
            "ruled-but-unbuilt retention) — refusing the whole confession "
            "rather than sealing a guess into an immutable row")

    # ③ THE NAMED AUDIENCE — no graph walk. `entity_path` is empty because
    #    no edge reached these people: they were NAMED, and the sealed
    #    trace's `edge_types` says so honestly ([]). `as_of` rides from the
    #    real row so the digest commits to real evidence; `stale` is the
    #    same honest computation `resolve_people` makes against the borrowed
    #    freshness threshold (declared/high_need/under_doubt stay False — a
    #    named-harm inclusion carries none of those computed reasons).
    freshness = int(sealed_thresholds.get("freshness_threshold_seconds", 0))
    now = datetime.now(timezone.utc)
    recipients = tuple(
        Recipient(
            member_ref=member_ref, entity_ref=entity_ref, entity_path=(),
            relation=relation, source=source, as_of=as_of,
            stale=(now - as_of) > timedelta(seconds=freshness),
            membership_ref=str(membership_id))
        for member_ref, entity_ref, relation, source, as_of, membership_id
        in rows)

    audience = dedupe(Audience(
        recipients=recipients, tenant_id=str(tenant_id), card_id=str(card_id),
        # THE COVENANT: the exact release + ontology + thresholds the harm
        # was signed under, borrowed rather than recomputed.
        release_id=str(release_id),
        ontology_release=str(sealed_thresholds.get("ontology_release", "")),
        freshness_threshold_seconds=freshness,
        rules_applied=tuple(tuple(x)
                            for x in sealed_thresholds.get("rules_applied", ())),
        thresholds={k: sealed_thresholds[k] for k in _AUDIENCE_THRESHOLD_KEYS
                    if k in sealed_thresholds}))

    # ④ THE REGISTRY-SIDE THRESHOLDS are everything the borrowed set holds
    #    that the Audience did not just supply — handed straight back so the
    #    seal reproduces the harm's threshold context exactly (no collision:
    #    these keys are disjoint from the ones the Audience supplies).
    registry_thresholds = {
        k: v for k, v in sealed_thresholds.items()
        if k not in _AUDIENCE_THRESHOLD_KEYS and k not in _SEAL_TYPED_KEYS}

    return seal_assessment(conn, audience=audience,
                           criteria_version=criteria_version,
                           registry_thresholds=registry_thresholds)


def compose_and_approve_confession(conn, *, tenant_id: str, card_id: str,
                                   confession_snapshot_id: str,
                                   approver_ref: str, reason: str) -> str:
    """PIECE C1b — bind the confession's re-notify to EXACTLY its own sealed
    audience. Composes the notice on a FRESH slot and lets the correction's
    human approve it; returns the confession notice_id.

    **THE APPROVER IS THE CORRECTION'S HUMAN — NOT A SECOND CEREMONY.** A
    confession's authority is the person who NAMED the harm in
    `correction.issued`. C1's wiring passes that actor here as `approver_ref`,
    and it is also the notice's `owner_ref` — the accountable name §5.6's
    triad hangs the re-notify on. No fresh sign-off is invented.

    **THE URGENCY CLASS IS `urgent` — THE SAFETY FLOOR, STATED.** Canon
    (ARCHITECTURE.md:638; 0075): a harm_correction *"is urgency-classed at
    issuance with a safety floor"*. U4's ratified enum is
    (routine, elevated, urgent, critical) and canon's safety class is
    `urgent`, so the floor is `urgent`: `None` would record "unclassified"
    for a class we KNOW, `critical` overclaims ABOVE the floor, `elevated`
    sits below it. The never-held/parallel DELIVERY is carried separately by
    `safety_adjacent=True` through piece A's `plan_channels`; the class is
    the notice's RECORDED fact, and it independently overrides the window.

    **THE LOAD-BEARING GUARD — THE REASON THIS FUNCTION EXISTS AT ALL.**
    `record_approval` DERIVES the card's newest `impact_snapshot` (it deleted
    its `snapshot_id=` param because a parameter that can only be used to
    show an approver one card's evidence and bind another's audience is not a
    parameter). A CONFESSION is the first thing to seal a SECOND snapshot on
    a card, so `record_approval`'s "newest" is now a live coupling: if
    anything newer than the confession sealed on the card between C1a and
    this approval, the approval would bind THAT, and the approver would
    confess to the wrong people. So after approving we ASSERT the approval
    bound exactly `confession_snapshot_id`; if not, we REFUSE and the whole
    act rolls back — compose + approve are ONE transaction. A confession that
    bound the wrong audience is a FALSE confession, worse than none.
    """
    with conn.transaction():
        with conn.cursor() as cur:
            # An unset tenant GUC would hide every existing audience under
            # RLS and read as 'slot 0 is free' — fail loud on the missing
            # context instead (mint_correction_audience's own reasoning),
            # never seat a colliding slot on a silent zero.
            assert_session_tenant(cur, tenant_id)
            # A FRESH slot, never the harming notice's (slot 0). The
            # `impact_snapshots` audience is CARD-scoped, so the slot does
            # not change what `record_approval` binds — but a confession on
            # the harming notice's own audience would read as a second notice
            # on that same audience, which it is not. Next idx above every
            # audience this card already carries.
            cur.execute(
                "SELECT COALESCE(MAX(audience_idx), -1) + 1 "
                "FROM spine.audiences WHERE tenant_id = %s AND card_id = %s",
                (tenant_id, card_id))
            audience_idx = cur.fetchone()[0]
            # `notices.audience_idx` is an FK into `spine.audiences`; seat the
            # slot before composing, the same seat `assess_and_draft` makes
            # for slot 0. MAX+1 is fresh by construction, so a plain INSERT.
            # ponytail: no ON CONFLICT — a concurrent second confession
            # racing the same idx hits the PK and aborts THIS transaction,
            # which is a loud refusal, not a silently reused slot.
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, "
                "audience_idx) VALUES (%s, %s, %s)",
                (tenant_id, card_id, audience_idx))

        notice_id = compose_notice(
            conn, tenant_id=tenant_id, card_id=card_id,
            audience_idx=audience_idx, owner_ref=approver_ref,
            urgency="urgent", safety_adjacent=True)

        # The correction's human signs — `record_approval` derives + binds
        # the card's newest snapshot and seals THIS person in notice.approved.
        record_approval(conn, tenant_id=tenant_id, notice_id=notice_id,
                        approver_ref=approver_ref, reason=reason)

        # THE GUARD: walk notice → its approval → the snapshot that approval
        # ACTUALLY bound, and demand it is the confession's. The same join
        # send.py uses to resolve a notice's signed snapshot.
        with conn.cursor() as cur:
            cur.execute(
                "SELECT a.artifact->>'snapshot_id' "
                "FROM spine.notices n "
                "JOIN spine.approvals a ON a.tenant_id = n.tenant_id "
                "  AND a.approval_id = n.approval_id "
                "WHERE n.tenant_id = %s AND n.notice_id = %s",
                (tenant_id, notice_id))
            bound = cur.fetchone()[0]
        if bound != str(confession_snapshot_id):
            raise ValueError(
                f"the confession's approval bound snapshot {bound!r}, not the "
                f"confession's own {str(confession_snapshot_id)!r}: a newer "
                "snapshot sealed on this card between the confession's seal "
                "(C1a) and this approval, and `record_approval` binds the "
                "NEWEST — so this approval would confess to the wrong "
                "audience. Refusing and rolling the whole re-notify back: a "
                "confession that bound the wrong audience is a FALSE "
                "confession, worse than none")
        return notice_id
