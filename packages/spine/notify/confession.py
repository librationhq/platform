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

#: The urgency FLOOR a confession may be classed at — **and this is a
#: READING of canon, declared as one, not a law I am claiming.**
#: ARCHITECTURE.md:636-641 says a harm_correction *"is urgency-classed at
#: issuance with a safety floor, overriding the window regardless of the
#: original notice's class"*. It names a FLOOR and never names the class
#: that sits on it. Canon's own pairing three lines up is *"an
#: urgent/safety notice overrides it"*, so `urgent` is read as the safety
#: class and therefore as the floor; `critical` sits strictly above it in
#: U4's ordered enum and passes; `routine` and `elevated` sit below and are
#: refused. If the founder reads the floor elsewhere, this tuple is the one
#: line to change.
#: **A FLOOR IS NOT A CEILING, WHICH IS THE HALF THAT WAS MISSING.** The
#: first version of this piece hard-coded `urgent` and its docstring called
#: it "THE CLASS" — so a confession about something WORSE than urgent could
#: not be recorded as what it was, and canon's word "floor" was quoted in
#: the same paragraph that contradicted it.
URGENCY_FLOOR = ("urgent", "critical")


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

    # ⑤ SEALED INTO THE CONFESSION'S OWN LINEAGE (0086). This is the row
    #    that makes a card carry TWO answers at once — "who is affected?"
    #    and "who did we harm?" — and every "the card's newest snapshot"
    #    read in the repo was written when there was only ever one. The
    #    marker is what lets those reads keep asking for the newest of
    #    THEIR OWN kind; without it this line silently re-aims the next
    #    ordinary approval on this card at the harmed handful.
    return seal_assessment(conn, audience=audience,
                           criteria_version=criteria_version,
                           registry_thresholds=registry_thresholds,
                           harm_correction=True)


def compose_and_approve_confession(conn, *, tenant_id: str, card_id: str,
                                   confession_snapshot_id: str,
                                   approver_ref: str, reason: str,
                                   urgency: str = "urgent") -> str:
    """PIECE C1b — bind the confession's re-notify to EXACTLY its own sealed
    audience. Composes the notice on a FRESH slot and lets the correction's
    human approve it; returns the confession notice_id.

    **THE APPROVER IS THE CORRECTION'S HUMAN — NOT A SECOND CEREMONY.** A
    confession's authority is the person who NAMED the harm in
    `correction.issued`. C1's wiring passes that actor here as `approver_ref`,
    and it is also the notice's `owner_ref` — the accountable name §5.6's
    triad hangs the re-notify on. No fresh sign-off is invented.

    **THE URGENCY CLASS HAS A FLOOR, NOT A FIXED VALUE.** Canon
    (ARCHITECTURE.md:636-641; 0075) says a harm_correction *"is
    urgency-classed at issuance with a safety FLOOR"*. `URGENCY_FLOOR`
    above states the reading — `urgent` is the floor, `critical` passes,
    `routine`/`elevated`/`None` are refused — and states that it IS a
    reading, because canon names a floor and never names the class. The
    default stays `urgent`, which is the floor and the overwhelmingly
    common case; a confession about something worse can now say so.
    The never-held/parallel DELIVERY rides separately on the notice's own
    `safety_adjacent` AND `harm_correction` columns through piece A's
    `plan_channels`; the class is the notice's RECORDED fact, and it
    independently overrides the window.

    **UNDER AN ACTIVE SEND-FREEZE THIS REFUSES (ARCHITECTURE.md:695-698).**
    Canon: the kill switch blocks new campaigns and *"a correction of an
    active notice's content stays available (floor 1) — BUT under an active
    send-freeze a correction requires two-person approval (E9.3-class),
    because the freeze exists precisely for the compromised-approver /
    channel-hijack case the single-approver carve-out would otherwise
    re-open."* This function approves on ONE human's authority. The
    two-person ceremony is UNBUILT, so under a live freeze the honest act is
    to refuse and NAME the missing ceremony — pilot posture: refuse now,
    build after. Composing anyway would be the exact carve-out canon says
    the freeze exists to close. **The switch is read TWICE — on entry and
    again immediately before COMMIT** — because one read at the top is
    check-then-act, and a freeze thrown mid-act would otherwise leave the
    forbidden artifact committed, waiting for the thaw. The pre-commit
    re-check says what that closes and the one window it does not.

    **THE LOAD-BEARING GUARD — THE REASON THIS FUNCTION EXISTS AT ALL.**
    `record_approval` DERIVES the newest `impact_snapshot` OF THIS NOTICE'S
    LINEAGE (it deleted its `snapshot_id=` param because a parameter that
    can only be used to show an approver one card's evidence and bind
    another's audience is not a parameter). Since 0086 an ordinary
    reassessment can no longer displace a confession — that whole class is
    cured in the schema, not here. What is left is real and smaller: a
    SECOND CONFESSION sealing on this card between C1a and this approval is
    still newer IN THIS LINEAGE, and binding it would confess to a different
    set of harmed people. So after approving we ASSERT the approval bound
    exactly `confession_snapshot_id`; if not we REFUSE and the whole act
    rolls back — compose + approve are ONE transaction. A confession that
    bound the wrong audience is a FALSE confession, worse than none.

    **WHAT THIS PIECE DOES NOT DO — THE SEAMS IT CARRIES, NAMED SO THEY
    ARE OWED RATHER THAN FORGOTTEN:**

      * **`expiry` IS NULL HERE, AND THE CLAIM THAT USED TO SIT IN THIS
        BULLET WAS FALSE.** It said `0006`'s `expiry_in_flight` CHECK
        means this notice *"CANNOT reach a live state until something
        sets it — the database enforces the gap"*. It does not: the
        dispatch move in `send.py` writes
        `expiry = COALESCE(expiry, now() + interval '7 days')`, so the
        notice reaches `notice_active` carrying a default NOBODY CHOSE,
        and the CHECK is satisfied by exactly the value the sentence
        promised could not exist. That 7-day seed is already the
        founder's to rule — **fork D6, surfaced and PENDING** — so it is
        cited here rather than changed here, and `send.py` is left alone.
        What is true: owner and approval are seated by this function,
        expiry is not; C1c may set an EXPLICIT expiry before flight, and
        until it does the confession flies on D6's unratified default
        like every other notice.
      * **THE TERMINAL-REFUSAL RETRY DOOR, AND IT IS NOW A REAL DOOR.**
        Every refusal below rolls the WHOLE act back, notice included, so
        there is nothing to retry in place: the path forward is to mint a
        fresh audience through C1a and call this again. **That path used
        to strand whatever it retried past** — a bare C1a mint became the
        newest of the confession lineage and the dispatch fence refused
        the ALREADY-APPROVED confession forever (the C1b re-door's P1).
        The fence now verifies a confession's signed seal by IDENTITY
        rather than recency (`dispatch.py`'s category-error chapter), so
        minting again strands nothing: the prescription in this bullet
        and the machinery under it finally agree. The C1a snapshot left
        behind is an UNAPPROVED assessment in an INSERT-only table — a
        sealed record of a computation that happened, not a false record
        of a confession that did not. Nothing reads an unapproved
        snapshot, and nothing may delete one.
      * **A CONFESSION NOTICE MUST NEVER BE FED TO `reassess.py`.** That
        path re-runs the §5.5 GRAPH WALK and seals an ORDINARY snapshot,
        while a confession's audience is NAMED and never computed — so a
        reassessment would diff a graph answer against a human's naming
        and, on `retouch`, strip the confession's approval. No caller
        does it and no guard stops it; the class-check belongs with C1c's
        lifecycle work, and it is named rather than half-built.
    """
    if urgency not in URGENCY_FLOOR:
        # Refused BEFORE the transaction opens, so a below-floor call
        # persists nothing at all. `None` lands here too: "unclassified"
        # is a claim nobody made about a class we KNOW.
        # **THE REASON USED TO NAME A MECHANIC THAT DOES NOT EXIST.** It
        # said a below-floor confession *"would be a notice the
        # quiet-hours window is allowed to hold"* — false since Q-32 was
        # ruled: `cascade.py` seats `elevated` in `OVERRIDES_QUIET`, and
        # a confession is never held on ANY class anyway (the row's
        # `harm_correction` + `safety_adjacent` carry that into
        # `plan_channels`). The refusal is the SAFETY FLOOR itself — a
        # reading of ARCHITECTURE.md:636-641 about how a confession is
        # CLASSED — not a delivery consequence, and a guard that argues
        # from a mechanic it does not have teaches the next reader a law
        # the code has not got.
        raise ValueError(
            f"urgency {urgency!r} is below the harm_correction safety "
            f"FLOOR {URGENCY_FLOOR}: canon (ARCHITECTURE.md:636-641) has a "
            f"correction of guidance that harmed a person urgency-classed "
            f"at issuance WITH A SAFETY FLOOR, and the class is the "
            f"notice's own permanent record of how grave this was. "
            f"Recording a confession below the safety line would be a "
            f"false record of that judgement — the refusal is the floor, "
            f"not a claim about when the notice would go out (a "
            f"confession is never held, whatever its class)")
    with conn.transaction():
        with conn.cursor() as cur:
            # An unset tenant GUC would hide every existing audience under
            # RLS and read as 'slot 0 is free' — fail loud on the missing
            # context instead (mint_correction_audience's own reasoning),
            # never seat a colliding slot on a silent zero.
            assert_session_tenant(cur, tenant_id)
            _refuse_under_freeze(cur, tenant_id, composed=False)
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
            # racing the same idx BLOCKS on the first transaction's lock and
            # THEN aborts this one if that transaction committed (door P3-3;
            # PostgreSQL's unique-index wait, not an immediate error). The
            # earlier note said "hits the PK and aborts", which skipped the
            # WAIT — a caller reading it would expect a fast refusal and get
            # a stall for as long as the other confession takes. Either way
            # the outcome is a loud refusal, never a silently reused slot.
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, "
                "audience_idx) VALUES (%s, %s, %s)",
                (tenant_id, card_id, audience_idx))

        notice_id = compose_notice(
            conn, tenant_id=tenant_id, card_id=card_id,
            audience_idx=audience_idx, owner_ref=approver_ref,
            urgency=urgency, safety_adjacent=True,
            # 0086: the notice DECLARES its lineage. This is what makes
            # `record_approval` below bind the confession's audience rather
            # than the card's newest anything, and what carries the
            # never-held/never-staggered law into `send.py` off the ROW.
            harm_correction=True)

        # The correction's human signs — `record_approval` derives + binds
        # the newest snapshot OF THIS NOTICE'S LINEAGE and seals THIS person
        # in notice.approved.
        record_approval(conn, tenant_id=tenant_id, notice_id=notice_id,
                        approver_ref=approver_ref, reason=reason)

        # THE GUARD: read the snapshot the approval ACTUALLY BOUND and demand
        # it is the confession's.
        with conn.cursor() as cur:
            bound = _bound_snapshot_id(cur, tenant_id, notice_id)
        if bound is None:
            # **A MISSING ROW IS NOT A MATCH (door P3-4) — AND THIS BRANCH
            # IS UNREACHABLE TODAY, measured: a sabotage replacing it with
            # `if False:` leaves the suite green.** Said rather than left
            # to read as a live guard. The read it replaces was
            # `cur.fetchone()[0]`, which raises `TypeError` on no row — an
            # untyped crash out of the one guard whose entire job is a
            # NAMED refusal, and a caller's `except ValueError` would not
            # catch it. Nothing can produce the no-row case from here
            # (the approval was recorded in this same transaction three
            # lines up), which is precisely why the shape must be a
            # refusal rather than an assumption: the helper's `None`
            # return IS reachable and IS witnessed
            # (`test_the_guard_reads_the_BOUND_snapshot_never_a_RE_DERIVATION`
            # asks it for a card with no notice), so the value exists and
            # this is where it must not be mistaken for a match.
            raise ValueError(
                f"the confession's notice {notice_id!r} carries no readable "
                "approval immediately after being approved: refusing to "
                "confirm a binding that cannot be read")
        if bound != str(confession_snapshot_id):
            raise ValueError(
                f"the confession's approval bound snapshot {bound!r}, not the "
                f"confession's own {str(confession_snapshot_id)!r}: a newer "
                "snapshot IN THIS LINEAGE — another confession — sealed on "
                "this card between the confession's seal (C1a) and this "
                "approval, and `record_approval` binds the NEWEST of the "
                "lineage, so this approval would confess to a different set "
                "of harmed people. Refusing and rolling the whole re-notify "
                "back: a confession that bound the wrong audience is a FALSE "
                "confession, worse than none")
        # ── THE FREEZE, RE-READ IMMEDIATELY BEFORE COMMIT ──
        # **THE FIRST READ WAS CHECK-THEN-ACT, WHICH §5.7 ALREADY NAMES:
        # *"checks without a fence are a race, not a lock."*** A freeze
        # committing between the read at the top of this transaction and
        # this COMMIT let a SINGLE-APPROVER confession land — blocked at
        # the wire, but the forbidden artifact EXISTS: approved, permanent
        # (`approvals` is INSERT-only) and ready to fly the moment the
        # freeze lifts, on exactly the one signature the freeze was thrown
        # to distrust.
        # **`FOR SHARE` ON THE TWO SWITCH ROWS WAS THE FIRST CURE AND IT
        # DOES NOT HOLD — MEASURED AGAINST `set_freeze`'S ACTUAL WRITES.**
        # The platform leg is an UPDATE of a row that always exists, so a
        # share lock would serialize it; the CAMPUS leg is an `INSERT …
        # ON CONFLICT`, and `freeze.py` says in words that *"a campus's
        # first row lands only on its first throw"* — so on the throw that
        # matters most there is no row to lock, and a lock clause taken
        # over zero rows is a lock over nothing. (It would also make the
        # gravest switch in the system WAIT on a confession, which is the
        # wrong way round.) So the honest shape is check-then-act closed
        # by RE-CHECK-then-refuse: the same read, at READ COMMITTED, which
        # takes a fresh snapshot per statement and therefore SEES the
        # freeze that committed since. Everything above rolls back with
        # this refusal — the whole act or none of it.
        # **THE RESIDUAL, NAMED:** a freeze committing between this
        # statement and the COMMIT itself still lands after a lawful
        # confession. That window is the transaction's own commit, not a
        # composition and an approval; and the wire refuses it anyway
        # (`current_epoch` reads the same switches). Closing it needs
        # SERIALIZABLE or an advisory lock `set_freeze` also takes —
        # neither is this piece's to introduce alone.
        with conn.cursor() as cur:
            _refuse_under_freeze(cur, tenant_id, composed=True)
        return notice_id


def _refuse_under_freeze(cur, tenant_id: str, *, composed: bool) -> None:
    """Canon (ARCHITECTURE.md:695-698): under an active send-freeze a
    correction requires TWO-PERSON approval, and that ceremony is unbuilt.

    **READ THE WAY THE FENCE READS IT, because a second reading of one
    switch is a disagreement waiting to happen.** Missing PLATFORM row =
    FROZEN (fail closed); absent CAMPUS row = unfrozen. Both are checked:
    canon says "an active send-freeze" and the global switch is one.

    One function, both call sites — the entry check and the pre-commit
    re-check — because two copies of one switch reading is the exact
    disagreement this docstring's first paragraph warns about.
    """
    cur.execute(
        "SELECT COALESCE((SELECT (p.value->>'frozen')::boolean "
        "                 FROM spine.send_policy p "
        "                 WHERE p.policy_key = 'global_send_freeze'), true), "
        "       COALESCE((SELECT f.frozen "
        "                 FROM spine.tenant_send_freeze f "
        "                 WHERE f.tenant_id = %s), false)",
        (tenant_id,))
    global_frozen, tenant_frozen = cur.fetchone()
    if not (global_frozen or tenant_frozen):
        return
    which = "GLOBAL" if global_frozen else "campus"
    when = ("was thrown WHILE this confession was being composed and "
            "approved" if composed else "is live")
    left = ("the whole act — notice, audience slot, approval and staged "
            "events — is rolled back" if composed else
            "nothing has been composed and nothing approved")
    raise ValueError(
        f"the {which} send FREEZE {when}, and canon "
        "(ARCHITECTURE.md:695-698) requires a correction under "
        "an active send-freeze to carry TWO-PERSON approval "
        "(E9.3-class) — the freeze exists precisely for the "
        "compromised-approver / channel-hijack case that a "
        "single-approver correction would re-open. This piece "
        "approves on ONE named human's authority and the "
        "two-person ceremony is NOT BUILT, so the confession "
        f"is refused rather than flown on the one signature the "
        f"freeze was thrown to distrust: {left}. Lift the freeze "
        "(notify/freeze.py, which records who and why) or build "
        "the second-approver ceremony")


def _bound_snapshot_id(cur, tenant_id: str, notice_id: str) -> str | None:
    """The snapshot this notice's approval ACTUALLY BOUND — read back out of
    `approvals.artifact`, never re-derived. (`send.py`'s own join.)

    **THAT IT IS NOT A DERIVATION IS THE WHOLE POINT.** The guard above asks
    "did this approval bind the confession?", and the only honest answer is
    the approval row itself: `record_approval` writes the snapshot into the
    artifact it then hashes, so the artifact IS the record of what the human
    signed. Re-running the derivation instead would compare the derivation to
    itself and agree with whatever it happened to produce — the
    self-referential shape §5.7's authorization epoch was cured of one module
    over. Extracted so the witness can call the same read the guard does; a
    second copy of this join is a second thing to keep true.

    Returns `None` when the notice does not exist in this tenant or carries
    no approval — the caller REFUSES on that, because a missing row is not a
    match and must never be allowed to read as one.
    """
    cur.execute(
        "SELECT a.artifact->>'snapshot_id' "
        "FROM spine.notices n "
        "JOIN spine.approvals a ON a.tenant_id = n.tenant_id "
        "  AND a.approval_id = n.approval_id "
        "WHERE n.tenant_id = %s AND n.notice_id = %s",
        (tenant_id, notice_id))
    row = cur.fetchone()
    return row[0] if row else None
