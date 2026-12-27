# The sequencer's first honest increment: fold staged rows into the sealed
# chain (0002). Per tenant, one transaction per batch: chain_state locked
# FOR UPDATE, seq assigned densely, canonical bytes STORED, row_hash =
# sha256(prev_hash ‖ canonical_bytes) — the same recomputation the shipped
# verifier will make (D-014).
#
# **THE FOLD IS DETERMINISTIC IN THE ORDER IT SEALS (0096, C2-1), and that
# is a property of the chain and not of this file's tidiness:** the order
# below assigns `seq`, `seq` is inside the canonical bytes, and the bytes
# are what the hash covers — so two folds of the same staged facts must
# produce the same chain or "the record cannot be quietly rewritten" is a
# claim about luck. See the ORDER BY's own note for what was measured.
#
# Canonicalization (D-081.5's declared gap): sorted-key minimal-separator
# JSON — full RFC 8785 number/string canonicalization hardens at the D-014
# verifier slice; the canonical bytes are stored, so later
# re-canonicalization is verifiable against these exact bytes.
import hashlib
import json
import math
import time
from collections import deque

from packages.spine.reasons import has_visible_character, require_canonical_uuid
from packages.spine.tenancy import assert_session_tenant
from packages.spine.work import Fault, whose_fault

ROUTING_SOURCE_LITERALS = ("route.resolved", "route.exception")


def _route_event_id(staging_id, literal, payload):
    # The staging UUID locates this exact row in the database after folding.
    # Exported claims point to the signed sequence, not this transport ID.
    if literal in ROUTING_SOURCE_LITERALS and payload.get("issue_class_run"):
        return staging_id
    return None
#: **LITERALS THAT EXIST TO RECORD A NAMED HUMAN'S ACT.** They REFUSE to fold
#: without one — quarantined like any other poison rather than silently
#: re-attributed to the machine (the F5 cure; the defect it closes, and the
#: driven output that proved it real, are recorded at the refusal site below).
#:
#: **DERIVED, NOT DECLARED — swept 2026-08-15 from every production
#: `INSERT INTO spine.event_staging` in `packages/spine/` (18 sites), classed
#: by what each writer actually supplies.** These eight are the literals whose
#: EVERY production writer supplies `_actor{type: 'human'}` and refuses a blank
#: ref upstream. §5.7's "payloads as specified at each literal's emission site"
#: is what makes the emission sites the declaration to read; there is no
#: per-literal actor law in the schema (`spine.event_literals` carries
#: `literal/namespace/added_version/note` and no actor column) or in the
#: statespec, so this set is derived from the code that seals, and
#: `test_human_act_actor.py` pins it with both teeth.
#:
#: **(Amended 2026-10-01, EM-1 — the founder's ruling 126: ONE member is
#: seated on a different ground.)** `redirect.contact_attempted` has three
#: writers — the member surface (`api/app.py::deflection_rendered`, an
#: explicit `system_job/member_web_surface`), the governed worker (0127's
#: `eh_contact_payload`, an explicit `system_job/emergency_handoff_worker`)
#: and, since EM-1, a named human (`triage/release.py::
#: record_contact_attempt`). Not every writer is human, but EVERY writer
#: DECLARES its actor, so an omitted one can only be this fold's own
#: invention — and "human omissions quarantine" is the governed contract's
#: own law (`exchange/GOVERNED_HANDOFF_CONTRACT_4650.md`, family 13).
#: Explicit machine declarations still fold faithfully (P-5, below). So
#: from this date the set reads: the literals this fold refuses without a
#: declared human.
#:
#: **THE FOUR MIXED LITERALS ARE DELIBERATELY ABSENT**, each a ratified act
#: that MAY lawfully be the machine's, so `system_job` is TRUE for them:
#: `notice.expired` (Q-35 — the sweeper enforces the human's own clock),
#: `route.resolved` (`manual_route` is a human's, `routing_success` the
#: graph's), `workorder.linked` (a human keys in a `push_failed` order; the
#: wire links the rest), `delivery.endpoint_suppressed` (it inherits the
#: notice-ending's actor, and `send.py`'s own is the sweep).
#:
#: **⚑ HIS, NOT MINE — two questions this set deliberately does not answer.**
#: (1) Whether a human-act literal may EVER carry a machine actor is a RULING,
#: not a derivation, and the evidence cuts against refusing it here:
#: `test_confession.py`'s sabotage leg (d) stages a `correction.issued` with an
#: explicit `system_job` actor and depends on it FOLDING, so the confession
#: boundary can refuse the row a compromised writer would stage — the chain
#: recording a producer's own machine-attribution FAITHFULLY is what lets a
#: later boundary see it. So this refuses the fold's own INVENTION (a missing
#: actor, or a human-typed actor with nobody in it), never a producer's
#: explicit declaration. (2) ~~`claim.ratified` and
#: `protect.obligation_discharged` is named as a human act by the statespec
#: and by ARCHITECTURE §5.7 ("actor = the ratifying named human") and has NO
#: PRODUCER anywhere — seating it here would assert law over a payload shape
#: nobody has specified. The pin's second tooth catches its writer the day
#: one is wired.~~ **THAT DAY CAME TWICE, and this is the second
#: (2026-08-30, THE LAST MILE).** `protect.obligation_discharged` now has a
#: producer — `packages/spine/protect.py::discharge_audience`, the first
#: writer of `spine.audiences.status` in this platform's history — and the
#: payload shape it seals is not this build's invention: ARCHITECTURE §5.9
#: states it field for field (`{audience_ref, reason, ratified_by}`), twice.
#: It is seated below for the reason its sibling was: unseated, this fold
#: would accept a discharge staged with NO human to attribute it to, and a
#: discharge is the act that ENDS a person's claim on being told. The one
#: reading the producer had to make — what `audience_ref` names when
#: `spine.audiences` carries no name — is disclosed in that module's header
#: and is ⚑ on the ratification sheet, not settled by this seating.
#:
#: **`claim.ratified` WAS THAT DAY (2026-08-27).** It was held out for one
#: stated reason — "a payload shape nobody has specified" — and THE
#: THIRTEENTH COUNCIL's ruling ② specified it: the claims, the ratifier and
#: the reason seal into the event's own payload, `_actor` a named human, no
#: projection row invented. `triage/ratify.py` is the writer, the pin's
#: second tooth caught it on its first run, and it is seated here rather
#: than classified by silence — because unseated means this fold would
#: accept an `operator_ratify` staged with NO human to attribute it to,
#: which is the F5 defect one literal over.
HUMAN_ACT_LITERALS = frozenset({
    # Missing attribution quarantines; an explicit machine fact remains recordable.
    "emergency_handoff.artifact_ratified", "emergency_handoff.artifact_revoked",
    "claim.ratified",          # triage/ratify.py — the operator's own verdict
    # triage/ratify.py (his supersession ruling 2026-08-29; 0123) — the
    # SECOND and later ratification of one card, which the widened
    # `operator_ratify` guard made lawful by making TRIAGED → TRIAGED a
    # self-loop no CAS can refuse. HUMAN for a graver reason than its
    # sibling: this act is the one that OVERWRITES an earlier named
    # human's verdict — including `safety_adjacent`, the Q-38 flag that
    # reaches a person in danger — so a supersession the chain cannot
    # attribute to a person is precisely the F5 defect at its worst.
    "claim.reratified",
    # triage/ratify.py — "this is not ours", and REFUSAL IS A VERDICT TOO.
    # Seated HUMAN rather than MIXED deliberately: `REFINEMENT` maps both
    # `early_not_campus` (operator-ratified, ARCHITECTURE §5.9) and
    # `late_not_campus` to this literal, and MIXED demands "the ruling that
    # makes the machine's half true" — no such ruling exists, and
    # `late_not_campus` has no producer at all. A disposition ENDS a
    # person's report; ending one with nobody's name on it is precisely the
    # harm the F5 cure exists to refuse. If a machine `late_not_campus` is
    # ever built, this fold refuses it LOUDLY, which is the right direction
    # for that surprise to break in.
    "report.dispositioned",
    "report.received",         # intake/intake.py — the REPORTER's own filing
    "quarantine.readmitted",   # intake/damper.py — 0102's named reversal
    # assign/store.py (R-2, 2026-08-28) — §5.4's two named-human acts,
    # sealed at last: the dispatcher's assignment and the assignee's own
    # acknowledgment. The fork's sentinel held this gap open since the
    # vocabulary was ratified.
    "assign.assigned",
    "assign.acknowledged",
    # assign/store.py (the 4AM council, 2026-08-29; 0122) — the assign
    # forks' two ratified words, BOTH human acts: `reassigned` is a
    # named human closing one person's assignment with a typed reason,
    # and `acknowledged_on_behalf` is the DISPATCHER's own act (its
    # actor is the dispatcher, never the absent assignee — the sheet's
    # never-dressed-as-their-statement law lives in the payload's
    # for/by split, and this fold refuses either word with no human).
    "assign.reassigned",
    "assign.acknowledged_on_behalf",
    # paging.py (the page lane, 2026-08-28) — the on-call's own answer.
    # HUMAN like assign.acknowledged: the acknowledgment ends a page's
    # clock, and ending one with nobody's name on it is the F5 defect.
    # (page.sent / page.stale_escalated stay system acts — the sweep's.)
    "page.acknowledged",
    # PG-2: the witnessed operator's record of a campus manual path.
    "page.manual_fallback_recorded",
    # triage/release.py (M5a, ruling ④) — the operator's acknowledgment
    # that the person reached the emergency channel; the act that
    # releases §5.8's hold. The machine's sibling literals
    # (deflection_sealed, contact_attempted) record what the SURFACE
    # did and stay in the default lane.
    # (2026-10-01, EM-1, ruling 126: `contact_attempted` leaves the
    # default lane — seated just below; `deflection_sealed` stays.)
    "redirect.handoff_confirmed",
    # triage/release.py (EM-1, 2026-10-01; the founder's ruling 126) — a
    # named human's own recorded attempt to reach a person who texted.
    # Seated on the amended ground above: its surface and worker writers
    # declare `system_job` explicitly and still fold as declared; an
    # attempt with NO declared actor, or a human-typed one naming nobody,
    # quarantines instead of sealing as the machine's.
    "redirect.contact_attempted",
    # protect.py (THE LAST MILE, 2026-08-30) — THE DISCHARGE LAW's seal: a
    # named human ruling that an audience is no longer owed a notice. HUMAN
    # for the gravest reason on this list: every other member ends a
    # PROCESS, and this one ends PEOPLE'S CLAIM ON BEING TOLD. An
    # unattributed discharge is a campus deciding, anonymously, that it
    # owed someone nothing.
    "protect.obligation_discharged",
    # ~~notify/confession.py (U11f, 2026-09-24) — §5.5's `impact.expanded
    # {by, reason}`, "a claim the operator ratifies": a named human's
    # naming of people owed a notice beyond the rules' set, sealed with the
    # confession slot it seats. Its first producer, and a human's alone.
    # "impact.expanded",~~ — UNSEATED 2026-09-24 (U11f-b; doors 4463 A4,
    # 4484 A2): the reopen rides the mint's `impact.assessed`, so the word
    # has no producer again and is held out as it was before U11f. It comes
    # back with whatever producer his ruling on the word brings.
    # notify/correction.py (U11g, 2026-09-24) — §5.9's reopen row, its first
    # producer: a named human reopening a closed card so the harm found
    # after it closed can be confessed. A human's alone — nothing reopens a
    # card on the machine's own account.
    "card.reopened",
    "notice.approved",         # notify/compose.py — the covenant's signature
    "notice.rejected",         # notify/lifecycle.py — the refusal
    "notice.withdrawn",        # notify/lifecycle.py — both withdrawals
    "notice.resolved",         # notify/lifecycle.py — a human ends it
    "correction.issued",       # notify/correction.py — the confession's root
    "restore_reach.resolved",  # notify/restore_reach.py — the last inch
    # record_requests.py (issue #528, 2026-11-25) — a shield seat's answer to
    # a person who asked what the campus holds or did about her, its pass to
    # the backup, and its bulk answer to a flood: card-less, and a named
    # seat's alone. An answer to her with nobody's name on it is the F5
    # defect at the one door that promises her a named human.
    "access.door_answered",
    # verification.py (ARC 4a, 2026-09-02) — §5.4's verification FLOOR: a
    # named operator attests that finished work holds, and the card's
    # resolve axis takes its LAST edge (work_done → verified_resolved).
    # Seated HUMAN on `claim.ratified`'s own precedent — until a machine
    # producer exists — and not MIXED: nothing at runtime reads the test's
    # MIXED set, THIS set is what binds, and the re-door drove an
    # `_actor`-less staging of either word folding as
    # `('…','system_job','unattributed')` while both were absent here —
    # the F5 shape, for the act that ends a card's work, whose only
    # producer is a human. D-058 does give each word a MACHINE half (a
    # ride-back default PROMOTES to a sample when the engine finds people
    # beyond the reporter; a sample is CONFIRMED on the completion floor)
    # — those are arcs 4b/4c, and the day they land they re-seat these
    # words with their producer and the evidence, exactly as
    # `notice.expired` moved under Q-35.
    # **DATED 2026-09-30 (the ride-back ask, U-RP; maker 4718): arc 4b's
    # per-ask half landed, and it re-seats nothing.** `ride_back.py` is a
    # SECOND producer of both words and both stay human: `class_selected`
    # is the named operator's approval of the ask (ruling 136), and
    # `confirmed` is the reporter's Yes by the ask's own link, sealed
    # `reporter-of:<report_id>` — a claim about the link, never about who
    # held it. The machine half D-058 names (a default PROMOTED to a
    # sample) is still unbuilt, so the reasoning above still binds.
    "verification.class_selected",
    "verification.confirmed",
    # ride_back.py (U-RP, 2026-09-30; the founder's rulings 134 and 135) —
    # a reporter's No by the ask's own link, sealed `reporter-of:
    # <report_id>`, the act that reopens the work. HUMAN for the reason its
    # sibling `confirmed` is: nothing may answer for a reporter, and a No
    # the chain could not attribute would be the machine speaking for them.
    "verification.negative",
    # appeal.py (ruling 252, 2026-10-11; maker 4976) — the appeal's two human
    # acts, sealed at last: the appellant's own `opened` (by the identity
    # the report door holds) and a witnessed seat's `answered`. HUMAN because
    # an appeal nobody asked is the machine contesting itself, and an answer
    # nobody gave is a verdict with no name on it. `appeal.routed` is the
    # machine's act and stays in the default lane.
    "appeal.opened",
    "appeal.answered",
    # appeal.py (2026-11-22, issue #651; decision #626) — ~~"`appeal.routed`
    # is the machine's act and stays in the default lane"~~: it is two-handed
    # now, seated here on `redirect.contact_attempted`'s ground. A seat that
    # TAKES an appeal over seals it in its own name with who held it before
    # and its reason (`take_over_appeal`); the machine's own route declares
    # `system_job/appeal.route` and still folds as declared (P-5). A take-over
    # staged with no name is refused here, never folded as the machine's.
    "appeal.routed",
    # access.py (E10.2, 2026-10-31): the console export's seal. Its one
    # writer stages the witnessed operator from `require_operator` and has
    # no machine half, so a seal with nobody in it quarantines rather than
    # sealing an export no person is accountable for.
    "access.export_generated",
    # notify/serious_event.py (Phase 3 [P1], ARCHITECTURE.md:1444, 1455):
    # serious-event mode transitions are two-handed like `appeal.routed` and
    # `redirect.contact_attempted`: a human's activation, renewal, or early
    # stand-down declares `{"type": "human", "ref": actor}`, and automatic TTL
    # expiry declares explicit `{"type": "system_job", "ref": "notify.serious_event"}`
    # (which still folds faithfully under P-5). Omitting `_actor` or passing a
    # blank/invisible human ref quarantines rather than attributing a human
    # serious-event transition to `system_job/unattributed`.
    "degrade.entered",
    "degrade.exited",
    # retention.py (issue #854): legal holds are a named authorized human's
    # act, and pause/resume carry explicit human or `worker.retention`
    # `system_job` declarations (`appeal.routed`'s two-handed ground: an
    # explicit machine declaration still folds faithfully; an omitted or
    # nameless actor quarantines).
    "retention.hold_placed",
    "retention.hold_lifted",
    "retention.clock_paused",
    "retention.clock_resumed",
    # dual_control.py (Phase 3 P0, 0157): two-human dual-control
    # lifecycle seals (`initiated`, `countersigned`, `refused`, `revoked`,
    # `consumed`). Seated here on `appeal.routed`/`redirect.contact_attempted`'s
    # ground: every writer declares its actor explicitly (human seat or explicit
    # `system_job` worker on consume, which still folds cleanly per P-5), so an
    # omitted or blank/ZWSP human `_actor` quarantines instead of sealing as an
    # unattributed machine act.
    "access.holder_registered",
    # 0127 SQL (`eh_episode_guard` / `eh_stage_capture`, #3408): two-handed
    # emergency handoff progress seals. Machine transitions explicitly declare
    # `{"type": "system_job", "ref": "emergency_handoff_worker"}` and still
    # fold faithfully per Founder Ruling P-5; `owner_claimed` and
    # `human_confirmed` declare a named human actor, so an omitted or
    # blank/ZWSP/invisible human `_actor` quarantines instead of sealing as
    # `system_job/unattributed`.
    "redirect.handoff_progress",
})


class _Refused(Exception):
    """A row this fold REFUSES, as opposed to one that throws on it.

    Its MESSAGE is the quarantine reason: a refused row is not malformed —
    it is a specific, nameable defect, and an operator reading the dead
    letter is owed the name rather than an exception class name.
    """


class _CanFold(Exception):
    """Raised to undo an event that folded behind passed-over ones."""


class FoldStopped(Exception):
    """The database, not the event, refused. What folded before it is
    committed; that event and all behind it stay staged, in order, for the
    next fold. `report` is what `fold_staging` returns when nothing stops."""

    def __init__(self, staging_id, exc: Exception, report: dict):
        super().__init__(f"the fold stopped at staged event {staging_id}: "
                         f"{type(exc).__name__}")
        self.report = report


#: Per campus: the staged event a broken release refused last, how many folds
#: in a row it did, and since when. A fact of this process: a restart counts
#: anew.
_STOPS: dict[str, tuple] = {}

#: At this many folds AND after this long the fold goes on without that event,
#: as it does past poison. One pass may fold more than once, and a release is
#: often whole again within minutes: the count alone would say nothing.
_GIVE_UP_AT = 3
_GIVE_UP_AFTER_S = 600


_INVISIBLE_ACTOR_FILLERS = frozenset({
    0x034F, 0x115F, 0x1160, 0x17B4, 0x17B5, 0x2800, 0x3164,
    0xFFA0, 0x13441, 0x13442, 0x16FE4, 0x1BC9D, 0x1D159,
})


def _has_visible_actor_ref(ref: object) -> bool:
    return type(ref) is str and any(
        has_visible_character(c) and ord(c) not in _INVISIBLE_ACTOR_FILLERS
        for c in ref
    )


def refused_actor(literal: str, declared: object) -> str | None:
    """Why no event is sealed with this `_actor`, or None. The fold's rule, and
    the reasons stand there; `worker.py::_ratified_claims` reads a word before
    the fold has seen it, and asks the same."""
    if literal in HUMAN_ACT_LITERALS and (
            not declared
            or (type(declared) is dict and declared.get("type") == "human"
                and not _has_visible_actor_ref(declared.get("ref")))):
        return f"human-act literal without its human: {literal}"
    if declared and (type(declared) is not dict
                     or set(declared) != {"type", "ref"}
                     or type(declared["type"]) is not str
                     or type(declared["ref"]) is not str):
        return f"_actor is not {{type, ref}}: {literal}"
    return None


#: Upper bound on container nesting depth inside an event envelope so exported
#: bundles (`export -> events -> event -> payload`, +2 containers over the
#: envelope) stay strictly within `MAX_DEPTH = 100` in both export verifiers.
_MAX_CANONICAL_DEPTH = 98


def _check_canonical_string(value: str) -> None:
    if "\x00" in value:
        raise ValueError("canonical envelope string contains NUL byte (\\u0000)")
    try:
        value.encode("utf-8", errors="strict")
    except UnicodeEncodeError:
        raise ValueError(
            "canonical envelope string contains lone UTF-16 surrogate"
        ) from None


def _validate_canonical_envelope(envelope: object) -> None:
    """Validate that `envelope` is a cycle-free exact-type JSON tree within
    `_MAX_CANONICAL_DEPTH` (O(V+E) with shared-DAG height memoization), with
    finite floats, exact `str` keys, and no NUL bytes or lone UTF-16
    surrogates so stored `canonical_bytes` always verify under both export
    verifiers (#3411)."""
    if type(envelope) is not dict:
        raise ValueError(
            f"canonical envelope must be an exact dict, got "
            f"{type(envelope).__name__}"
        )
    stack: list[tuple[object, int, bool]] = [(envelope, 1, False)]
    active: set[int] = set()
    height: dict[int, int] = {}
    while stack:
        v, depth, exiting = stack.pop()
        if exiting:
            vid = id(v)
            active.discard(vid)
            children = v.values() if type(v) is dict else v
            max_child = 0
            for c in children:
                if type(c) in (dict, list, tuple):
                    ch = height[id(c)]
                    if ch > max_child:
                        max_child = ch
            height[vid] = 1 + max_child
            continue
        vtype = type(v)
        if v is None or vtype is bool or vtype is int:
            continue
        if vtype is float:
            if not math.isfinite(v):
                raise ValueError(
                    f"canonical envelope contains non-finite float: {v!r}"
                )
            continue
        if vtype is str:
            _check_canonical_string(v)
            continue
        if vtype is dict or vtype is list or vtype is tuple:
            vid = id(v)
            if vid in active:
                raise ValueError("canonical envelope contains a reference cycle")
            if depth > _MAX_CANONICAL_DEPTH:
                raise ValueError(
                    f"canonical envelope exceeds maximum nesting depth "
                    f"({_MAX_CANONICAL_DEPTH})"
                )
            if vid in height:
                if depth + height[vid] - 1 > _MAX_CANONICAL_DEPTH:
                    raise ValueError(
                        f"canonical envelope exceeds maximum nesting depth "
                        f"({_MAX_CANONICAL_DEPTH})"
                    )
                continue
            active.add(vid)
            stack.append((v, depth, True))
            if vtype is dict:
                for k, val in v.items():
                    if type(k) is not str:
                        raise ValueError(
                            f"canonical envelope dict key must be exact str, "
                            f"got {type(k).__name__}"
                        )
                    _check_canonical_string(k)
                    stack.append((val, depth + 1, False))
            else:
                for item in v:
                    stack.append((item, depth + 1, False))
            continue
        raise ValueError(
            f"canonical envelope contains unsupported type {vtype.__name__}"
        )


def _canonical(envelope: dict) -> bytes:
    _validate_canonical_envelope(envelope)
    return json.dumps(
        envelope,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        allow_nan=False,
    ).encode("ascii")


def _require_texts(*values) -> None:
    """A number, true, false or a list where the comparison below reads text
    is a malformed event. Left to the server it reads "no such operator", as
    a release would whose schema does not fit, and that holds the chain."""
    for value in values:
        if value is not None and type(value) is not str:
            raise TypeError(f"expected text, got {type(value).__name__}")


def _resolve_verification_source(cur, tenant_id, card_id, literal, payload, seq):
    if literal == "verification.class_selected":
        source_id = payload.pop("_leaf_source_staging_id", None)
        if source_id is None:
            return
        _require_texts(source_id, payload["leaf"], payload["issue_class_run"])
        cur.execute(
            "SELECT seq FROM spine.events WHERE event_id = %s "
            "AND tenant_id = %s AND card_id = %s AND seq < %s "
            "AND literal = ANY(%s) AND actor_type = 'system_job' "
            "AND payload->>'issue_class' = %s AND payload->>'issue_class_run' = %s",
            (source_id, tenant_id, card_id, seq, list(ROUTING_SOURCE_LITERALS),
             payload["leaf"], payload["issue_class_run"]),
        )
        source = cur.fetchone()
        if source is None:
            raise _Refused("the selected routing event has not sealed")
        payload["leaf_seq"] = source[0]
    elif literal == "verification.confirmed":
        selection_id = payload.pop("_class_selection_staging_id", None)
        if selection_id is None:
            return
        _require_texts(selection_id, payload["class"], payload["leaf"])
        cur.execute(
            "SELECT 1 FROM spine.events WHERE event_id = %s "
            "AND tenant_id = %s AND card_id = %s AND seq < %s "
            "AND literal = 'verification.class_selected' "
            "AND payload->>'class' = %s AND payload->>'leaf' = %s",
            (selection_id, tenant_id, card_id, seq, payload["class"], payload["leaf"]),
        )
        if cur.fetchone() is None:
            raise _Refused("the verification class selection has not sealed")


#: EVENTS THAT NAME A CARD AND DO NOT HOLD IT: who looked at it, how one
#: message to one person fared, a page to the on-call from its sending to its
#: answer, a clock that rang, how long its record is kept. They come in the
#: number of its readers, its recipients and the clocks on it, or on every
#: card at once (a legal hold): a card would wait for the people who read
#: about it. A proof made while one waits lacks it; the fold that gets past it
#: seals it. No closing rests on one, with ONE exception, which `AWAITS_FOLD`
#: makes. EVERY OTHER LITERAL HOLDS ITS CARD, a new one too, until it is sorted
#: (`test_a_card_waits_for_its_whole_story.py`).
HOLDS_NO_CARD = (
    "access.audience_viewed", "access.export_generated", "access.member_view",
    "assign.stale_escalated", "delivery.endpoint_suppressed",
    "delivery.page_fetched", "delivery.release_refused",
    "delivery.resent_on_ambiguity", "delivery.state_changed",
    "notice.stale_escalated", "page.acknowledged", "page.delivery_attempted",
    "page.manual_fallback_recorded", "page.sent", "page.stale_escalated",
    "report.stale_escalated", "retention.clock_paused",
    "retention.clock_resumed", "retention.hold_lifted",
    "retention.hold_placed", "retention.shredded",
)


def awaits_fold(which: str) -> str:
    """HAS CARD `c` AN EVENT, OF THE LITERALS `which` COMPARES WITH, THAT IS
    STAGED AND NOT YET IN THE CHAIN: SQL over `spine.cards c`. The one
    spelling of that question."""
    return ("EXISTS (SELECT 1 FROM spine.event_staging w "
            "WHERE w.tenant_id = c.tenant_id AND w.card_id = c.card_id "
            f"AND w.folded = false AND w.literal {which})")


#: `awaits_fold` for a card's whole story. A STEP THAT DECIDES ON A CARD FROM
#: SEALED EVENTS ASKS IT FIRST and leaves such a card for the next pass: a fold
#: may stop (`FoldStopped`), and a person may act right after it, so the chain
#: can hold half of the card's story.
#: THE EXCEPTION: a card that was wrong to somebody is closed because that
#: person was REACHED (`notify/confession.py::confession_told_first`, on a
#: notice with `harm_correction`). What says so is a `delivery.state_changed`,
#: staged with the row that rule reads, so there it is part of the story.
#: The server answers it from what waits on the campus (0013's partial index
#: `event_staging_unfolded`) or from the card's own events, whichever it
#: reckons fewer; never from the campus's history.
AWAITS_FOLD = (
    "(" + awaits_fold("<> ALL (ARRAY[" + ", ".join(
        f"'{literal}'" for literal in HOLDS_NO_CARD) + "])")
    + " OR (" + awaits_fold("= 'delivery.state_changed'")
    + " AND EXISTS (SELECT 1 FROM spine.notices n "
    "WHERE n.tenant_id = c.tenant_id AND n.card_id = c.card_id "
    "AND n.harm_correction)))")


def cards_awaiting_fold(conn, *, tenant_id: str, card_ids) -> set[str]:
    """Which of these cards `AWAITS_FOLD` names. Asked under the card's lock,
    it sees every act that took that lock before."""
    if not card_ids:
        return set()
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT c.card_id::text FROM spine.cards c WHERE c.tenant_id = %s "
            "AND c.card_id = ANY(%s::uuid[]) AND " + AWAITS_FOLD,
            (tenant_id, list(card_ids)))
        return {c for (c,) in cur.fetchall()}


def _quarantine(conn, cur, tenant_id, staging_id, card_id, literal, payload,
                reason) -> None:
    with conn.transaction():
        cur.execute(
            "INSERT INTO spine.staging_quarantine "
            "(tenant_id, staging_row, reason) "
            "VALUES (%s, %s, %s)",
            (tenant_id, json.dumps({
                "staging_id": str(staging_id),
                "card_id": str(card_id) if card_id else None,
                "literal": literal, "payload": payload}),
             reason))
        cur.execute(
            "UPDATE spine.event_staging SET folded = true "
            "WHERE tenant_id = %s AND staging_id = %s",
            (tenant_id, staging_id))


def fold_staging(conn, *, tenant_id: str) -> dict:
    """Fold this tenant's staged rows; return {'sealed', 'quarantined'}.

    POISON ISOLATION (§5.7's B-19a cure, due once a second staging writer
    existed — the deflection seal made it so): an unfoldable row cannot
    stall the tenant's whole chain across all namespaces. Each row folds
    inside its own SAVEPOINT; a row that throws is rolled back, PRESERVED
    whole in `staging_quarantine`, marked folded so it blocks nothing, and
    COUNTED in the return — never silently dropped.

    **ONLY A ROW AT FAULT IS POISON** (`work.whose_fault`), because a
    quarantined event never enters the chain. At a time-out, a lock or a
    broken release the fold stops, keeps what it folded, leaves that event
    and all behind it staged in their order, and raises `FoldStopped`. On a
    dead connection the whole fold is undone. A release can be broken for ONE
    kind of event, and that must not hold the chain for good: after three
    folds in a row and ten minutes at the same event, the fold goes on past
    what is refused. As soon as an event behind can fold, that one is put
    back and what was passed over is tried once more, in its place: the cure
    may have landed during the look. Only what is refused again is
    quarantined. Where no event can fold, the release is broken for all,
    nothing is given up, and the next look past it comes ten minutes later.

    **AND ROWS ARE REFUSED RATHER THAN MERELY FOUND UNFOLDABLE:** a
    `HUMAN_ACT_LITERALS` member staged without a human, a row with invalid
    actor fields, and verification rows whose required predecessor did not
    seal use the same quarantine path with the reason recorded.

    **⚑ WHAT "PRESERVED FOR HUMAN RECONCILIATION" IS NOT, TODAY — HALF
    PAID, HALF OWED.** This docstring used to claim reconciliation, and
    the F5 door measured that no path existed. ~~`paged_at` stays NULL
    (no pager is wired to this process)~~ — **THE PAGER WIRE LANDED
    2026-08-28** (the page lane, `paging.py`, under his rulings): its
    quarantine arm reads this table directly, pages the on-call after
    hours, and writes 0002's reserved `paged_at` — the sweep reads the
    TABLE, not this fold's return count, which is now just a beat-log
    honesty. WHAT REMAINS OWED, UNCHANGED: the re-staging route. C4-3's
    dead-letter surface marks a fold-shaped row `readmittable=False` —
    correctly, since re-admitting a staged EVENT through intake would
    fabricate a report out of it — so a fold-quarantined row is
    PRESERVED and VISIBLE and paged, and a named human still has no act
    to perform ON it. Re-staging a refused human-act row with its actor
    supplied is a new authority (who may attribute an act after the
    fact, and on whose word) and that is a ruling, still his.
    """
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    folded = 0
    quarantined = 0
    stopped = None  # (staging_id, exc): the first refusal not the event's own
    giving_up = False
    passed_over = []  # tried again as soon as an event behind them can fold
    again = 0  # so many at the front of `rows` are on that second try
    with conn.transaction():
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "INSERT INTO spine.chain_state (tenant_id) VALUES (%s) "
                "ON CONFLICT (tenant_id) DO NOTHING", (tenant_id,))
            cur.execute(
                "SELECT head_seq, head_hash FROM spine.chain_state "
                "WHERE tenant_id = %s FOR UPDATE", (tenant_id,))
            chain_row = cur.fetchone()
            if chain_row is None:
                raise RuntimeError(
                    f"spine.chain_state row missing for tenant {tenant_id}"
                )
            head_seq, head_hash = chain_row
            if type(head_seq) is not int:
                raise ValueError(
                    f"corrupt chain_state: invalid head_seq type "
                    f"{type(head_seq).__name__}"
                )
            if head_seq < 0:
                raise ValueError(
                    f"corrupt chain_state: invalid head_seq {head_seq}"
                )
            prev_recorded_at = None
            if head_seq == 0:
                if head_hash is not None:
                    raise ValueError(
                        "corrupt chain_state: head_seq is 0 with non-NULL head_hash"
                    )
                prev = b""
            else:
                if head_hash is None:
                    raise ValueError(
                        f"corrupt chain_state: head_seq is {head_seq} with NULL head_hash"
                    )
                if type(head_hash) not in (bytes, bytearray, memoryview):
                    raise ValueError(
                        f"corrupt chain_state: invalid head_hash type "
                        f"{type(head_hash).__name__}"
                    )
                prev = bytes(head_hash)
                if len(prev) != 32:
                    raise ValueError(
                        f"corrupt chain_state: head_hash must be 32 bytes, "
                        f"got {len(prev)}"
                    )
                cur.execute(
                    "SELECT recorded_at, row_hash FROM spine.events "
                    "WHERE tenant_id = %s AND seq = %s",
                    (tenant_id, head_seq))
                prior_event = cur.fetchone()
                if prior_event is None:
                    raise ValueError(
                        f"corrupt chain_state: head_seq {head_seq} has no "
                        "matching row in spine.events"
                    )
                prev_recorded_at, prior_row_hash = prior_event
                if (type(prior_row_hash) not in (bytes, bytearray, memoryview)
                        or bytes(prior_row_hash) != prev):
                    raise ValueError(
                        f"corrupt chain_state: head_hash does not match "
                        f"spine.events.row_hash at seq {head_seq}"
                    )
            cur.execute(
                "SELECT seq FROM spine.events "
                "WHERE tenant_id = %s AND seq > %s "
                "ORDER BY seq ASC LIMIT 1",
                (tenant_id, head_seq))
            ahead_event = cur.fetchone()
            if ahead_event is not None:
                raise ValueError(
                    f"corrupt chain_state: spine.events already contains "
                    f"seq {ahead_event[0]} ahead of head_seq {head_seq}"
                )
            # **THE ORDER IS THE CHAIN (0096, founder ruling C2-1).** This
            # ORDER BY assigns `seq`, and `seq` is inside the canonical bytes
            # the row hashes — so it is not a display preference, it decides
            # what the record IS. `created_at` DEFAULTs to `now()` =
            # transaction start, so every event a producer stages in ONE
            # transaction ties to the microsecond, and the old tiebreak
            # (`staging_id`, a random uuid) resolved that tie BY COIN TOSS:
            # measured 27/200 folded in insertion order, flat across all six
            # permutations. `notify/send.py::run_send` has staged
            # `notice.dispatched` plus one `delivery.endpoint_suppressed` per
            # withheld leg in one transaction since it was written, so this
            # was live, not hypothetical.
            #
            # **AND IT IS NOT ONE PRODUCER — IT IS TWO, RECORDED HERE
            # 2026-08-21 (the re-door's WAVE-2 F-04).** 0096's header and its
            # column COMMENT both name `run_send` and only `run_send`, and so
            # did this comment; `notify/lifecycle.py::_end_notice` is a second
            # and always was. Inside ONE `conn.transaction()` it stages one
            # `delivery.endpoint_suppressed` per still-queued row AND THEN the
            # notice-ending literal (`notice.withdrawn` / `.resolved` /
            # `.expired` / `.rejected`) — the SAME defect in the REVERSE
            # ORDER to `run_send`'s, so any resolve or withdrawal that ended
            # even one held row was sealing a coin-tossed chain too. Both are
            # cured by the same `staging_seq`, which is why the cure needed no
            # widening; only the record did. 0096 is SHIPPED and a shipped
            # migration is never edited, so the second producer is named on the
            # code side, where the ORDER BY that answers for both lives.
            #
            # **AND IT IS NOT TWO EITHER — A THIRD, ON THE PATH EVERY
            # MEMBER'S REPORT WALKS (measured 2026-08-21, the order-tie
            # sweep).** `intake/damper.py::submit_report` opens ONE
            # `conn.transaction()` and, when the window leaves headroom,
            # runs the OPPORTUNISTIC DRAIN inside it: `_drain_locked` calls
            # `intake_report` once per queued row, and the arriving report
            # is admitted in the same block — so one arrival can stage
            # `_DRAIN_BATCH + 1` `report.received` rows under ONE clock.
            # Driven on this schema: fill the damper to its cap (20 on this
            # window), then ONE arrival — **4 `report.received` rows,
            # 1 distinct `created_at`**, reproduced twice on fresh databases.
            # (This first read "26 varied unverified submissions (8 admitted,
            # 18 queued)". That SPLIT is not re-derivable from a clean
            # database — a cold window admits 20 and queues 10, because
            # `damped` trips on `landed + queued >= cap`; 8/18 is reachable
            # only where the tenant already carried queued rows. The
            # load-bearing result reproduces exactly; the split did not, so
            # the split is retired rather than left for a later hand to fail
            # to reproduce. A door measured it.) Unlike
            # the two notify-side producers this one is the INTAKE path, so
            # the tie has been reachable on any campus that filled its
            # damper and then took another report. (The window was slid by
            # BACKDATING the seated reports two minutes rather than by
            # waiting — said here because it is the one step of that drive
            # which models time instead of spending it.)
            #
            # **AND THE PROBE THAT ALMOST HID IT, because a later hand will
            # reach for it too: `xmin` IS NOT "the transaction".** Those 4
            # rows carry 4 DIFFERENT `xmin` values, which reads as four
            # transactions and is not. PostgreSQL assigns a subtransaction
            # its own xid, and every one of these writers nests
            # (`_drain_locked`'s per-row block, then `intake_report`'s own,
            # inside `submit_report`'s) — so a SAVEPOINT moves `xmin` while
            # `now()` stays put. Control run beside the measurement: three
            # rows in one top-level transaction, two of them behind
            # savepoints, gave xmin 11549/11550/11551 and ONE `created_at`.
            # The clock is the honest probe for this tie; the xid is not.
            #
            # **AND THIS COUNT IS A FLOOR, NOT A TOTAL** — the same
            # sentence-shape that made "one" and then "two" wrong. It is
            # what has been DRIVEN, and any writer that stages twice inside
            # one transaction joins it whether or not anyone amends this
            # line.
            #
            # **AND ONE MORE 0096 SENTENCE NARROWED HERE FOR THE SAME REASON
            # (F-08).** Its header reads *"`ADD COLUMN` is DDL: PostgreSQL's
            # table rewrite does NOT fire row triggers, and
            # `spine.event_staging` carries none in any case."* The first
            # clause is right; the second is not exact. Measured on a scratch
            # apply of the whole corpus, 2026-08-21: `spine.event_staging`
            # carries FOUR triggers — `RI_FKey_check_ins`/`_upd` for each of
            # its two foreign keys — all INTERNAL, which is the true reason
            # they were safe, not absence. And the corpus does carry a DDL
            # EVENT trigger (`graph_ri_stays_always`, `ddl_command_end`),
            # which any `ADD COLUMN` fires by definition. The conclusion 0096
            # drew still holds; the ground it drew it from was thinner than
            # the sentence claimed, and "carries none" is the kind of claim
            # a later hand builds on.
            #
            # CLOCK FIRST, SEQUENCE SECOND — 0093's reasoning, and
            # deliberately not the reverse: sequence values are drawn before
            # COMMIT, so two SEPARATE transactions can commit in the opposite
            # order to the values they drew, and the meaningful order of two
            # different transactions is the clock. Within one transaction the
            # clock is a constant and the sequence is the whole answer.
            #
            # **ONLY WHAT IS DUE (#482, slice W) + MONOTONIC `recorded_at`
            # (#3196).** Due rows are still gated by `created_at <= now()` so a
            # row dated after this fold began waits for the next fold (keeping
            # 0127's `eh_predecessor_stage` / `eh_artifact_proof` and #482's
            # D1/D2/D3 invariants intact). Equal moments are due: a pass that
            # stages and folds in one transaction seals. Each sealed event
            # explicitly stamps `recorded_at = GREATEST(clock_timestamp(),
            # COALESCE(prev_recorded_at, '-infinity'::timestamptz),
            # staged_created_at)` so post-lock waits on `chain_state FOR UPDATE`
            # and wall-clock step-backs can never violate `staged.created_at <=
            # recorded_at` or invert `seq`-ordered `recorded_at`.
            cur.execute(
                "SELECT staging_id, card_id, literal, payload, created_at "
                "FROM spine.event_staging WHERE tenant_id = %s "
                "AND folded = false AND created_at <= now() "
                "ORDER BY created_at, staging_seq",
                (tenant_id,))
            rows = deque(cur.fetchall())
            while rows:
                row = rows.popleft()
                staging_id, card_id, literal, payload, staged_created_at = row
                second_try, again = again > 0, max(again - 1, 0)
                try:
                    with conn.transaction():  # savepoint per row
                        # NEVER mutate the staged payload (door F4): a
                        # savepoint rolls back the DATABASE, not this
                        # dict, so popping here would strip the actor
                        # from the quarantined copy of a row a human
                        # then has to reconcile.
                        # **THE DEFAULT'S TWO HALVES — the F5 cure, BUILT
                        # 2026-08-15 (raised by the C5-7 door 2026-08-14 and
                        # docketed on this line until now).** A staged row
                        # with no `_actor` is DEFAULTED to `system_job` /
                        # `unattributed`. For a MACHINE's own act that is the
                        # right and honest answer, and it survives untouched
                        # below. For a literal that exists to record A NAMED
                        # HUMAN'S act it meant the MACHINE COULD INHERIT THAT
                        # ACT BY OMISSION — drop the `_actor` key at the
                        # producer and the chain still folded, reading
                        # `system_job` where a person is accountable, with
                        # nothing anywhere going red.
                        #
                        # **THAT WAS DRIVEN, NOT REASONED.** The docket's own
                        # sentence, run against the tree before this line
                        # existed: a `quarantine.readmitted` staged without
                        # `_actor` returned `{'sealed': 1, 'quarantined': 0}`
                        # and sealed `('quarantine.readmitted', 'system_job',
                        # 'unattributed')`. `test_console_quarantine.py::
                        # test_the_REVERSAL_SEALS_…` caught it for that ONE
                        # literal by asserting `actor_type == 'human'`;
                        # nothing structural forced the class.
                        #
                        # So the fold now REFUSES to invent a human. The row
                        # is quarantined by the same poison path as any other
                        # unfoldable row — PRESERVED whole, marked folded so
                        # it stalls nothing, COUNTED — and the reason NAMES
                        # the defect rather than an exception class, because
                        # this row is not malformed and an operator must not
                        # be sent hunting for a bug in the payload.
                        declared = payload.get("_actor")
                        actor = declared or {
                            "type": "system_job", "ref": "unattributed"}
                        # **WHAT IS REFUSED IS THIS FOLD'S OWN INVENTION,
                        # NOT A PRODUCER'S DECLARATION — AND THAT LINE IS
                        # NOW THE LAW, not a pin awaiting a ruling.**
                        #
                        # Founder ruling **P-5**, `A40-PROMPT-RAT
                        # 2026-08-15`, on whether a human-act literal may
                        # EVER carry a machine actor: RATIFY TODAY'S LINE —
                        # refuse invention, fold an explicit declaration.
                        # The distinction is the one this whole system keeps
                        # drawing: a machine that GUESSES a human into the
                        # record is the lie; a machine that RECORDS what a
                        # producer explicitly declared is the record
                        # working, and §5.6's confession machinery
                        # structurally needs a machine-actored correction to
                        # fold so it can refuse it one layer down.
                        #
                        # The line was drawn by a witness before it was
                        # ruled, and the witness is what the ruling
                        # ratified.
                        # The first version of this guard also refused an
                        # explicitly `system_job`-typed actor on a human-act
                        # literal, and `test_confession.py`'s sabotage leg
                        # (d) went RED: it stages a `correction.issued` whose
                        # actor is a MACHINE — "the exact row a compromised
                        # writer would stage to make the system confess to
                        # people no human ever named" — and DEPENDS on it
                        # folding, so `authorize_confession_send` can refuse
                        # a real chain event. Quarantining it would leave the
                        # chain with no trace of the attempt and the boundary
                        # with nothing to catch. So: an omitted actor is the
                        # fold making a person up, and is refused; a declared
                        # machine is a producer's own claim, sealed
                        # FAITHFULLY, and answered one layer up.
                        # THE BLANK REF IS REFUSED, and deliberately:
                        # `record_approval`'s own words — "an approval
                        # signed by nobody is a false record of who was
                        # in the loop". `actor_ref` is NOT NULL in 0002
                        # and the empty string satisfies NOT NULL, so
                        # the schema cannot hold this one. A row that
                        # CLAIMS a human and names none is the same
                        # invention wearing a declaration.
                        # **THE SHAPE, FOR EVERY LITERAL — not just these
                        # eight.** `proof/verify.py:138` recomputes the
                        # canonical bytes from the two actor COLUMNS alone
                        # and says so: "a future producer staging a wider
                        # `_actor` must widen this too." Until it does, one
                        # extra key rides into the STORED canonical bytes,
                        # the columns cannot reproduce them, and the shipped
                        # verifier calls a lawful chain BROKEN — the worst
                        # failure this store has, reached by a typo. This
                        # guard is the only code that inspects `_actor`'s
                        # shape, so it carries the check: unknown shape is
                        # QUARANTINED under its own name, never sealed and
                        # left unverifiable. Every `_actor` in the repo,
                        # production and test, is exactly {type, ref} today
                        # — this refuses the ninth one that is not.
                        refused = refused_actor(literal, declared)
                        if refused:
                            raise _Refused(refused)
                        sealed = {k: v for k, v in payload.items()
                                  if k != "_actor"}
                        seq = head_seq + 1
                        _resolve_verification_source(
                            cur, tenant_id, card_id, literal, sealed, seq,
                        )
                        event_id = _route_event_id(staging_id, literal, sealed)
                        if (literal == "verification.class_selected"
                                and "leaf_proof_version" in sealed):
                            event_id = staging_id
                        envelope = {
                            "tenant_id": tenant_id, "seq": seq,
                            "card_id": str(card_id) if card_id else None,
                            "literal": literal, "actor": actor,
                            "payload": sealed,
                        }
                        canonical = _canonical(envelope)
                        row_hash = hashlib.sha256(prev + canonical).digest()
                        cur.execute(
                            "INSERT INTO spine.events (event_id, tenant_id, seq, "
                            "card_id, literal, actor_type, actor_ref, "
                            "payload, canonical_bytes, prev_hash, row_hash, "
                            "recorded_at) "
                            "VALUES (COALESCE(%s, gen_random_uuid()), "
                            "%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, "
                            "GREATEST(clock_timestamp(), "
                            "COALESCE(%s, '-infinity'::timestamptz), %s)) "
                            "RETURNING recorded_at",
                            (event_id, tenant_id, seq, card_id, literal,
                             actor["type"], actor["ref"],
                             json.dumps(sealed, allow_nan=False),
                             canonical, prev if prev else None, row_hash,
                             prev_recorded_at, staged_created_at))
                        inserted_event = cur.fetchone()
                        sealed_recorded_at = (
                            inserted_event[0]
                            if inserted_event is not None
                            else prev_recorded_at
                        )
                        cur.execute(
                            "UPDATE spine.event_staging SET folded = true "
                            "WHERE tenant_id = %s AND staging_id = %s",
                            (tenant_id, staging_id))
                        if passed_over:
                            raise _CanFold
                except _CanFold:  # undone: those before it have their turn
                    rows.extendleft(reversed([*passed_over, row]))
                    again, stopped, passed_over = len(passed_over), None, []
                    continue
                except Exception as exc:
                    # A REFUSAL SPEAKS ITS OWN SENTENCE; everything else
                    # keeps the exception-class shape the surface, the
                    # `quarantine_read` contract and `test_intake.py` already
                    # know. These are the FOURTH and FIFTH machine-composed
                    # reasons in the repo and the only ones with BOUNDED
                    # tails (a closed-set literal), which changes nothing for
                    # the surface: it renders verbatim in the mono slot
                    # either way.
                    fault = whose_fault(exc, conn)
                    if fault is Fault.GONE:
                        raise  # nothing can be committed: undo all of it
                    if (fault is Fault.ITEM and not passed_over
                            or fault is Fault.RELEASE and second_try):
                        _quarantine(
                            conn, cur, tenant_id, staging_id, card_id, literal,
                            payload, str(exc) if isinstance(exc, _Refused)
                            else f"unfoldable staging row: {type(exc).__name__}")
                        quarantined += 1
                        continue
                    if fault is Fault.RELEASE and not giving_up:
                        now = time.monotonic()
                        last, n, since = _STOPS.get(tenant_id, (None, 0, now))
                        if last != staging_id:
                            n, since = 0, now
                        giving_up = (n + 1 >= _GIVE_UP_AT
                                     and now - since >= _GIVE_UP_AFTER_S)
                        # The look past it tries all that waits: if nothing
                        # behind it folds either, the count starts again.
                        _STOPS[tenant_id] = ((staging_id, 0, now) if giving_up
                                             else (staging_id, n + 1, since))
                    stopped = stopped or (staging_id, exc)
                    if fault is Fault.PASSING or not giving_up:
                        break
                    # A refused row's own fault waits too: it may only need
                    # an event this fold has passed over.
                    passed_over.append(row)
                    continue
                head_seq = seq
                prev = row_hash
                prev_recorded_at = sealed_recorded_at
                folded += 1
            cur.execute(
                "UPDATE spine.chain_state SET head_seq = %s, head_hash = %s "
                "WHERE tenant_id = %s",
                (head_seq, prev if prev else None, tenant_id))
    report = {"sealed": folded, "quarantined": quarantined}
    if stopped is not None:
        staging_id, exc = stopped
        raise FoldStopped(staging_id, exc, report) from exc
    _STOPS.pop(tenant_id, None)
    return report
