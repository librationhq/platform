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
*(Corrected 2026-12-01, #1107: and from a named person's own live
declaration on a place the corrected notice reached, through ③b, so a person
the harmful notice reached by her declaration alone is confessed too.)*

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
*(Corrected 2026-12-01, #1107: "no resolvable membership" now reads "no
evidence of either kind". A named person with no current membership but a
live, unrevoked declaration of her own on a place the corrected notice's
sealed seeds reach is sealed with ③b's Recipient as her reason; only a person
with neither fails loud, and still for everyone named with her.)*

**THIS MODULE IS NOW ALL OF C1, AND THE TITLE ABOVE NAMES ONLY ITS FIRST
PIECE — appended rather than rewritten (the shape `compose.py` names: a
correction appended leaves the stale version where a reader meets it
first, so this says plainly what the file holds).**
`mint_correction_audience` is **C1a**, the audience, and everything above
is about it. `compose_and_approve_confession` is **C1b**, the binding —
the only lawful mint. `authorize_confession_send` is **C1c**, the wiring:
a sealed `correction.issued` → C1a → C1b → an EXPLICIT expiry → an item
on §5.7's outbox rail, with the harmed set and the approver taken out of
the event so a confession can only ever name the people a named human
named. `confession_reach` is C1c's tally — the read that makes *"we told
that person"* checkable per name instead of asserted.

**2026-10-31, HR-2 (~~rulings 194, 216~~ the settlement's row `PR-194` and
ruling 216, corrected 2026-11-04: the register's own 194 is another subject;
ARCHITECTURE.md:1157-1172).**
`confession_told_first` is the ordering guard's record: per harmed person
of the sealed set, told first (reached at gateway-accepted or better, or
one of their last-inch tasks closed with a resolver on the row) or not,
counted per reason, no person ever listed. `correction.py::correction_holds` reads it in place of its
own copy, so the terminal organ, the console's holds read and HR-2 read
one law. ~~At this base no outward explanation surface exists for it to
gate~~ *(corrected 2026-11-04: true only under the census's classes, and only
while `console_api.py::console_card_notices` is classed by its intended
audience. That route needs no session at this base and serves this notice's
signed words and its approval's reason, so anyone holding a card id reads them
before anyone is told, until ruling 213's QG-1 gates it; root's. It is gated
since 2026-11-24, #534: a caller needs a witnessed seat of this campus)*;
D-031's
floored early release is not built.
"""
from __future__ import annotations

import json
import threading
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from uuid import UUID

from psycopg import pq

from packages.spine.criteria.expand import expand
from packages.spine.criteria.people import (
    Audience, Recipient, dedupe, seal_assessment, union_declared_dependencies)
from packages.spine.notify.compose import (
    URGENCY_FLOOR, compose_notice, record_approval)
from packages.spine.notify.freeze import _refuse_under_freeze
from packages.spine.notify.restore_reach import (_ENDING_MARKS,
                                                 _OBLIGATION_ENDED,
                                                 reached_only_after_end)
from packages.spine.reasons import (
    has_visible_character,
    is_visible_single_line,
)
from packages.spine.route.apply import ActionRefused, commit_action
from packages.spine.statespec.model import TERMINALS, Base, Protect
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

#: `URGENCY_FLOOR` and `_refuse_under_freeze` are IMPORTED above, not
#: defined here, since the C1b cure-3 door. Both were born in this file and
#: both were therefore laws about ONE FUNCTION rather than about the
#: LINEAGE: a caller composing `compose_notice(harm_correction=True)` and
#: approving it directly met neither. The floor now rides `compose.py`'s
#: constructor beside canon U4's ratified enum, and the freeze reading
#: rides `freeze.py`, which owns the switches — one reading each, imported
#: by every path. The names stay re-exported from this module because this
#: is where the reading was declared and where a reader of C1b looks first.


def mint_correction_audience(conn, *, tenant_id: str, card_id: str,
                             corrected_notice_id: str,
                             harmed_recipients) -> str:
    """Seal the NAMED harmed people into an `impact_snapshot`, against the
    corrected notice's own signed release. Returns the snapshot_id.

    `harmed_recipients` are the member refs the human named in the correction
    — the authority for this audience. They are deduped (one person named
    twice is one recipient). Refuses if none are named, if the corrected
    notice has no approved snapshot, or if any named-harmed member has no
    resolvable membership. *(Corrected 2026-12-01, #1107: no current
    membership AND no live declaration of her own on a place the corrected
    notice reached; a refusal of ③b's own comes before that one.)*
    """
    if harmed_recipients is None:
        raw_items: list = []
    elif (isinstance(harmed_recipients,
                     (str, bytes, bytearray, memoryview, Mapping))
          or not isinstance(harmed_recipients, Iterable)):
        raise ValueError(
            "harmed_recipients must be a sequence/iterable of recipient refs, "
            "not a bare string, bytes, mapping, or scalar — a confession must "
            "name each harmed person explicitly")
    else:
        raw_items = list(harmed_recipients)
    if not all(isinstance(h, str) and is_visible_single_line(h)
               for h in raw_items):
        raise ValueError(
            "a confession must know who it is owed to — no harmed member was "
            "named for a blank, whitespace-only, invisible, multiline, "
            "control, or non-string harmed_recipients entry")
    harmed = sorted(set(raw_items))
    if not harmed:
        # The safety floor never fails quiet (the same law `issue_correction`
        # carries): a confession that knows no one it is owed to is not a
        # confession.
        raise ValueError(
            "a confession must know who it is owed to — no harmed member was "
            "named")

    with conn.transaction():
        with conn.cursor() as cur:
            # ~~"The reads below rely on RLS to scope to this tenant; an unset
            # GUC would return ZERO rows and read as 'the notice was never
            # signed'."~~ — RETIRED 2026-08-25 (the census arc): this path's
            # connection is `_conn()`'s `postgres` — rolsuper/rolbypassrls,
            # measured and recorded in ratified retire-form at
            # `api/console_api.py:236-238` — so RLS does not bind here and an
            # unset GUC zeroes nothing. The reads below carry their own
            # `WHERE n.tenant_id = %s`, so the real failure is the OTHER one:
            # the read SUCCEEDS against whatever tenant this work was handed,
            # full and valid-looking. This guard is the only belt — it proves
            # the session may see the tenant BEFORE any row is read. Fail loud
            # on the missing context (the `resolve_people` idiom); never sign
            # a confession into a campus nobody granted.
            assert_session_tenant(cur, tenant_id)

            # ① THE CORRECTED NOTICE → ITS APPROVED SNAPSHOT. The join walks
            #    notice → approval → the snapshot the human actually signed
            #    (`send.py`'s own resolution: `a.artifact->>'snapshot_id'`). A
            #    DRAFT notice has a NULL `approval_id` and joins to nothing —
            #    which is the refusal, not an error. `n.card_id = %s` keeps the
            #    confession and the guidance it corrects on ONE card.
            cur.execute(
                "SELECT s.graph_release_ref, s.criteria_version, "
                "       s.threshold_versions, s.seeds "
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
            release_id, criteria_version, sealed_thresholds, seeds = signed

            # ② EACH NAMED-HARMED MEMBER → THEIR REAL MEMBERSHIP ROW(S). Queried
            #    by member (the human named PEOPLE), not by entity, and limited
            #    to the institution's current belief (`superseded_at IS NULL`).
            #    A member with no row cannot be given an honest Recipient.
            #    (Corrected 2026-12-01, #1107: not by this read alone. ③b below
            #    may give her one from her own declaration, and ③c decides.)
            cur.execute(
                "SELECT member_ref, entity_ref, relation, source, as_of, "
                "       membership_id "
                "FROM spine.memberships "
                "WHERE tenant_id = %s AND member_ref = ANY(%s) "
                "  AND superseded_at IS NULL "
                "ORDER BY member_ref, entity_ref, relation, source",
                (tenant_id, harmed))
            rows = cur.fetchall()
        # 2026-12-01 (#1107): the refusal that stood here now stands after ③b,
        # below. A named person with no membership row may still hold a live
        # declaration on a place the corrected notice reached, and ③b already
        # builds her real Recipient; refused here, she refused the apology for
        # everyone named with her.

        # ③ THE NAMED AUDIENCE — no graph walk. `entity_path` is empty because
        #    no edge reached these people: they were NAMED, and the sealed
        #    trace's `edge_types` says so honestly ([]). `as_of` rides from the
        #    real row so the digest commits to real evidence; `stale` is the
        #    same honest computation `resolve_people` makes against the borrowed
        #    freshness threshold (declared/high_need/under_doubt stay False — a
        #    named-harm inclusion carries none of those computed reasons).
        #    2026-11-27 (#560, slice 1): from this change a named person's
        #    unrevoked declaration on a place the corrected notice reached is
        #    sealed as its own reason through `union_declared_dependencies`
        #    (③b below); the rest of this comment still holds for every other
        #    named person, and for every membership reason.
        #    2026-12-01 (#1107): ③b's declaration also RESOLVES a named person
        #    with no membership row; her only reasons are then ③b's, and the
        #    refusal reads both (③c).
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

        # ③b THE DECLARED AMONG THE NAMED (#560, slice 1; R6 flag 6: `high_need`
        #    IS `declared`). A named person who told the campus a place blocks
        #    her, on a place the corrected notice's own assessment reached, is
        #    the most-at-risk class on the correction exactly as on an ordinary
        #    notice: so the mark is computed by §5.5 step 4's own function, live
        #    at this authorization (a declaration revoked since is not chased; one
        #    placed since counts), never borrowed from the harm's trace. The
        #    reached set is re-expanded from the seeds the corrected snapshot
        #    sealed (0139), under its own graph release, ontology and depth, as
        #    `living_candidate.py` re-expands a signed context. Only the NAMED
        #    keep what it adds, appended after their memberships, unaltered:
        #    nobody unnamed enters a confession. Seeds NULL (a confession being
        #    corrected, or a snapshot sealed before 0139): nothing is read, as
        #    before. A release whose rule lacks `high_need_on_blocks` refuses
        #    here, before anything is sealed.
        if seeds is not None:
            ontology = str(sealed_thresholds.get("ontology_release", ""))
            with conn.cursor() as cur:
                assert_session_tenant(cur, tenant_id)
                reached = expand(
                    cur, tenant_id=tenant_id, release_id=str(release_id),
                    ontology_release=ontology, seeds=list(seeds),
                    max_depth=int(sealed_thresholds["depth_bound"]), doubt=False)
                declared = union_declared_dependencies(
                    cur, tenant_id=tenant_id, card_id=str(card_id),
                    expansion=reached, ontology_release=ontology,
                    audience=Audience(recipients=()))
            named = set(harmed)
            recipients += tuple(r for r in declared.recipients
                                if r.member_ref in named)

        # ③c ONE JUDGMENT, USED TWICE (2026-12-01, #1107). A named person
        #    resolves when ② found her current membership OR ③b found her live
        #    declaration on the reach: the Recipients above ARE the evidence, so
        #    who is unresolved is read off them and no second query exists. A
        #    refusal of ③b's own (no rule, no key, an expansion reaching
        #    nothing) therefore comes before this one.
        resolved = {r.member_ref for r in recipients}
        unresolvable = [h for h in harmed if h not in resolved]
        if unresolvable:
            # FAIL LOUD — never a fabricated reason_ref, never a silent drop.
            raise ValueError(
                f"{len(unresolvable)} of the named harmed members cannot be "
                "resolved to a membership in this tenant or to their own live "
                "declaration on a place the corrected notice reached: a "
                "confession's Recipients are built from REAL evidence, so a "
                "person with neither cannot be sealed honestly. That is "
                "C2/D-034's reach-ref territory (the ruled-but-unbuilt "
                "retention) — refusing the whole confession rather than sealing "
                "a guess into an immutable row")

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
                                   authorizer: Mapping[str, str],
                                   expiry: datetime,
                                   urgency: str = "urgent",
                                   correction_event_id: str | None = None
                                   ) -> str:
    """PIECE C1b — bind the confession's re-notify to EXACTLY its own sealed
    audience. Composes the notice on a FRESH slot and lets the correction's
    human approve it; returns the confession notice_id.

    **THE APPROVER IS THE CORRECTION'S HUMAN — NOT A SECOND CEREMONY.** A
    confession's authority is the person who NAMED the harm in
    `correction.issued`. C1's wiring passes that actor here as `approver_ref`,
    and it is also the notice's `owner_ref` — the accountable name §5.6's
    triad hangs the re-notify on. No fresh sign-off is invented.

    The witnessed authorizer and their selected expiry are recorded in
    `notice.approved` within this approval transaction.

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
    **"TWICE" IS NOW THREE TIMES ON THIS PATH, AND THE MIDDLE ONE IS NOT
    THIS FUNCTION'S (the cure-3 door's F2).** `record_approval` reads the
    switch itself whenever the notice is a harm_correction, because this
    function's check guarded a PATH while the forbidden artifact is minted
    by the ACT — `compose_notice(harm_correction=True)` + `record_approval`
    never came through here at all. On THIS path that middle read lands
    between the two below, so it now catches the mid-act throw first; the
    pre-commit re-check still owns the window AFTER the approval row lands
    and before COMMIT, and carries its own witness rather than borrowing
    the mid-act one (a guard that lands earlier silently steals the older
    guard's proof).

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

    **`correction_event_id` IS PROVENANCE, AND ONLY THE WIRING HAS IT
    (0087).** When a sealed `correction.issued` drove this act, C1c passes
    its event id and this function records it ON ITS OWN DRAFT — the
    structural key that makes one correction confessable ONCE (C1c's
    double-arm guard) and lets `confession_reach` READ the tie-back
    instead of deriving one. It is keyword-only and defaults to `None`, so
    every direct caller is unchanged and its confession honestly records
    no correction: none drove it.

    **AND IT REOPENS A COMPLETED PROTECT TRACK (U11f, door 4450 A1 — ~~a
    presumed ruling under SR-7~~).** **2026-09-24: the edge was acted on
    under ruling 33 (the hand never blocks on the founder), recorded as a
    written assumption in `exchange/PRESUMED_RULINGS.md` PR-10 with two
    dated corrections; the word it seals is the founder's to rule (his
    fork under Set Two's ruling 20), and until then it rides the mint's
    `impact.assessed` and claims no canon word.**
    The fresh slot is an audience owed a
    notice AFTER the estimate — the statespec's `audience_added` edge. On
    (active, guiding | protect_complete) the card's protect axis moves to
    `guiding` in this transaction, under the card lock, ~~and
    `impact.expanded` seals the human's claim beside the slot~~ **sealing
    nothing of its own (U11f-b, 2026-09-24): it rides C1a's
    `impact.assessed`, staged with the snapshot the approval below must
    bind, until the founder rules which word the reopen carries**. Without it a
    completed card carried an `unserved` slot and an approved confession
    under `protect_complete` — I1 and I6 broken in stored state — and
    `record_approval` now refuses to advance a draft on a completed track,
    so the reopen must land before the approval does.
    **OFF THAT SPAN IT IS REFUSED OR FROZEN (U11g, door 4463 A1/A2).** A
    card that has LEFT `active` with its track complete —
    `resolved_pending_proof` or a terminal — is refused by name, the route
    being `correction.py::reopen_for_correction`; on the card that act
    reopens, the confession composes on the frozen audience-of-record it
    already carries: no slot, no `impact.expanded`, `protect` untouched.
    (U11h, door 4471 A2: a terminal is refused whatever its track.)

    **WHAT THIS PIECE DOES NOT DO — THE SEAMS IT CARRIES, NAMED SO THEY
    ARE OWED RATHER THAN FORGOTTEN:**

      * **C1c MUST MINT THROUGH THIS FUNCTION — THE BIND PROOF LIVES
        NOWHERE ELSE (door 4's F3: the docket the fence points at, now
        actually carried here).** The identity fence proves the bind
        only for notices minted here: dispatch cannot tell mints apart,
        because the row does not record which act made it. Direct
        composition (`compose_notice(harm_correction=True)` +
        `record_approval`) carries the floor, the freeze, and the
        reassess refusal — but NOT the proof that the approval bound
        THIS confession's own snapshot. A C1c that composes directly
        builds on an unproven bind.
      * **THE FLOOR, THE LINEAGE FLAG AND THE CORRECTION KEY ARE
        PYTHON-SIDE LAW ON MUTABLE ROWS.** `notices.urgency` and
        `notices.harm_correction` carry no DML guard at rest (unlike
        `impact_snapshots.harm_correction`, immutable by trigger): a
        raw UPDATE can sink an approved confession below the floor or
        strip its lineage, and nothing refuses it. **`notices.
        correction_event_id` is now the THIRD column on that list and
        the gravest of them** — since 0087 it is what C1c's double-arm
        guard READS and what its advisory lease is KEYED on, so a bare
        UPDATE clearing it re-opens the double-confession (the harmed
        person texted twice past their STOP) and erases the tie-back
        `confession_reach` reports, in one statement, with nothing
        refusing. Schema teeth are a future migration's to seat; until
        then the constructors are the floor's only home, and every
        reader of these columns inherits that ceiling.

      * **`expiry` IS NULL HERE, AND THE CLAIM THAT USED TO SIT IN THIS
        BULLET WAS FALSE.** It said `0006`'s `expiry_in_flight` CHECK
        means this notice *"CANNOT reach a live state until something
        sets it — the database enforces the gap"*. The CHECK accepts any
        non-NULL expiry in the active state. On ordinary dispatch, `run_send`
        supplies seven days after the send clock if expiry is still NULL.
        That ordinary fallback awaits the founder's ratification (fork D6).
        On the confession path, `authorize_confession_send` requires the
        caller's expiry and writes it to the approved notice in the same
        transaction that arms dispatch. The send preserves that value.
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
        and, on `retouch`, strip the confession's approval. ~~No caller
        does it and no guard stops it; the class-check belongs with C1c's
        lifecycle work, and it is named rather than half-built.~~
        **STRUCK, AND THE GUARD BUILT (the cure-3 door's F1).** A door
        drove this bullet end to end — approved confession → reassess →
        machine CAS out of `approved` → re-approval binding a SIBLING's
        snapshot — so the record ended up saying a named human confessed
        to people they never named. A law written in a docstring and
        deferred to a later piece is not a law, and this one was one
        function call away from a false confession the whole time.
        `reassess_notice` now REFUSES a harm_correction notice by name,
        before it computes anything (its own header carries the chapter).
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
            # ~~"An unset tenant GUC would hide every existing audience
            # under RLS and read as 'slot 0 is free'"~~ — RETIRED
            # 2026-08-25 (the census arc): RLS does not bind on this
            # `postgres` path (`api/console_api.py:236-238`), and the MAX
            # read below carries `WHERE tenant_id = %s AND card_id = %s`,
            # so the slot arithmetic is right-campus regardless. What this
            # guard stops is a session with NO AUTHORITY over the campus
            # minting audiences into it — fail loud on the missing context
            # (mint_correction_audience's own reasoning); never seat an
            # audience nobody granted.
            assert_session_tenant(cur, tenant_id)
            _refuse_under_freeze(cur, tenant_id, composed=False)
            # THE CARD LOCK, FIRST (U11f): this act moves the protect axis
            # below, and every mover of that axis holds this lock while it
            # reads (`complete_protect`'s law) — so an evaluation racing
            # this confession waits, then sees the owed slot. It reads the
            # base and the track too (U11g), which decide what this act may
            # seat at all. **R-1 (2026-09-24, door 4471 A3): the engine
            # takes the lock and reads the card whole — the move below is
            # `commit_action`'s, and a refusal hands back the card as it
            # read it. The lock stays with this transaction either way.**
            #
            # A FRESH slot, never the harming notice's (slot 0). The
            # `impact_snapshots` audience is CARD-scoped, so the slot does
            # not change what `record_approval` binds — but a confession on
            # the harming notice's own audience would read as a second notice
            # on that same audience, which it is not. Next idx above every
            # audience this card already carries.
            #
            # ── THE STATESPEC'S `audience_added` (U11f, door 4450 A1;
            # ~~a PRESUMED RULING under SR-7~~ **2026-09-24: acted on under
            # ruling 33, recorded at PR-10 — the docstring's dated
            # sentence**), **performed by the engine since R-1**: on the
            # track's live span — (active, guiding | protect_complete), the
            # action's own guard asked of the real card — one owed slot is
            # seated at the next `audience_idx` and a completed track
            # REOPENS to `guiding`, so it never reads `protect_complete`
            # over this owed slot (I1) or over the notice approved below
            # (I6); `guiding` stays `guiding`. **No seal here (U11f-b; doors
            # 4463 A4, 4484 A2): the edge RIDES C1a's `impact.assessed` —
            # `rides=` tells the engine the word is already staged, by
            # `seal_assessment` with the snapshot, and the bind guard below
            # commits this move only with an approval bound to exactly that
            # snapshot. The human is the approval's.** ~~ponytail: the guard
            # is probed per protect value on an otherwise-default card, and
            # the effect read once off protect_complete … If either changes,
            # hydrate the real card into the CardState and evaluate guard
            # and effect on it.~~ **Done (R-1): the engine does exactly
            # that.** A second confession on this card waits at the lock,
            # then seats the next slot fresh.
            reused_idx: int | None = None
            # #2849 / #3148: lock the card first and check whether a lawful
            # retry on an active guiding card (either keyed to this same
            # `correction_event_id` or a direct-C1b retry with
            # `correction_event_id IS NULL`) can reuse an existing `unserved`
            # slot that carries ONLY zero-delivery `withdrawn`/`rejected`
            # confession notice(s) with the matching `correction_event_id`
            # (and zero other notices). Reusing that slot prevents orphaning
            # an undischargable `harm_correction` slot and deadlocking
            # `complete_protect()`.
            cur.execute(
                "SELECT base, protect FROM spine.cards "
                "WHERE tenant_id = %s AND card_id = %s FOR NO KEY UPDATE",
                (tenant_id, card_id))
            card_row = cur.fetchone()
            if (card_row is not None
                    and card_row[0] == Base.ACTIVE.value
                    and card_row[1] == Protect.GUIDING.value):
                cur.execute(
                    "SELECT a.audience_idx FROM spine.audiences a "
                    "WHERE a.tenant_id = %s AND a.card_id = %s "
                    "  AND a.status = 'unserved' "
                    "  AND EXISTS ("
                    "    SELECT 1 FROM spine.notices n "
                    "    WHERE n.tenant_id = a.tenant_id "
                    "      AND n.card_id = a.card_id "
                    "      AND n.audience_idx = a.audience_idx "
                    "      AND n.harm_correction "
                    "      AND n.correction_event_id IS NOT DISTINCT FROM %s::uuid "
                    "      AND n.state IN ('withdrawn', 'rejected') "
                    "      AND NOT EXISTS ("
                    "        SELECT 1 FROM spine.delivery_projections d "
                    "        WHERE d.tenant_id = n.tenant_id "
                    "          AND d.notice_id = n.notice_id)) "
                    "  AND NOT EXISTS ("
                    "    SELECT 1 FROM spine.notices n2 "
                    "    WHERE n2.tenant_id = a.tenant_id "
                    "      AND n2.card_id = a.card_id "
                    "      AND n2.audience_idx = a.audience_idx "
                    "      AND (NOT n2.harm_correction "
                    "           OR n2.correction_event_id IS DISTINCT FROM %s::uuid "
                    "           OR n2.state NOT IN ('withdrawn', 'rejected') "
                    "           OR EXISTS ("
                    "             SELECT 1 FROM spine.delivery_projections d2 "
                    "             WHERE d2.tenant_id = n2.tenant_id "
                    "               AND d2.notice_id = n2.notice_id))) "
                    "ORDER BY a.audience_idx DESC LIMIT 1",
                    (tenant_id, card_id, correction_event_id,
                     correction_event_id))
                found = cur.fetchone()
                if found is not None:
                    reused_idx = found[0]
            if reused_idx is not None:
                audience_idx = reused_idx
            else:
                try:
                    commit_action(conn, tenant_id, card_id, "audience_added",
                                  None, rides="impact.assessed")
                except ActionRefused as exc:
                    base, protect = ((exc.state.base.value,
                                      exc.state.protect.value)
                                     if exc.state else (None, None))
                    if base != Base.REOPENED_FOR_CORRECTION.value:
                        # ── OFF THE LIVE SPAN (U11g, door 4463 A1): the card
                        # has LEFT `active` with its track complete —
                        # `resolved_pending_proof` (0003's I3 forces the
                        # completion) or a terminal. The statespec enables
                        # `audience_added` on neither, so a slot would sit owed
                        # under `protect_complete` (I1 broken), and no notice
                        # advances off `active` or the reopened state. Raising
                        # rolls the whole act back: no slot, no seal, no
                        # approval. U11h (door 4471 A2): a terminal is refused
                        # whatever its track; C1c reads the same refusal above
                        # C1a's mint (A1), and this locked read stays the belt.
                        _refuse_off_span(card_id, base, protect)
                        # ponytail: a card BEFORE the track opens (the suite's
                        # confession fixtures sit on `triaged` cards; door 4471
                        # W1 measured 83 tests on that ceiling) still gets its
                        # slot by hand and no move — today's shape, off the
                        # model. Refuse here once the fixtures route their cards.
                        cur.execute(
                            "INSERT INTO spine.audiences (tenant_id, card_id, "
                            "audience_idx) SELECT %s, %s, "
                            "COALESCE(MAX(audience_idx), -1) + 1 "
                            "FROM spine.audiences "
                            "WHERE tenant_id = %s AND card_id = %s",
                            (tenant_id, card_id, tenant_id, card_id))
                    # else ── THE FROZEN AUDIENCE-OF-RECORD (U11g, door 4463 A2
                    # — settled by the hand on canon's letter). §5.9's reopen
                    # row opens "a fresh notice lifecycle on the (frozen) sealed
                    # audience-of-record", and the statespec agrees: on this
                    # base `audience_added` is disabled and `notice_draft_aud{i}`
                    # drafts on an EXISTING slot whatever its status. So no slot
                    # is seated, no seal lands, and `protect` stays where the
                    # terminal left it (I1 unconditional; I3 keeps its
                    # `protect_complete` for the return). The confession rides
                    # the newest slot already seated — C1a refused unless a
                    # signed notice, and so its slot, is on this card. The slot
                    # is bookkeeping; who is reached is the confession's own
                    # sealed snapshot (0086's lineage).
                # THE SLOT this confession composes on: the one just seated, or
                # the reopened card's newest — read under the lock, so no other
                # confession's slot can be between.
                cur.execute(
                    "SELECT COALESCE(MAX(audience_idx), -1) "
                    "FROM spine.audiences WHERE tenant_id = %s AND card_id = %s",
                    (tenant_id, card_id))
                audience_idx = cur.fetchone()[0]

        notice_id = compose_notice(
            conn, tenant_id=tenant_id, card_id=card_id,
            audience_idx=audience_idx, owner_ref=approver_ref,
            # **NO ENTITY, AND THAT IS A FACT ABOUT A CONFESSION RATHER
            # THAN A GAP (D-086 piece 1).** This act mints its audience
            # from a HUMAN NAMING THE HARMED — `harmed` above is member
            # refs, not places — so there is no resolved entity anywhere
            # in this transaction. The correction templates declare
            # `{campus}` alone and no `{place}` for exactly that reason:
            # a place slot here could only ever be filled by the machine
            # inventing one, and `select_and_fill` refuses an empty list
            # the moment a template asks for a place. Whether a
            # correction SHOULD name the place its original named is the
            # founder's, and it is A45's flag F-A45-3 rather than a
            # guess —
            # the honest source would be the harming notice's own frozen
            # `template_slots`, which is a read this act does not make.
            entities=[],
            urgency=urgency, safety_adjacent=True,
            # 0086: the notice DECLARES its lineage. This is what makes
            # `record_approval` below bind the confession's audience rather
            # than the card's newest anything, and what carries the
            # never-held/never-staggered law into `send.py` off the ROW.
            harm_correction=True)

        if correction_event_id is not None:
            # 0087 — WHICH correction this confession is, recorded on the
            # draft it belongs to, inside the same transaction that
            # composes and approves it: a confession that flew without its
            # key would be exactly the un-keyed row the guard cannot see.
            # An UPDATE rather than a `compose_notice` parameter, because
            # this is the CONFESSION's provenance and `compose_notice` is
            # the constructor every ordinary notice in the system goes
            # through.
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.notices SET correction_event_id = %s "
                    "WHERE tenant_id = %s AND notice_id = %s",
                    (correction_event_id, tenant_id, notice_id))

        # The correction's human signs — `record_approval` derives + binds
        # the newest snapshot OF THIS NOTICE'S LINEAGE and seals THIS person
        # in notice.approved.
        record_approval(conn, tenant_id=tenant_id, notice_id=notice_id,
                        approver_ref=approver_ref, reason=reason,
                        authorized_by=authorizer, expiry=expiry)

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


#: ONE CONFESSION AT A TIME **INSIDE THIS PROCESS** — the leg the database
#: lease below cannot carry, and the reason the earlier cure's "CLOSED" was
#: only half earned. `pg_advisory_lock` is SESSION-scoped and RE-ENTRANT:
#: two threads sharing ONE connection are BOTH granted it instantly, so the
#: lease serialises nothing between them.
#: **WHAT THAT COSTS WAS MEASURED, AND IT IS NOT THE DOUBLE-TEXT THE FIRST
#: TWO WRITINGS OF THIS NOTE CLAIMED.** Lift this lock AND blind the
#: connection-mode door below (the pre-door world — the configuration
#: matters, and earlier writings omitted it) and the two threads'
#: `conn.transaction()` stacks collide on the one connection and destroy
#: each other. Across the round-4 door's 15 runs and the round-5 door's
#: 17, the ONE invariant is ZERO armings; everything else is a roll and
#: is stated with its counts rather than as law (the round-4/round-5
#: defect class, twice re-committed inside its own cure): the exception
#: is usually `OutOfOrderTransactionNesting` (15/17) and sometimes
#: `InFailedSqlTransaction`+`ForeignKeyViolation` (2/17); the shared
#: connection is usually left mid-transaction (14/17) and sometimes
#: clean IDLE (3/17); permanent orphan `impact_snapshots` are left
#: SOMETIMES (round-4: 3 of 15 runs left any — two rows twice, one row
#: once; round-5: 5 of 17, two rows or none — the seals usually die
#: inside the doomed connection's own still-open transaction, so "C1a's
#: seal commits before the collision" was the MINORITY mechanism once
#: stated as fact). Nobody's apology is sent at all and the
#: operator is handed an opaque psycopg traceback. **The double-text lives
#: on the OTHER axis — two CONNECTIONS — and the pg lease is what closes
#: that.** What this lock buys HERE is that ONE confession completes
#: cleanly and the loser is refused BY NAME by the double-arm guard.
#: (Re-measured after the connection-mode door landed below: with this lock
#: lifted but the door IN PLACE the loser now trips that door instead —
#: 3/3 cure-round runs and 17/17 round-5 door runs, one clean confession
#: and one refusal reading `idle=False`, zero orphans. That door reads a
#: SAMPLE of a connection another thread may be between statements on, so
#: it is a coincidence of timing, never a replacement for this lock, and it
#: refuses for the shape rather than naming the confession that already
#: happened.)
#: (`pipeline.py`'s `_card_lease` carries the re-entrancy FACT in words and
#: then explicitly declines to extrapolate from it — "which is a larger
#: problem than this lock". The extrapolation above is this file's own
#: measurement, not a caveat borrowed from there; the borrowed part is the
#: probe shape its door left behind.) This closes the WITHIN-A-PROCESS
#: half; the pg lease closes the ACROSS-PROCESSES half. Neither is enough
#: alone.
#: ponytail: ONE COARSE LOCK — every in-process confession serialises,
#: not only the ones naming the same correction. A confession follows a
#: named human sealing a correction, so it is rare, and correctness is the
#: whole point of this path; the day confession volume makes serialising
#: them a cost, key it (a dict of per-`(tenant, correction)` locks under a
#: small guard lock) and keep the acquire ORDER below exactly as it is.
_ONE_CONFESSION_AT_A_TIME = threading.Lock()


@dataclass(frozen=True)
class AuthorizedConfession:
    """Committed confession authorization read back inside the committing
    transaction: notice id, sealed approver ref, and sealed authorizer handle."""
    notice_id: str
    approved_by: str
    authorized_by: str


def authorize_confession_send_record(
    conn, *, tenant_id: str, card_id: str,
    correction_event_id: str, expiry: datetime,
    authorizer: Mapping[str, str],
    urgency: str = "urgent",
) -> AuthorizedConfession:
    """Same C1c wiring as `authorize_confession_send`, returning the committed
    `AuthorizedConfession(notice_id, approved_by, authorized_by)` read inside
    the committing expiry/arming transaction so callers never need a post-commit
    read that races concurrent withdrawals."""
    return _run_under_confession_lease(
        conn, tenant_id=tenant_id, card_id=card_id,
        correction_event_id=correction_event_id, expiry=expiry,
        authorizer=authorizer, urgency=urgency,
        runner=_authorize_under_the_lease_record)


def authorize_confession_send(conn, *, tenant_id: str, card_id: str,
                              correction_event_id: str, expiry: datetime,
                              authorizer: Mapping[str, str],
                              urgency: str = "urgent") -> str:
    """PIECE C1c — THE WIRING. Drive a sealed `correction.issued` all the
    way to an authorized send: C1a's audience, C1b's binding, §5.6's third
    triad leg, and a live item on §5.7's outbox rail. Returns the
    confession's notice_id.

    **THE NAME SAYS AUTHORIZE, NOT REACH, AND THAT IS DELIBERATE.** This
    function reaches nobody. `run_send` drives the wire, and what happens
    there is a per-person fact — accepted, suppressed, failed — that only
    the delivery record may state (`confession_reach` below reads it). A
    name promising reach would make this module claim the thing
    `correction.py` refuses to claim in its own header: *"it does not
    pretend anyone was told"*. Presumed is not confirmed, in a name as much
    as in a payload.

    **THE F1 BOUNDARY CLOSES HERE, BY CONSTRUCTION.** The C1a door left a
    seam: `mint_correction_audience` TRUSTS its `harmed_recipients`, and
    `compose_and_approve_confession` TRUSTS its `approver_ref`. Both now
    come out of the SEALED EVENT and nowhere else. The caller supplies the
    witnessed seat that selected the window, which `record_approval` seals
    beside the approver in `notice.approved`. **A confession may only
    ever name the people a named human actually named**, and
    `correction.issued` is where that naming was sealed (folded into the
    hash chain, with the human in `actor_ref`). Anything else is a machine
    deciding whom the institution owes an apology.

    Refused, loudly, before anything is minted:
      * an event id that names no sealed event in this tenant — including
        a correction that has been STAGED but not yet FOLDED, which is not
        yet a naming anyone can verify;
      * an event that is not a `correction.issued`;
      * a correction sealed on a DIFFERENT card than the caller named (the
        caller and the record must agree about which incident this is);
      * a correction whose actor is not a HUMAN — the sabotage a doctored
        staging row would use to make the system confess to people no
        person ever named;
      * a correction naming no harmed people (a typo correction is not a
        confession) or naming no `corrects_notice_id` (there is no signed
        guidance to seal the confession against — C1a's covenant);
      * a correction carrying no `reason` — the human's own words are what
        C1b records as the approval's reason, and a payload without them
        used to be an untyped `KeyError` out of `payload["reason"]`, one
        function down and AFTER the seal (the C1c door's P2a);
      * a `urgency` below canon's safety floor, and an ACTIVE send-freeze:
        both are C1b's laws, READ HERE TOO because C1b is reached only
        after C1a has sealed. See the two paragraphs below.
      * a card off the live span — C1b's refusal, READ HERE TOO since
        U11h (door 4471 A1) for the same reason: C1b meets it only after
        C1a has sealed;
      * a correction that has ALREADY been confessed. See the next
        paragraph.

    **ONE SEALED CORRECTION IS CONFESSED ONCE, AND IT IS STRUCTURAL
    (0087).** A door called this twice on one `correction.issued`: both
    calls minted, both armed, both flew, and the harmed person got the
    same apology twice — past their live STOP twice. Nothing refused,
    because the correction→confession relation was one-to-many with NO
    KEY: a notice knew it was a `harm_correction` and never knew WHICH
    correction it was. `notices.correction_event_id` is that key, and the
    guard below reads it BEFORE C1a's irreversible seal: a notice on this
    card already carrying this correction, and already ARMED (an item on
    §5.7's rail) or already moved past `approved`, refuses this act by
    name. *(Corrected 2026-11-09, door 7332's B2: but for a notice a named
    human recalled to `withdrawn` before it flew, which delivered nothing;
    the guard's comment below says why.)* **The UNARMED orphan does not
    refuse**, deliberately — that is
    the strand this function's own residual describes, and a guard that
    read it as a delivery would deny the harmed person their apology by a
    second silence. The refusal NAMES EVERY notice on this card carrying
    this correction, with its state and whether it is armed — including
    the unarmed orphans it is deliberately not refusing on — because a
    refusal that listed only the notices it keyed on made the reader
    guess what else was there (the close-out door's P5).

    **AND THAT GUARD IS A CHECK-THEN-ACT UNTIL SOMETHING SERIALISES IT
    — SO A SESSION ADVISORY LEASE DOES (the close-out door's P1).** The
    read above is a bare SELECT at READ COMMITTED with no unique
    constraint under it. On TWO LIVE CONNECTIONS a door drove two
    interleaved calls on ONE correction: both passed that read, both
    sealed, both armed, and the harmed person was texted TWICE past
    their own STOP. §5.7's words, one module over: *"checks without a
    fence are a race, not a lock."* This function now takes a
    SESSION-level `pg_advisory_lock` keyed on `(tenant_id,
    correction_event_id)` before any read that feeds a decision, and
    releases it in a `finally`. SESSION-level and not `_xact_` because
    the act spans several transactions on one connection — a
    transaction lock would die at C1b's first COMMIT and leave the
    arming naked.
    **AND THE LEASE ALONE WAS HALF THE CURE, WHILE THIS PARAGRAPH
    CLAIMED THE WHOLE (the close-out RE-door's P1).** `pg_advisory_lock`
    is SESSION-scoped and RE-ENTRANT: two threads on ONE connection are
    BOTH granted it instantly, so between them the lease serialises
    nothing. **WHAT THAT COSTS IS NOT THE DOUBLE-TEXT THIS PARAGRAPH USED
    TO CLAIM, AND THE ROUND-3 DOOR MEASURED THE DIFFERENCE (its P2).**
    With no module lock AND the connection-mode door below also out of
    the way, the two threads' `conn.transaction()` stacks collide before
    either can arm: zero armings, usually an opaque
    `OutOfOrderTransactionNesting`, sometimes permanent orphan
    `impact_snapshots` (a timing roll; the constant above carries every
    count), and no apology reaching anyone. With the door IN PLACE the
    loser trips it instead — one clean confession, one mode refusal,
    17/17 round-5 runs — a timing coincidence the constant names, never
    a replacement for this lock.
    The act
    therefore ALSO holds
    `_ONE_CONFESSION_AT_A_TIME`, a module-level `threading.Lock` taken
    OUTSIDE the lease and released after it (that constant carries the
    measurement, the ordering argument and the coarse-lock ceiling), so
    that ONE confession completes cleanly and the loser is refused BY
    NAME instead of both being destroyed.
    **WHAT IT CLOSES:** IN THIS PROCESS — however many connections the
    threads hold — the second call blocks at the module lock, which is
    outermost; ACROSS PROCESSES it blocks at the lease, which is what the
    database carries and Python cannot. Either way it proceeds only once
    the first act's arming is COMMITTED, its guard read (a fresh READ
    COMMITTED snapshot) sees it, and it refuses by name. CLOSED on both
    axes, not narrowed — and it took both, which is what the first
    writing of this paragraph got wrong. Two DIFFERENT corrections hash
    to different keys and never contend at the lease (they do serialise
    at the module lock, which is that lock's named ceiling, not a
    correctness claim).
    **WHAT IT DOES NOT CLOSE, SAID PLAINLY:** nothing structural stands
    under either. A process FORKED mid-act would inherit the parent's
    session lease (one backend, granted re-entrantly) and a fresh copy of
    the module lock, so it is excluded by neither — nothing in this repo
    constructs that, and a psycopg connection does not survive a fork
    intact, so it is named rather than guarded. The symmetric axis is
    closed rather than named: there is no ASYNC caller to interleave
    inside the act, because the act is synchronous Python and `packages/`
    holds no `async def` or `await` at all (measured; its concurrency is
    `threading`, and `web/`'s async code is TypeScript that never calls
    this function). The two older escapes stand as they were: the lease
    is a convention among callers OF THIS FUNCTION, and
    `notices.correction_event_id` carries no unique index while the row
    stays MUTABLE AT REST, so a bare UPDATE clearing that column still
    re-opens the double and erases the tie-back (C1b's seams bullet now
    names the column for exactly this reason). Schema teeth are a future
    migration's, and 0087's own header carries the same disclosure.
    **AND ONE ESCAPE THAT USED TO STAND HERE IS NOW CLOSED:** a caller
    handing this act a connection that is inside a transaction — the
    psycopg3 default among them — made both locks decorative, because the
    act's every row stayed invisible and the double-arm guard read a
    world where the confession had not happened. That is refused at the
    door now (the top of the module lock below), with a witness per leg.

    **THE THREE REFUSALS THAT USED TO SEAL AN ORPHAN NOW LAND ABOVE
    C1a's SEAL, AND THAT IS THE WHOLE POINT OF WHERE THEY SIT (the C1c
    door's P2a).** This heading used to say EVERY refusal on this path,
    and that over-claimed. Everything below C1b's door still refuses
    BELOW the seal by construction — `record_approval`'s own freeze
    read, C1b's pre-commit freeze RE-CHECK, C1b's wrong-snapshot bind
    guard, and this act's own expiry CAS (unreachable today, and below
    the seal for the same reason) — because their whole job is to catch
    what changed AFTER C1a, which cannot be done before C1a. They orphan
    honestly, and C1b's terminal-refusal bullet says what that orphan is.
    What moved up here are the three that had no such reason. C1b carries the
    urgency floor and the freeze reading, but C1b is reached only after
    `mint_correction_audience` has written the one irreversible row in
    this system — so three refusals that read as safe were leaving ORPHAN
    SNAPSHOTS in an INSERT-only table every time they fired. The floor is
    re-read here as a plain argument before any read at all; the freeze is
    read as the FIRST thing this function does against the database,
    because *"the freeze rides the ACT"* (C1b cure-3's own law) and this
    path's act begins here, not at C1b. The duplicated readings are the
    same constants and the same helper — defense in depth on one law, not
    two laws.

    **THE EXPIRY IS THE CALLER'S AND HAS NO DEFAULT — MEASURED, NOT
    CHOSEN.** §5.6's triad is *owner · approval · expiry/next-update*
    (ARCHITECTURE.md:530, E5.1) and `0006`'s `expiry_in_flight` CHECK
    (`state <> 'notice_active' OR expiry IS NOT NULL`) makes the third leg
    binding at exactly the state where people are reached. C1b seats owner
    and approval. Before C1c supplied an expiry, a confession could reach
    `notice_active` on the sender's seven-day fallback. That ordinary
    fallback still awaits ratification under fork D6. Canon was searched
    for a confession window and
    names none: ARCHITECTURE's confession chapters (635-641, 1024-1061) and
    W13-1 rule the never-held DELIVERY and never a duration; D-046's
    `correction.reach_expired` clock is the RETENTION of reach-refs, a
    different clock. **So this takes the expiry as a required argument and
    invents nothing** — the D6 lesson, one function over. The ruled default
    for a confession's next-update is the founder's; until he rules it, the
    act that knows the incident states it. It is written while the notice
    is `approved` and BEFORE the outbox item exists, so no dispatch can
    ever beat it to the column, and both writes share one transaction: an
    armed confession with an unchosen expiry cannot exist.

    **A CONFESSION DOES NOT RIDE PAST A SUPPRESSION. THE FOUNDER RULED
    FORK #3 ON 2026-08-12 (THE FRONTIER COUNCIL, R1): NO OVERRIDE.**
    His words: *"a harm_correction NEVER transmits through a STOP/revoked
    consent. The suppressed endpoint's obligation opens a restore-reach
    task and a NAMED HUMAN carries the apology by hand. The machine binds
    its own power where it feels most righteous."* `send.py`'s
    `emergency_override` now reads `not harm_correction and
    (safety_adjacent or urgency in ('urgent','critical'))`, so a
    confession to a member's `opted_out` contact belief or a live
    `channel_suppressions` STOP (Q-37's endpoint opt-out, 0081) is
    withheld, recorded `opted_out`, and handed to the last-inch queue.
    **THE PARAGRAPH THAT STOOD HERE DESCRIBED THE OPPOSITE, AND SAYING SO
    IS THE POINT (corrections are never silent rewrites).** It read: *"A
    confession is composed `safety_adjacent=True` at the `urgent` floor …
    so a confession RIDES PAST both"* — and it was right about the
    machine. That was the defect: the class rode a SIBLING FLAG into a
    band nobody had granted it, which made "every confession overrides
    every STOP" the DEFAULT behaviour rather than a corner, on the one
    message this system promises hardest. It was measured, not feared —
    `test_confession.py::test_the_reach_tally_…` asserted `reached`
    against a live suppression and carried the sentence *"if this flips,
    the founder ruled the consent fork"*. It flipped because he ruled.
    **Q-38 IS UNTOUCHED AND STILL THE LAW FOR EVERY OTHER CLASS.** Ruled
    2026-08-08 (`WIRE_GATE_CHECKLIST.md:160-165`; and `fix_plan.md`, the
    block opening *"Q-38 RATIFIED AS BUILT"* — cited by its words because
    `fix_plan.md` grows by PREPEND, so a raw line number into it rots on
    the very next entry): *"CONFIRMED AS BUILT — safety_adjacent /
    urgent / critical OVERRIDE a consent opt-out; routine / elevated
    HONOR it"*. Five classes, re-affirmed as SETTLED LAW by R7 the same
    day. An ordinary urgent evacuation still reaches a member who opted
    out of routine texts (`test_consent_carveout`), because they live in
    the building. An apology is not an evacuation, and the person it is
    owed to said stop.
    **WHAT THE CONFESSION STILL OUTRANKS: THE COMFORT FEATURES.**
    `plan_channels` is a different computation and is unchanged — a
    harm_correction is still NEVER quiet-hours-held and NEVER staggered
    (ARCHITECTURE.md:635-641, *"the confession outranks the comfort
    feature, always"*). What R1 separated is the two overrides that were
    never one act: a quiet hour is OUR convenience to set aside; a STOP
    is the member's own affirmative word, and it is theirs.
    **AND THE REVOCATION IS REVERSIBLE, WHICH AN EARLIER CITATION HERE
    GOT WRONG.** It cited `0054` for irreversibility: `0054`/`0055`
    govern the revocation of a member's DECLARED DEPENDENCIES, a
    different act on a different table, made permanent by design because
    undoing it would put a person back into an audience they removed
    themselves from. The endpoint opt-out here is `0081`'s, where STOP and
    START are supersessions of one another — reversible by the member's
    own next word, which is exactly how a harmed person who wants the
    apology can still receive it. `confession_reach` reports what
    actually happened per person either way.

    **WHAT THIS DOES NOT DO.** It does not send (no adapter, no seam —
    `run_send` is the one worker, driven off the rail this arms). It does
    not fold; the caller's sequencer folds, and an unfolded correction is
    refused above rather than read out of staging. And it does not resolve
    C1a's F2 seam: a confession for harm discovered on a §5.9-terminal card
    still fails loud inside `seal_assessment`, which is the honest posture
    until the founder rules how a confession reaches a closed card.
    **(U11g: canon's own route now exists — `correction.py::
    reopen_for_correction` moves the card to `reopened_for_correction`,
    which is not terminal, and the confession then rides its frozen
    audience-of-record; the terminal card itself still fails loud here.)**
    **(U11h: it now fails loud above C1a, at the off-span read, which names
    that route.)**

    **ONE RESIDUAL, NAMED.** If the expiry write or the arming fails after
    C1b has committed, the confession is left APPROVED, unexpired and
    UNARMED — stranded, never flown, because nothing can dispatch a notice
    with no outbox item. That is C1b's own terminal-refusal retry door: the
    path forward is a fresh C1a mint and another C1b, which strands nothing
    (the fence anchors a confession by identity, not recency).

    **THAT PREMISE WAS BROKEN BY THE HEARTBEAT AND IS TRUE AGAIN SINCE
    ARC-ε.** *"Nothing can dispatch a notice with no outbox item"* stopped
    being a fact the day `worker.py::_arm_approved` existed: it armed every
    `approved` notice carrying no rail item, which is precisely the shape
    this paragraph describes. The ARC-ε door drove the consequence twice —
    the orphan flew on a 7-day expiry nobody chose (the fence only refuses a
    NON-NULL expiry that has passed), and beside a lawful retry it put TWO
    texts on the harmed person's phone past a live STOP. The worker now
    carries `AND NOT n.harm_correction`, so this sentence is a fact again
    and a confession is armed by THIS ACT ALONE.

    If arming fails after approval commits, `notice.approved` still carries
    the selected window. The notice's applied expiry stays NULL and the
    notice has no dispatch item.
    """
    return _run_under_confession_lease(
        conn, tenant_id=tenant_id, card_id=card_id,
        correction_event_id=correction_event_id, expiry=expiry,
        authorizer=authorizer, urgency=urgency,
        runner=_authorize_under_the_lease)


def _canonical_uuid(value) -> str:
    """Canonical lowercase hyphenated UUID string, falling back to str(value)
    for non-UUID values (mirrors `tenancy._canonical`, plus whitespace
    stripping to match PostgreSQL's `uuid_in`)."""
    text = str(value).strip()
    try:
        return str(UUID(text))
    except (ValueError, AttributeError, TypeError):
        return str(value)


def _connection_mode_error(autocommit: bool, busy: bool) -> ValueError:
    return ValueError(
        "a confession needs an AUTOCOMMIT, IDLE connection "
        f"(autocommit={autocommit}, idle={not busy}): the "
        "lease below is SESSION-scoped and this act spans several "
        "transactions, so on a connection already inside one the "
        "unlock still fires while every row the act wrote is "
        "uncommitted — the lease then excludes NOBODY and the "
        "double-arm guard, which can only read committed rows, "
        "goes blind: a second caller passes it and seals a SECOND "
        "irreversible impact_snapshot for one correction (measured, "
        "the round-3 door). This act manages its own transactions "
        "(C1a's seal, C1b's, and the expiry+arming); what it needs "
        "from the caller is a connection that is not already in "
        "one"
    )


def _run_under_confession_lease(conn, *, tenant_id: str, card_id: str,
                                correction_event_id: str, expiry: datetime,
                                authorizer: Mapping[str, str],
                                urgency: str, runner):
    # Validate the instant before the audience can be sealed. Comparing an
    # aware datetime can succeed even if converting it to UTC would overflow.
    # Check the offset first because astimezone treats a naive value as local.
    try:
        expiry_utc = expiry.astimezone(timezone.utc) if expiry.utcoffset() is not None else None
    except (OverflowError, TypeError, ValueError):
        expiry_utc = None
    if expiry_utc is None or expiry_utc <= datetime.now(timezone.utc):
        raise ValueError(
            f"the confession's expiry {expiry!r} is not a future moment "
            "with a timezone: §5.6's triad has a live notice carry its "
            "expiry/next-update, and a notice that is over before it is "
            "sent — or one whose expiry depends on which machine reads it "
            "— is a false record of when this guidance stops standing")
    if urgency not in URGENCY_FLOOR:
        # **HOISTED FROM C1b, WHICH ON THIS PATH IS TOO LATE (the C1c
        # door's P2a).** C1b refuses a below-floor class before its own
        # transaction opens — but C1b is reached only after C1a has
        # SEALED, so a `routine` confession refused here-and-now used to
        # leave a permanent audience in an INSERT-only table that no human
        # will ever approve. Refused as a plain argument, before any read
        # at all. C1b's own check stays exactly where it is: two guards
        # reading ONE constant is defense in depth, not two laws.
        raise ValueError(
            f"urgency {urgency!r} is below the harm_correction safety "
            f"FLOOR {URGENCY_FLOOR}: canon (ARCHITECTURE.md:636-641) has a "
            f"correction of guidance that harmed a person urgency-classed "
            f"at issuance WITH A SAFETY FLOOR, and the class is the "
            f"notice's own permanent record of how grave this was. "
            f"Refused before the audience is sealed, because the seal is "
            f"the one write this system cannot take back")

    # ── THE LEASE: ONE CONFESSION AT A TIME PER SEALED CORRECTION ──
    # Taken AFTER the two cheap argument refusals above (they read
    # nothing, so a bad argument never queues behind anybody) and BEFORE
    # the first read that feeds a decision — the freeze reading that
    # opens `_authorize_under_the_lease`.
    #
    # **SESSION-SCOPED, NOT TRANSACTION-SCOPED, AND THAT IS THE WHOLE
    # POINT.** This act spans MULTIPLE TRANSACTIONS on one connection —
    # the guard read, C1a's seal, C1b's compose+approve transaction, and
    # the expiry+arming transaction. `pg_advisory_xact_lock` would be
    # released at C1b's first COMMIT and leave the arming unprotected,
    # which is the half-cure that looks like a cure. A session lock
    # lives on the CONNECTION: released in the `finally` below, and — if
    # the client dies mid-act — evaporating when the connection closes,
    # so a crash cannot strand every later confession of this
    # correction.
    #
    # **THE KEY IS THE CORRECTION, SO NOTHING ELSE CONTENDS.** Two
    # different `correction.issued` events hash to different keys and
    # never wait on each other; only a second confession OF THE SAME
    # NAMING blocks. `hashtextextended` (64-bit) is `pipeline.py`'s
    # idiom rather than `damper.py`'s `hashtext` (32-bit) — the key
    # space is shared repo-wide, and 64 bits make a cross-key collision
    # vanishing rather than merely unlikely.
    #
    # **THE CONNECTION-MODE PRECONDITION IS ENFORCED AT THE DOOR BELOW,
    # SO THE OLD RESIDUAL HERE IS CLOSED BY CONSTRUCTION.** It described a
    # leaked lease on a non-autocommit connection; the round-3 door
    # measured something worse and the guard now refuses both shapes
    # before anything is taken (see it, and its measurement, at the top of
    # the lock below). The first two writings of this residual described a
    # reachable world; the door closed it.
    #
    # ponytail: this WAITS (`pg_advisory_lock`), it does not TRY. A
    # waiter has no bound of its own, and that is deliberate — TRY would
    # refuse a lawful retry that merely raced, which is the harmed
    # person's apology denied by a second silence. A caller that cannot
    # wait bounds it from OUTSIDE with `SET lock_timeout`, which turns
    # the wait into a loud refusal (that is exactly how the witness
    # drives it); a timeout chosen in here would be a policy no ruling
    # covers.
    # Check non-autocommit BEFORE touching conn.cursor() or acquiring any lock:
    # `conn.autocommit` is a connection-mode property (never transiently flipped
    # by a sibling thread), and running `SELECT spine.current_tenant()` on a
    # non-autocommit connection would implicitly open an idle-in-transaction.
    if not conn.autocommit:
        busy = conn.info.transaction_status != pq.TransactionStatus.IDLE
        raise _connection_mode_error(conn.autocommit, busy)

    # Enforce session tenant authority BEFORE acquiring the process-global
    # mutex or any PostgreSQL advisory lock (#2516): an unauthorized or
    # cross-tenant session must never contend on `_ONE_CONFESSION_AT_A_TIME` or
    # acquire another tenant's `pg_advisory_lock`.
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)

    key = (
        f"confession:{_canonical_uuid(tenant_id)}:"
        f"{_canonical_uuid(correction_event_id)}"
    )
    # **THE PYTHON LOCK IS OUTERMOST AND THE PG LEASE IS INNER, AND THE
    # ORDER IS THE WHOLE OF WHY THIS CANNOT DEADLOCK.** Taken this way
    # round, no thread ever waits for the module lock while holding the
    # lease, so no in-process cycle can form; and a thread waiting AT the
    # lease holds only this process's module lock, which no other process
    # is ever waiting for. Reversed, two threads on two connections
    # deadlock outright — one holds the lease and wants the lock, the
    # other holds the lock and wants the lease. The module lock is
    # released by this `with` on every exit, which is AFTER the pg unlock
    # in the `finally` below (and after a failed acquire, so a lease this
    # call never got cannot strand every later confession in the process).
    with _ONE_CONFESSION_AT_A_TIME:
        # **AN AUTOCOMMIT, IDLE CONNECTION IS A PRECONDITION, AND THE
        # ROUND-3 DOOR MADE IT WITNESSABLE.** The earlier writing named
        # this and declined to guard it ("no production caller yet"); the
        # door then measured what a `psycopg.connect(DSN)` caller — the
        # psycopg3 DEFAULT — actually gets, and it is not a leaked lease.
        # The act RUNS TO COMPLETION and RETURNS a notice id while every
        # row it wrote sits in one never-committed transaction; the
        # `finally`'s unlock fires anyway, because the lease is
        # SESSION-scoped and this act spans transactions, so **0 advisory
        # locks are held while the act is still invisible and the lease
        # excludes NOBODY.** A second caller then passes the double-arm
        # guard — a bare SELECT cannot see uncommitted rows — and seals a
        # SECOND irreversible `impact_snapshot` for one correction before
        # blocking on `audiences_pkey` against the first act's uncommitted
        # row (forever, unless it bounded itself with `lock_timeout`). And
        # if that first transaction rolls back, the confession the caller
        # was told it had evaporates entirely.
        # **BOTH LEGS, because neither implies the other** — the lesson
        # `_card_lease` paid for one package over, whose check and message
        # shape this mirrors: a caller-held transaction on an AUTOCOMMIT
        # connection makes the act's writes exactly as invisible (its
        # `conn.transaction()` blocks become savepoints inside the
        # caller's), and a non-autocommit connection is not caught by an
        # IDLE test alone.
        # **INSIDE THE MODULE LOCK, NOT ABOVE IT, AND THAT IS MEASURED
        # TOO — the obvious placement was the wrong one.** `conn.info` is
        # a live reading of a connection another thread may be
        # mid-statement on: sampled at the top of this function, the
        # second of two threads sharing one connection read ACTIVE in 6 of
        # 6 runs, and with the check actually placed up there
        # `test_TWO_THREADS_on_ONE_connection_confess_ONCE` goes RED 5 of
        # 5 — the loser refused for the SHAPE (`idle=False`) instead of
        # being told, by name, that this correction has already been
        # confessed. Under the lock the connection is quiescent and the
        # reading means what it says. ponytail: the cost is that a
        # bad-mode caller waits behind one in-process confession before
        # being refused — one act deep, NOT time-bounded (the act's own
        # lease WAITS, so the act ahead has no clock of its own), on a
        # path that runs when a named human has sealed a correction.
        busy = conn.info.transaction_status != pq.TransactionStatus.IDLE
        if not conn.autocommit or busy:
            raise _connection_mode_error(conn.autocommit, busy)
        with conn.cursor() as cur:
            cur.execute("SELECT pg_advisory_lock(hashtextextended(%s, 0))",
                        (key,))
        try:
            result = runner(
                conn, tenant_id=tenant_id, card_id=card_id,
                correction_event_id=correction_event_id, expiry=expiry_utc,
                authorizer=authorizer, urgency=urgency)
        finally:
            # The release is READ, never fired-and-forgotten: `false` means
            # this session did not hold what it just took. It is CHECKED
            # after the `finally` block rather than inside it, so a real
            # failure in the act propagates as itself instead of being
            # masked by a complaint about the lease. The shapes MEASURED
            # SO FAR that make this UNLOCK itself raise over the real
            # failure — a list no count closes, because the class is
            # "anything that can fail one more statement" (a cancellation
            # or timeout would join it; 'two shapes' was the same
            # counting word 'the one shape' and 'ever' were): a poisoned
            # implicit transaction (`InFailedSqlTransaction` — reachable
            # through the refused connection mode, closed at the door
            # above, AND 2/17 of the round-5 door's lifted-lock runs
            # reached it on an AUTOCOMMIT connection via sibling-thread
            # interleaving, the callers-of-this-function convention's
            # own residual); and a connection that DIED mid-act
            # (`OperationalError`, the round-4 door's measurement), which
            # no door can refuse in advance. The death is mild by
            # construction: the masking error IS the death, so the
            # `__context__` chain hides no different failure. A death
            # AFTER a completed act is the inverse and also mild: the
            # caller gets an opaque error while the confession IS armed
            # and will fly — a retry meets the double-arm refusal by
            # name.
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT pg_advisory_unlock(hashtextextended(%s, 0))",
                    (key,))
                released = cur.fetchone()[0]
    if not released:
        notice_id = (result.notice_id
                     if isinstance(result, AuthorizedConfession) else result)
        raise RuntimeError(
            f"the confession's lease on correction {correction_event_id!r} "
            f"was not held at release: notice {notice_id!r} IS composed, "
            "approved, expiry-seated and ARMED — this raises AFTER the act "
            "and never instead of it. What failed is the mutual exclusion, "
            "so a concurrent second confession of this correction may have "
            "run unserialised and must be checked for")
    return result


def _authorize_under_the_lease(conn, *, tenant_id: str, card_id: str,
                               correction_event_id: str, expiry: datetime,
                               authorizer: Mapping[str, str],
                               urgency: str) -> str:
    """C1c's act, everything the lease above protects. Returns the
    confession's notice_id."""
    return _authorize_under_the_lease_record(
        conn, tenant_id=tenant_id, card_id=card_id,
        correction_event_id=correction_event_id, expiry=expiry,
        authorizer=authorizer, urgency=urgency).notice_id


def _authorize_under_the_lease_record(conn, *, tenant_id: str, card_id: str,
                                      correction_event_id: str, expiry: datetime,
                                      authorizer: Mapping[str, str],
                                      urgency: str) -> AuthorizedConfession:
    """C1c's act, everything the lease above protects. Returns the
    confession's notice_id.

    **THE CALLER HOLDS THE LEASE — this function does not take it, and
    nothing else may call it.** Split out only because Python scopes a
    `finally` with a block: keeping the act in `authorize_confession_send`
    would have re-indented every line of it and buried the cure in a
    whitespace diff. It is the same shape `pipeline.py` uses one package
    over (`run_pipeline` takes `_card_lease`, `_run_pass` does the work).
    **IT WAS NOT A PURE MOVE, AND THE COMMIT THAT MADE IT SAID THE ACT
    MOVED "VERBATIM" (the close-out re-door's P3).** Measured: the two
    cheap argument refusals stayed above the lease on purpose, and
    everything from the freeze read down arrived here UNCHANGED EXCEPT
    the double-arm refusal, which grew by seventeen lines in that same
    commit — the P5 repair that makes the message name every prior
    notice. Nothing else in the act was touched by the split.
    Called directly, the double-arm guard below is a bare read again and
    two concurrent callers can both pass it.
    """
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        # **THE GRAVEST SWITCH IS READ BEFORE THE ONE IRREVERSIBLE WRITE
        # (the C1c door's P2a).** `record_approval` and C1b both refuse a
        # single-signature confession under an active freeze — and both
        # sit BELOW C1a here, so a live freeze used to be discovered only
        # after this act had sealed a permanent audience. C1b cure-3's law
        # was that the freeze rides the ACT rather than a function, and on
        # this path the act begins at this line. Same helper, same two
        # switches, one reading.
        _refuse_under_freeze(cur, tenant_id, composed=False)
        cur.execute(
            "SELECT literal, actor_type, actor_ref, payload, card_id "
            "FROM spine.events WHERE tenant_id = %s AND event_id = %s",
            (tenant_id, correction_event_id))
        row = cur.fetchone()
    if row is None:
        raise ValueError(
            f"no sealed event {correction_event_id!r} in this tenant: a "
            "confession is driven by a correction a named human SEALED, so "
            "an event that is not in the chain — including one still "
            "staged and unfolded — names nothing this act may confess to")
    literal, actor_type, actor_ref, payload, event_card = row
    if literal != "correction.issued":
        raise ValueError(
            f"event {correction_event_id!r} is a {literal!r}, not a "
            "'correction.issued': a confession is driven by the act that "
            "NAMED the harm, and no other event carries a harmed set to be "
            "owed to")
    if str(event_card) != str(card_id):
        # **THIS REFUSAL IS ATTRIBUTION, NOT PROTECTION — AND ITS
        # MUTATION NOW GOES RED, WHICH IS A CORRECTION TO THE SENTENCE
        # THAT USED TO SIT HERE.** That sentence said a mutation replacing
        # this with `if False:` "leaves the suite GREEN", measured when
        # the witness only asked that something refused. It is no longer
        # true: the witness was tightened to assert BOTH card ids in the
        # message, and only this guard can produce that sentence — so the
        # mutation is caught (door-measured). What has not changed is WHY
        # the guard is worth having, because the OUTCOME is still
        # unprotected: `issue_correction` puts the corrected EVENT and the
        # `corrects_notice_id` on the correction's own card, so a caller
        # naming a different card always misses C1a's `n.card_id = %s`
        # and is refused one function down either way. What this buys is
        # the SENTENCE: the disagreement is between the caller and the
        # record about which incident this is, and the downstream refusal
        # blames the corrected notice for it.
        raise ValueError(
            f"correction {correction_event_id!r} was sealed on card "
            f"{str(event_card)!r}, not {str(card_id)!r}: the caller and the "
            "record disagree about which incident this is, and a confession "
            "sealed against the wrong card would borrow the wrong "
            "guidance's release")
    if actor_type != "human":
        raise ValueError(
            f"correction {correction_event_id!r} was sealed by "
            f"{actor_type!r} {actor_ref!r}: a confession may only ever name "
            "the people a NAMED HUMAN named, and a machine-authored "
            "correction is exactly the row this boundary exists to refuse")
    raw_harmed = payload.get("harmed_recipients")
    if not isinstance(raw_harmed, list):
        raise ValueError(
            f"correction {correction_event_id!r} carries a non-list "
            f"harmed_recipients value ({type(raw_harmed).__name__}): a "
            "confession requires an explicit JSON list of named harmed people")
    if not raw_harmed:
        raise ValueError(
            f"correction {correction_event_id!r} names no harmed people: it "
            "is a lawful correction of the record and it is not a "
            "confession — there is nobody this act is owed to")
    if not all(isinstance(h, str) and is_visible_single_line(h)
               for h in raw_harmed):
        raise ValueError(
            f"correction {correction_event_id!r} carries an invalid "
            "harmed_recipients entry (blank, whitespace-only, invisible, "
            "multiline, control, or non-string): a confession must name every "
            "harmed person explicitly rather than silently dropping entries")
    harmed = list(raw_harmed)
    corrected_notice_id = payload.get("corrects_notice_id")
    if not corrected_notice_id:
        raise ValueError(
            f"correction {correction_event_id!r} names no corrects_notice_id: "
            "a confession is sealed against the EXACT guidance that harmed "
            "(C1a's covenant), and a correction that never says which notice "
            "harmed anyone gives it nothing to be sealed against")
    reason = payload.get("reason")
    if not has_visible_character(reason):
        # **A TYPED REFUSAL WHERE THERE WAS AN UNTYPED CRASH (the C1c
        # door's P2a).** This used to be `payload["reason"]` at the C1b
        # call below — a `KeyError` a caller's `except ValueError` does not
        # catch, raised AFTER C1a's seal, out of the one boundary whose
        # entire contract is a NAMED refusal. `issue_correction` refuses a
        # blank reason, so this shape arrives only from a doctored staging
        # row — which is exactly the row a boundary exists to meet.
        raise ValueError(
            f"correction {correction_event_id!r} carries no reason: C1b's "
            "approval is not a second ceremony, so the recorded reason must "
            "be the human's OWN WORDS from the naming — and a correction "
            "with none gives this act nothing to sign under")

    with conn.cursor() as cur:
        # ── THE DOUBLE-ARM GUARD (0087), ABOVE THE IRREVERSIBLE SEAL ──
        # **ONE SEALED CORRECTION IS CONFESSED ONCE.** A door ran this
        # function twice on one `correction.issued` and the harmed person
        # was TEXTED TWICE, past a live STOP both times, with nothing
        # refusing at zero concurrency. The key is the column: a notice on
        # this card already carrying this correction AND already armed on
        # §5.7's rail — or already moved out of `approved`, which on this
        # path means something dispatched it — is a delivery that already
        # happened, and a second arming would double-text the person we
        # harmed.
        # **A RECALL IS NOT A DELIVERY (corrected 2026-11-09, door 7332's
        # B2).** "Moved out of `approved`, which on this path means
        # something dispatched it" was false of one edge: a recall by a
        # named human before the confession flew (`withdraw_approved`, in
        # `lifecycle.py`) moves it to `withdrawn`. That act refuses a
        # notice holding any delivery row, the rail item it leaves cannot
        # fly it (`send.py::run_send` moves only an `approved` notice to
        # `dispatching`), and its approval is superseded, so nobody was
        # told and `correction_holds` never reads it as a confession that
        # ended. Counted here, it walled the correction: the same
        # correction could not be confessed again, a new one could not lift
        # its `awaiting_confession`, and the card could not return. So a
        # `withdrawn` prior is not counted, and every other prior counts
        # exactly as before: armed, or out of `approved` into `dispatching`,
        # `notice_active` or an honest end.
        # `approved` + no rail item is the OTHER case and it must NOT
        # refuse: that is the strand this function's own residual
        # describes (the arming failed after C1b committed). The orphan
        # stays honest — unarmed, never flown, its `confession_reach`
        # reading `no_delivery_record` forever — and this act supersedes
        # it by doing what it could not.
        #
        # **THAT "NEVER FLOWN" IS LOAD-BEARING FOR THIS GUARD'S SAFETY, AND
        # ARC-ε IS WHAT PUT IT BACK.** Letting the retry through is only
        # safe while the orphan cannot fly on its own: for the window when
        # `worker.py::_arm_approved` armed every unarmed `approved` notice,
        # this deliberate non-refusal became the second half of a
        # DOUBLE-TEXT — the orphan flown by the machine, the retry flown by
        # the human, both to the same harmed person, past a live STOP. The
        # door drove exactly that, twice. The worker's
        # `AND NOT n.harm_correction` is what makes the sentence above true,
        # so if that predicate is ever removed, THIS non-refusal is the
        # thing it breaks.
        cur.execute(
            "SELECT n.notice_id, n.state, EXISTS ("
            "  SELECT 1 FROM spine.outbox o "
            "  WHERE o.tenant_id = n.tenant_id "
            "    AND o.side_effect_type = 'notice.dispatch' "
            "    AND o.payload_ref->>'notice_id' = n.notice_id::text) "
            "FROM spine.notices n "
            "WHERE n.tenant_id = %s AND n.card_id = %s "
            "  AND n.correction_event_id = %s "
            "ORDER BY n.notice_id",
            (tenant_id, card_id, correction_event_id))
        # ORDER BY so the refusal below reads the same way twice — it is
        # the sentence a human acts on, and a set whose order changes per
        # run is a sentence nobody can diff.
        prior = [(str(n), state, armed) for n, state, armed in cur.fetchall()]
    confessed = [(n, s) for n, s, armed in prior
                 if s != "withdrawn" and (armed or s != "approved")]
    if confessed:
        # **THE MESSAGE NAMES EVERY PRIOR NOTICE, NOT JUST THE ONES IT
        # KEYED ON (the close-out door's P5).** It used to list only
        # `confessed` while claiming to say what had already happened to
        # this correction — so in the two-prior case (a stranded orphan
        # AND a flown confession) it named the flown one and left the
        # orphan invisible. A person reading a refusal about the gravest
        # act in this system was being shown a partial world and told it
        # was the world.
        raise ValueError(
            f"correction {correction_event_id!r} — the naming that says we "
            f"harmed people over notice {str(corrected_notice_id)!r} — has "
            f"ALREADY been confessed by notice(s) "
            f"{[f'{n} ({s})' for n, s in confessed]}: one sealed correction "
            "is confessed ONCE. A second arming would send the people we "
            "harmed the same apology twice — past their own STOP, because a "
            "confession carries the emergency carve-out — and would leave "
            "'did we tell that person?' with two tallies and no record. If "
            "the harmed set or the words were wrong, that is a NEW "
            "correction a named human seals, not a second flight of this "
            f"one. EVERY notice on this card carrying this correction: "
            f"{[f'{n} (state={s}, armed={a})' for n, s, a in prior]} — the "
            "unarmed `approved` ones are stranded attempts that never flew "
            "and are NOT what refuses this act; they are listed because a "
            "refusal that hid them would be a partial account of the one "
            "record that has to be whole")

    # ── OFF THE LIVE SPAN, ABOVE THE SEAL (U11h, door 4471 A1) ──
    # C1b's refusal lands after C1a has minted: one orphan snapshot and one
    # staged `impact.assessed` per refused attempt. This unlocked read
    # refuses first; C1b's locked read stays the belt for a card that moves
    # in between (that one orphans honestly, like every refusal below the
    # seal).
    with conn.cursor() as cur:
        cur.execute("SELECT base, protect FROM spine.cards "
                    "WHERE tenant_id = %s AND card_id = %s",
                    (tenant_id, card_id))
        _refuse_off_span(card_id, *(cur.fetchone() or (None, None)))

    # C1a — the harmed people, sealed against the corrected notice's own
    # signed release. C1b — the correction's human signs their own words.
    snapshot_id = mint_correction_audience(
        conn, tenant_id=tenant_id, card_id=card_id,
        corrected_notice_id=corrected_notice_id, harmed_recipients=harmed)
    notice_id = compose_and_approve_confession(
        conn, tenant_id=tenant_id, card_id=card_id,
        confession_snapshot_id=snapshot_id, approver_ref=actor_ref,
        # **THE REASON IS THE HUMAN'S OWN, VERBATIM.** C1b's approval is
        # not a second ceremony, so the recorded reason must not be a
        # machine's paraphrase of one: these are the words the person wrote
        # when they named the harm, and `approvals` is INSERT-only.
        reason=reason, urgency=urgency,
        # NA-1 — the seat that posted this and the window it chose, sealed
        # in C1b's approval; the SAME `expiry` is seated below.
        authorizer=authorizer, expiry=expiry,
        # 0087 — the notice records WHICH correction it confesses, so the
        # guard above can be asked the question at all and the tally can
        # READ the tie-back instead of deriving one.
        correction_event_id=correction_event_id)

    with conn.transaction():
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            # THE THIRD TRIAD LEG, seated while the notice is `approved`
            # and before any authorization exists to dispatch it. `expiry
            # IS NULL` makes this a CAS rather than an overwrite: this act
            # seats an expiry, it never revises one somebody else chose.
            # RETURNING approval_id holds the row lock on spine.notices so
            # no concurrent withdraw can clear approval_id before we read
            # back the recorded approver and authorizer inside this same
            # committing transaction.
            cur.execute(
                "UPDATE spine.notices SET expiry = %s "
                "WHERE tenant_id = %s AND notice_id = %s "
                "AND state = 'approved' AND expiry IS NULL "
                "RETURNING approval_id",
                (expiry, tenant_id, notice_id))
            updated = cur.fetchone()
            if updated is None or cur.rowcount != 1:
                # **THIS REFUSAL IS EFFECTIVELY UNREACHABLE, AND SAYING SO
                # IS THE DISCIPLINE** (`_bound_snapshot_id`'s caller and
                # the card guard below both carry it). `notice_id` was
                # composed, approved and committed by C1b two statements
                # up, in this same act: nothing else knows it exists yet,
                # nothing writes its `expiry` (C1b leaves it NULL by
                # construction), and no dispatch can move it out of
                # `approved` because dispatch is driven off an outbox item
                # the NEXT statement is what creates. So no path in this
                # repo reaches this line. It stays a CAS rather than a
                # bare UPDATE for what it makes IMPOSSIBLE rather than
                # what it catches: this act may only ever SEAT an expiry,
                # never revise one somebody else chose, and the refusal is
                # the shape that stays correct the day a second writer
                # exists.
                raise ValueError(
                    f"the confession's notice {notice_id!r} did not accept "
                    "an explicit expiry (it moved out of 'approved', or "
                    "already carries one): refusing to arm a send whose "
                    "next-update is not the one this act chose")
            approval_id = updated[0]
            if approval_id is None:
                raise RuntimeError(
                    f"confession {notice_id!r} was approved with no recorded "
                    f"approval_id before arming")
            # Read the recorded approver and authorizer inside the committing
            # transaction (never in a post-commit autocommit read that races
            # concurrent withdraw). Exclude quarantined staging rows and break
            # any tie deterministically.
            cur.execute(
                "SELECT a.approver_ref, s.payload->'authorized_by'->>'handle' "
                "FROM spine.approvals a "
                "JOIN spine.event_staging s ON s.tenant_id = a.tenant_id "
                "  AND s.card_id = a.card_id AND s.literal = 'notice.approved' "
                "  AND s.payload->>'notice_id' = %s "
                "  AND s.payload->>'approval_id' = a.approval_id::text "
                "WHERE a.tenant_id = %s AND a.approval_id = %s "
                "  AND NOT EXISTS ("
                "    SELECT 1 FROM spine.staging_quarantine q "
                "    WHERE q.tenant_id = s.tenant_id "
                "      AND q.staging_row->>'staging_id' = s.staging_id::text"
                "  ) "
                "ORDER BY s.created_at ASC, s.staging_seq ASC "
                "LIMIT 1",
                (str(notice_id), tenant_id, approval_id))
            recorded = cur.fetchone()
            if (recorded is None
                    or not has_visible_character(recorded[0])
                    or not has_visible_character(recorded[1])):
                raise RuntimeError(
                    f"confession {notice_id!r} was approved with no recorded "
                    f"authorizer in its notice.approved")
            approved_by, authorized_by = recorded
            # §5.7'S RAIL, AND THE REASON IT IS IN THIS TRANSACTION: an
            # armed confession carrying an expiry nobody chose is exactly
            # what the leg above exists to prevent, so the two land
            # together or not at all.
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "payload_ref) VALUES (%s,'notice.dispatch',%s)",
                (tenant_id, json.dumps({"notice_id": str(notice_id)})))
    return AuthorizedConfession(
        notice_id=str(notice_id),
        approved_by=approved_by,
        authorized_by=authorized_by,
    )


#: Per-channel delivery states that mean the wire ACCEPTED this person's
#: message. **"reached" IS THE WIRE'S WORD, NEVER THE PERSON'S** — §5.6a's
#: honesty ceiling makes `confirmed_read` unreachable for sms/email at all,
#: and `gateway_accepted` says the far side of the channel took the bytes
#: (a carrier on SMS; the RECIPIENT's own mail server, MX 250, on email —
#: our ESP merely accepting is `dispatched`, one rung lower, and PENDING
#: below). A tally that read these as "they know" would be the exact
#: upgrade the ceiling forbids.
_REACHED = frozenset({"gateway_accepted", "carrier_delivered",
                      "confirmed_read"})
#: States still in motion: something may yet reach this person.
_PENDING = frozenset({"queued", "sending", "dispatched"})


def confession_reach(conn, *, tenant_id: str, notice_id: str) -> dict:
    """THE REACH TALLY — what actually happened, per harmed person, derived
    from the sealed record alone.

    Returns `{notice_id, correction_event_id, harmed, unsigned_deliveries}`,
    where the last two are `{member_ref: {outcome, channels: {channel:
    state}}}` and `outcome` is one of `reached` · `pending` · `unknown` ·
    `failed` · `suppressed` · `no_delivery_record`.

    **THIS IS D-034'S PROVABLE "WE TOLD THAT PERSON".** The Vision's
    promise — *"we tell that person first, in plain words, before we
    explain ourselves to anyone else"* — is only a promise until someone
    can ask, per name, whether it happened. So every row here comes from a
    store that cannot be quietly edited to say otherwise: the harmed set
    from the approval's own sealed `impact_snapshot` (INSERT-only under an
    ENABLE ALWAYS trigger), the outcomes from
    `spine.delivery_projections` — never deleted, never truncated, and
    movable only along the lawful edges 0070/0077 hold in the schema.
    Nothing here is remembered by this process or re-derived from a rule,
    and since 0087 that includes the correction tie, which is READ off the
    notice rather than computed at all.

    **THE HARMED SET IS THE SPINE, NOT THE DELIVERY ROWS.** A tally built
    from delivery rows alone would report an EMPTY confession as a
    complete one — nobody dispatched, nobody listed, nothing wrong on its
    face. The people come from what the human signed for; the delivery
    rows only say what happened to them, and a harmed person with no row
    at all reads `no_delivery_record` rather than vanishing.

    **AND `harmed` HOLDS ONLY WHAT THE HUMAN SIGNED — STRANGERS GET THEIR
    OWN KEY (the C1c door's P2c).** A delivery row for someone OUTSIDE the
    sealed set is a reach nobody signed for. It used to land under
    `harmed`, which made the covenant key answer for one more person than
    the signature under it — the one dictionary whose whole job is *"the
    people a named human said we harmed"*, quietly widened by a row on a
    mutable-by-INSERT table. It is now counted under `unsigned_deliveries`:
    never hidden, never filed as harmed.

    **`reached` IS THE WIRE'S WORD, AND EACH CHANNEL SPEAKS ITS OWN.** It
    means the far side of that channel accepted this person's message —
    never that they read it, which §5.6a's ceiling makes unprovable on
    sms and email by construction. **THE SENTENCE HERE USED TO SAY "a
    carrier accepted", WHICH IS THE SMS FACT WEARING BOTH CHANNELS'
    CLOTHES.** Email has no carrier: its accept is the RECIPIENT MX's
    SMTP 250 (`gateway_accepted`), and our own ESP taking the message is
    one rung lower — `dispatched`, which reads `pending` below, because
    the mail server that matters has not answered yet and may still
    bounce. That distinction is load-bearing on exactly this surface:
    D-034 asks *"did we tell that person?"*, and while the worker
    recorded an ESP receipt at the MX rung, this tally answered YES on
    our own vendor's word.

    **THE TIE BACK TO THE CORRECTION IS READ, NOT DERIVED (0087).** It
    used to be derived from the one fact both rows commit to — the harmed
    set — and a door measured what that costs: TWO corrections naming the
    same residents (a first naming, then a second once more was
    understood) made the derivation ambiguous, so it reported `None` at
    exactly the moment there was most to answer for. `0002`'s closed
    vocabulary is still closed and no new literal was invented; the fact
    is provenance rather than an act, so it rides a COLUMN the wiring
    writes (`notices.correction_event_id`).
    **THE DERIVATION IS GONE RATHER THAN KEPT AS A FALLBACK, AND THE
    MEASUREMENT SAYS WHY.** There are no pre-0087 rows to fall back FOR:
    every database in this repo is built from migration zero on each run
    (`tests/db_util.py`, `db/apply_harness.py`; 0086's header records the
    same T0 condition). What CAN carry a NULL is a confession composed
    straight through C1b, which no sealed correction drove — and for
    exactly that notice the derivation would have been a guess about which
    act it belongs to, however unique its answer looked. `None` there is
    the honest reading, not a degraded one.

    Refuses a notice that is not a confession: an ordinary notice has
    recipients and no HARMED, and a tally that answered for one would
    invent a confession that never happened.

    **WHICH OUTCOMES ARE WITNESSED, SAID PLAINLY.** `reached`, `pending`,
    `suppressed` and `no_delivery_record` are driven by `test_confession`.
    ~~`failed` and the `outcome_ambiguous` half of `unknown` are ratified
    delivery states carried through this mapping unchanged and exercised
    by no witness yet — a reader should take them as a translation of the
    schema's vocabulary, not as behaviour anything has proven here.~~
    *(Corrected 2026-11-04: `test_confession_told_first`'s W1 drives both,
    on the real send path.)* The
    OTHER half of `unknown` — a state this mapping does not know — is
    unreachable today by construction (0070's CHECK admits nine states and
    all nine are mapped) and exists for the day a migration adds a tenth.
    """
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute("SELECT harm_correction, correction_event_id "
                    "FROM spine.notices "
                    "WHERE tenant_id = %s AND notice_id = %s",
                    (tenant_id, notice_id))
        row = cur.fetchone()
        if row is None:
            raise ValueError(f"no notice {notice_id!r} in this tenant")
        harm_correction, correction_event_id = row
        if not harm_correction:
            raise ValueError(
                f"notice {notice_id!r} is not a harm_correction: it has "
                "recipients, not HARMED people, and a reach tally over it "
                "would report a confession that was never made")
        snapshot_id = _bound_snapshot_id(cur, tenant_id, notice_id)
        if snapshot_id is None:
            raise ValueError(
                f"confession {notice_id!r} carries no approval: there is no "
                "sealed harmed set to tally, because no human has signed one")
        cur.execute("SELECT inclusion_traces FROM spine.impact_snapshots "
                    "WHERE tenant_id = %s AND snapshot_id = %s",
                    (tenant_id, snapshot_id))
        traces = cur.fetchone()[0]
        # THE SHIELD WALK — the sealed traces carry references and no
        # person, so the harmed names are resolved back through the guarded
        # mirror. This is `send.py`'s own join, deliberately NOT extracted
        # from it: the worker's version splits the SIGNED set from the LIVE
        # one to score withdrawals, and this read wants the signed set
        # alone — who the human confessed to, whatever happened after.
        refs = sorted({r for t in traces for r in t.get("reason_refs", ())})
        cur.execute(
            "SELECT DISTINCT member_ref FROM spine.memberships "
            "WHERE tenant_id = %s AND membership_id = ANY(%s::uuid[]) "
            "UNION "
            "SELECT DISTINCT member_ref FROM spine.declared_dependencies "
            "WHERE tenant_id = %s AND dep_id = ANY(%s::uuid[])",
            (tenant_id, refs, tenant_id, refs))
        harmed_refs = {m for (m,) in cur.fetchall()}
        cur.execute(
            "SELECT recipient_ref, channel, state FROM "
            "spine.delivery_projections WHERE tenant_id = %s AND "
            "notice_id = %s ORDER BY recipient_ref, channel",
            (tenant_id, notice_id))
        rows = cur.fetchall()

    signed: dict[str, dict[str, str]] = {m: {} for m in harmed_refs}
    # A delivery row for someone outside the sealed set is a reach nobody
    # signed for. It is COUNTED — hiding it would be the wrong way round —
    # but never under `harmed`, which holds exactly what a human signed.
    unsigned: dict[str, dict[str, str]] = {}
    for member_ref, channel, state in rows:
        where = signed if member_ref in harmed_refs else unsigned
        where.setdefault(member_ref, {})[channel] = state
    return {"notice_id": str(notice_id),
            "correction_event_id": (str(correction_event_id)
                                    if correction_event_id else None),
            "harmed": {m: _outcome_of(c) for m, c in signed.items()},
            "unsigned_deliveries": {m: _outcome_of(c)
                                    for m, c in unsigned.items()}}


def confession_told_first(conn, *, tenant_id: str, notice_id: str) -> dict:
    """HR-2's record — is every person this confession's sealed harmed set
    names TOLD FIRST? ~~Rulings 194 and 216~~ The settlement's row `PR-194`
    and ruling 216 (corrected 2026-11-04); ARCHITECTURE.md:1157-1172.

    Returns `{"told_first": bool, "holding": {reason: people}}`, the
    reasons sorted, `told_first` true exactly when `holding` is empty. A
    person is told first when `confession_reach` reads them `reached` (the
    wire's word: gateway-accepted or better; email's `dispatched` at our
    own ESP is NOT reached), or when one of their last-inch tasks on
    this notice carries `resolved_at`, which 0095 ties to a resolver that
    is never blank. One closed task suffices (~~after a close the sweep
    opens a fresh task for that person, so demanding all of them would
    hold forever~~ *corrected 2026-11-04: since 2026-09-28 the sweep opens
    none after a close, `open_restore_reach_tasks`, so a person has one task
    beside the historical duplicates that function names, and the bar stands
    for those*). A recorded attempt alone never releases.

    Everyone else is counted under exactly one reason:
      * `last_inch_open`   a task is open for them and none is resolved;
      * `no_last_inch`     no delivery row at all, or every row withdrawn
                           by their own revoked declaration (~~ruling 100's
                           open question: held, nothing decided~~ corrected
                           2026-11-04: ruling 100 is the delegation boundary;
                           the authority is ruling 183 and the settlement's
                           row at `exchange/SETTLEMENT-2026-10-01.md:141`,
                           whose first half is not built: held, no task);
      * `never_sent`       a leg withdrawn unsent at the confession's end and
                           no task yet. Since 2026-11-04 the next sweep tasks
                           a person whose resend that withdrew, or whose other
                           leg closed; a person with no send attempt on any
                           leg and no suppression that survives stays held
                           here, no task, the same ruling's remainder;
      * `unreached`        ~~a channel still live and no task yet~~ corrected
                           2026-11-04: not reached, nothing withdrawn, no task
                           yet. A leg in motion, a window still running, or a
                           closed channel the next sweep tasks;
      * `reach_unreadable` (people 0) FAIL CLOSED: no such notice, not a
                           confession, no approval, no snapshot, or an
                           empty harmed set — an empty confession is never
                           a complete one.

    Derived on read ~~from the INSERT-only stores~~ *(corrected 2026-11-04:
    only the snapshot is INSERT-only; `confession_reach` says what the
    delivery rows may do, and a named resolve updates the task)* (`confession_
    reach`'s discipline), never remembered by a process. Counts only: no member
    ref, name or endpoint leaves this function. One law: the card's return
    (`correction.py::correction_holds`) is its production caller, and
    through it the terminal organ and the console's holds read."""
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
    try:
        harmed = confession_reach(conn, tenant_id=tenant_id,
                                  notice_id=notice_id)["harmed"]
    except ValueError:  # no notice, no approval, no snapshot: nothing signed
        harmed = {}
    if not harmed:
        return {"told_first": False, "holding": {"reach_unreadable": 0}}
    # #483: on a confession whose dispatch expired, reach recorded only
    # after its end is a fact and tells nobody first (`restore_reach.py`,
    # `_REACH_PROVEN`): that person stays held until reached or walked.
    late = reached_only_after_end(conn, tenant_id=tenant_id,
                                  notice_id=notice_id)
    unreached = sorted(m for m, v in harmed.items()
                       if v["outcome"] != "reached" or m in late)
    if not unreached:
        return {"told_first": True, "holding": {}}
    with conn.cursor() as cur:
        cur.execute(
            "SELECT member_ref, bool_or(resolved_at IS NOT NULL) "
            "FROM spine.restore_reach_tasks WHERE tenant_id = %s "
            "AND notice_id = %s AND member_ref = ANY(%s) GROUP BY member_ref",
            (tenant_id, notice_id, unreached))
        walked = dict(cur.fetchall())
        # per person: withdrawn unsent at the end (`never_sent`), or every
        # row withdrawn by their own revoked declaration (`no_last_inch`) —
        # ~~the two shapes `derive_unreached` never tasks~~ (corrected
        # 2026-11-04: it tasks the first when a resend seal or another closed
        # leg stands beside the withdrawal, and then `walked` answers above)
        cur.execute(
            "SELECT recipient_ref, "
            "  bool_or(state = 'endpoint_suppressed' AND detail LIKE ANY(%s)), "
            "  bool_and(state = 'endpoint_suppressed' AND detail = ANY(%s)) "
            "FROM spine.delivery_projections WHERE tenant_id = %s "
            "AND notice_id = %s AND recipient_ref = ANY(%s) "
            "GROUP BY recipient_ref",
            ([f"%{mark}%" for mark in _ENDING_MARKS],
             list(_OBLIGATION_ENDED), tenant_id, notice_id, unreached))
        rows = {m: (unsent, revoked) for m, unsent, revoked in cur.fetchall()}
    counts: dict[str, int] = {}
    for member in unreached:
        if walked.get(member):
            continue  # a named human resolved their last inch: the terminal
        if member in walked:
            reason = "last_inch_open"
        elif member not in rows:
            reason = "no_last_inch"  # no delivery row: nothing will task them
        elif rows[member][0]:
            reason = "never_sent"
        elif rows[member][1]:
            reason = "no_last_inch"  # their own revoked declaration
        else:
            # ~~a channel still live: the clock is running~~ corrected
            # 2026-11-04: a leg in motion, a window running, or a closed
            # channel the next sweep tasks
            reason = "unreached"
        counts[reason] = counts.get(reason, 0) + 1
    return {"told_first": not counts, "holding": dict(sorted(counts.items()))}


def _outcome_of(per_channel: dict[str, str]) -> dict:
    """One person's channels → their single outcome, worst-news-last: any
    channel that reached wins, then anything still in motion, then the
    honest unknowns, then failure, then suppression."""
    states = set(per_channel.values())
    if states & _REACHED:
        outcome = "reached"
    elif states & _PENDING:
        outcome = "pending"
    elif "outcome_ambiguous" in states:
        # The transport died mid-call: this person may or may not have
        # been told, and the record says UNKNOWN rather than choosing.
        outcome = "unknown"
    elif "failed" in states:
        outcome = "failed"
    elif "endpoint_suppressed" in states:
        # **NAMED, NOT A CATCH-ALL (the C1c door's P3c).** This branch used
        # to be `elif states:` — anything left over read as "suppressed",
        # so the day a migration widens 0070's state CHECK, a brand-new
        # state nobody has mapped would report as a member's own STOP being
        # honoured. That is the most reassuring possible reading of a fact
        # nothing knows.
        outcome = "suppressed"
    elif states:
        # A state this mapping does not know. Unreachable today (all nine
        # of 0070's ratified states are named above) and deliberately kept:
        # `unknown` is the only honest word for a record we cannot read.
        outcome = "unknown"
    else:
        outcome = "no_delivery_record"
    return {"outcome": outcome, "channels": per_channel}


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


_PRE_GUIDING_PROTECT = frozenset({
    Protect.NONE.value,
    Protect.IMPACT_ASSESSING.value,
    Protect.IMPACT_ESTIMATED.value,
})


def _refuse_off_span(card_id: str, base: str | None,
                     protect: str | None) -> None:
    """Refuse a confession on a card off the live span — the ONE predicate
    and sentence both sites read (U11h, door 4471 A1/A2; #2860): C1c above
    C1a's irreversible mint, so the refusal seals nothing, and C1b under the
    card lock, as the belt. Off the span is:
      - an `active` card whose protect track has not yet reached `guiding`
        (`none`, `impact_assessing`, `impact_estimated`): statespec enables
        `audience_added` only on `(active, guiding | protect_complete)`, so
        falling through to a manual slot-0 insert would leave `protect`
        uncompletable (`complete_protect` requires `guiding`) and collide
        with `assess_and_draft()`'s slot 0 (#2860); or
      - neither `active` nor `reopened_for_correction`, with the track
        complete (U11g) or on a §5.9 terminal whatever its track (A2 — door
        4471's P6 approved a confession and seated an owed slot on
        `(closed_not_campus, guiding)`, I5 broken)."""
    if base == Base.ACTIVE.value and protect in _PRE_GUIDING_PROTECT:
        raise ValueError(
            f"card {card_id!r} is {base!r} with its protect track at "
            f"{protect!r}: a confession seats a newly owed audience only "
            "once an active card's protect track is 'guiding' or "
            "'protect_complete' (statespec audience_added). Seating a slot "
            "before 'guiding' would leave the protect track uncompletable "
            "and collide with initial drafting. Nothing was written — no "
            "slot, no seal, no approval")
    if (base not in (Base.ACTIVE.value, Base.REOPENED_FOR_CORRECTION.value)
            and (protect == Protect.PROTECT_COMPLETE.value
                 or base in {b.value for b in TERMINALS})):
        raise ValueError(
            f"card {card_id!r} is {base!r} with its protect track at "
            f"{protect!r}: a confession seats a newly owed audience only "
            "while the card is active, and off that span it would owe "
            "people a notice on a track that reads complete or on a §5.9 "
            "terminal. The route is reopen_for_correction (POST "
            "/cards/{id}/reopen; a merged card reopens through its "
            "survivor): a named human reopens the card and the confession "
            "rides its frozen audience-of-record. Nothing was written — no "
            "slot, no seal, no approval")
