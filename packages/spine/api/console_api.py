"""The operator console's OWN read edge.

PILOT ARC A · phase 1.

**WHY A SEPARATE MODULE AND NOT MORE OF `app.py`.** Two pilot arcs are
building at once and `app.py` is the file they would both edit. Every console
route from here on lands in this file, so the shared surface is exactly ONE
line in `app.py` (`app.include_router(console_router)`) instead of one hunk
per route. The two routes that already exist there (`/api/console/queue`,
`/api/console/cards/{card_id}/evidence`, `app.py:342` and `:359`) are left
where they are — moving them would be a large diff in the shared file to buy
tidiness, which is the trade this boundary exists to refuse.

**AUTH: THE AGGREGATE READS ARE UNAUTHENTICATED BY DECLARED HOUSE POSTURE;
THE ONE PERSON-NAMING READ IS NOT (R3, ruled 2026-08-12).** The house
sentence is `app.py::_witnessed_tier`'s (cited by NAME — the line reference
that stood here, `app.py:376-378`, had already rotted onto an unrelated
docstring): §6 puts SSO in Phase 2, so there is no session layer to
authenticate against and the tier reads `unverified` for the same reason.
That posture still governs `/send-posture`, the card ledger,
the card notices and the export. The first three carry aggregates, chain
entries and operational facts; **the export is NOT aggregate-only** — it
serves the sealed chain's payloads verbatim, and payloads there DO carry
`member_ref` (`send.py::_seal` writes it into every
`delivery.endpoint_suppressed` payload) and the harmed roster
(`correction.issued`). Its own route flags this; whether the T0
unauthenticated export stays open now that it provably serves
person-naming payloads is QUEUED FOR THE FOUNDER (fix_plan), not decided
here.

**`/escalations` IS THE EXCEPTION, AND IT IS NOW GATED.** It NAMES the
unreached person (`member_ref`) — the only console read whose RESPONSE
MODEL names a person (the export can carry refs inside verbatim sealed
payloads — see above), the
§11-A26 departure the founder ruled built during safety fork #2. This module
previously flagged the unauthenticated-person-data question FOR HIM rather
than deciding it; he decided it at the FRONTIER COUNCIL: *"gate that one read
now; the named-person surface stays on this seat"* — behind the seat's own
auth, `Depends(require_operator)`, the same guard the acting routes carry.
**A26's PLACEMENT QUESTION IS THEREFORE CLOSED**, in the direction of keeping
the surface here rather than moving it: the last inch is worked at the
operator's seat, and the gate is what makes serving a person's ref there
honest. §6's deferred SSO is still deferred for the aggregates; it was never
deferrable on this one.

**AND SINCE R4a THAT SURFACE HAS AN ACT ON IT** — `POST
/api/console/escalations/{task_id}/resolve`, the same council's ruling (a),
behind the same `require_operator` and fed the same `operator.handle`. So the
one person-naming read and the one act taken on a person's task sit behind
one guard, which is the shape R3 was already reaching for: what a witnessed
seat may SEE about an unreached person and what it may DO about them are the
same seat's business and nobody else's.

**`/send-posture` STAYS OPEN and is worth naming beside it**, because it does
carry a wider posture than the queue's: it reports whether the campus's sends
are frozen and names the human who threw the switch — operational intelligence
about a campus's safety machinery, but not reporter data and not person-data.
That is the line R3 draws: a person's ref is behind the seat, a campus's
posture is not.
"""
from __future__ import annotations

import os
import uuid
from contextlib import contextmanager

import psycopg
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from packages.spine.api.session import WitnessedOperator, require_operator
from packages.spine.console.escalation_read import (
    OpenEscalations, read_escalations)
from packages.spine.console.ledger import CardLedger, read_ledger
from packages.spine.console.notice_read import CardNotices, read_notices
from packages.spine.console.posture import SendPosture, read_send_posture
from packages.spine.notify.compose import record_approval
from packages.spine.notify.lifecycle import withdraw_from_approved_notice
from packages.spine.notify.restore_reach import resolve_restore_reach_task
from packages.spine.proof.export import export_card

router = APIRouter(prefix="/api/console", tags=["console"])

#: **THE FLAT REFUSAL — ONE SENTENCE FOR EVERY CARD-SCOPED MISS.** These
#: routes are unauthenticated (see the module docstring), so a refusal that
#: distinguished "no such card" from "a card in another campus" from "a card
#: nothing has sealed yet" would let anyone walk the id space and learn which
#: cards exist. One string, three causes, and the sentence says so rather
#: than pretending the card simply is not there — DON'T 6 forbids a silent
#: anything, and a refusal whose reason is a lie is worse than a bare one.
_FLAT_MISS = ("no sealed record is readable for that card from this seat — "
              "it may not exist, may belong to another campus, or may have "
              "nothing sealed yet. This refusal does not say which, "
              "deliberately.")

#: The notice read's own flat miss — a card with no notice is not the same
#: fact as a card with no sealed record, so it says its own true thing; but
#: it stays FLAT for the same reason (§6's SSO owed): a fabricated id, a
#: cross-campus id, and a real card that has drafted no notice yet must be
#: one answer, or the route is an enumeration oracle.
_FLAT_MISS_NOTICE = ("no notice record is readable for that card from this "
                     "seat — it may not exist, may belong to another campus, "
                     "or may carry no notice yet. This refusal does not say "
                     "which, deliberately.")

#: The last inch's own flat miss (R4a). FLAT for a reason the siblings do not
#: all share: this route's ids point at a PERSON — a task is one named,
#: unreached human — so a refusal that distinguished "no such task" from "a
#: task in another campus" would let a witnessed seat at one campus confirm
#: that some other campus is failing to reach somebody. **AND IT NAMES
#: NOBODY:** not the person, not the campus, not the owner. The 409 one route
#: down is the only refusal that says anything about a real task, and it says
#: it about the OPERATOR who already walked it, never about the person.
_FLAT_MISS_TASK = ("no open last-inch task is readable for that id from this "
                   "seat — it may not exist or may belong to another campus. "
                   "This refusal does not say which, deliberately.")


# ponytail: `app.py` has the identical pair. It is not imported from there
# because `app.py` imports THIS module, and the cycle is worse than six lines
# of psycopg boilerplate over the same env var. The day a third module needs
# it, lift both into `packages/spine/api/db.py` and let all three import it —
# that edit is cheap; making it today would mean a bigger diff in the one file
# two arcs share.
def _dsn() -> str:
    return os.environ["SPINE_DATABASE_URL"]


@contextmanager
def _conn():
    conn = psycopg.connect(_dsn(), autocommit=True)
    try:
        # THE SESSION TENANT IS SET HERE, ONCE, FOR EVERY CONSOLE READ.
        # spine.events and the send tables are FORCE-RLS: with app.tenant_id
        # unset, RLS returns EMPTY and a reader reports a card's whole sealed
        # chain as "nothing sealed" (the tenant-guard census caught exactly
        # this on ledger.py). The export route already set it inline; the
        # ledger and posture reads relied on it never being unset. One home,
        # so assert_session_tenant inside each read has a tenant to see.
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (os.environ["SPINE_TENANT_ID"],))
        yield conn
    finally:
        conn.close()


@router.get("/send-posture", response_model=SendPosture)
def console_send_posture() -> SendPosture:
    """The rail's `Sends` row — may this campus send right now, and if not,
    who stopped it and why.

    A READ, and only a read. Throwing or lifting a freeze is
    `notify/freeze.py::set_freeze`, it is the gravest control in the product,
    and it belongs to phase 3 — behind a cover, a 3-second hold, a name and a
    typed reason (DESIGN.md §5.8). This endpoint cannot change the switch and
    is not a step toward one.

    It reproduces the dispatch fence's predicate exactly, defaults and all,
    because a rail that says `open` while the fence refuses every send is a
    worse failure than a rail that says nothing —
    `test_console_posture.py::test_the_display_AGREES_with_the_fences_own_sql`
    reads the fence's SQL out of `notify/send.py` and holds the two together.
    """
    tenant_id = os.environ["SPINE_TENANT_ID"]
    with _conn() as conn:
        return read_send_posture(conn, tenant_id=tenant_id)


@router.get("/escalations", response_model=OpenEscalations)
def console_escalations(
    operator: WitnessedOperator = Depends(require_operator),
) -> OpenEscalations:
    """THE LAST INCH — the OPEN restore-reach tasks a named human must work,
    high-need first (safety fork #2). An unreached high-need recipient's
    escalation task (ARCHITECTURE.md:803-807) landing LOUDLY on the seat,
    read from the record the machine already wrote.

    **BEHIND `require_operator` — THE ONLY GATED READ ON THIS ROUTER (R3,
    ruled 2026-08-12: *"gate that one read now; the named-person surface
    stays on this seat"*).** Every sibling read here is unauthenticated by
    the declared T0 house posture and stays that way. This is the one
    read whose RESPONSE MODEL carries `member_ref` (the export can carry
    refs inside verbatim sealed payloads — the module docstring + its own
    route flag say so). It names an unreached
    person — and §6's deferred SSO was not deferrable on a route that serves
    a person's ref to anyone who asks. The §11-A26 placement question the
    module docstring used to flag is CLOSED by the same ruling: the surface
    stays on the operator seat, behind the seat's own auth.

    **THE GUARD IS THE ACTING PLANE'S, UNCHANGED AND UNREINVENTED.** No
    session → the guard's one flat 401 (absent / expired / forged are
    indistinguishable, deliberately), raised before this body runs, so the
    refusal never touches the database and never names the person it is
    refusing to serve. `operator` is bound for the gate alone: this route
    takes no acts, and the witnessed handle is not recorded anywhere by a
    read.

    A READ, and only a read — and NOT a pretended NOC (canon §8.4:
    *"honest visibility, never a pretended NOC"*). There is no pager behind
    this; it surfaces the mark `notify/restore_reach.py` set (`high_need`)
    because no paging channel exists in the repo and the honest T0 act is to
    make the unreached-high-need undeniable on the console.

    Seat-scoped like `/send-posture` — no card in the path, and **no flat
    404**: an empty queue is §7.1's calm best-state (no one unreached), a
    truthful answer, not a missing record. The other refusal that CAN fire is
    `assert_session_tenant`'s, on an unset/mismatched `app.tenant_id` — but
    `_conn` sets it from `SPINE_TENANT_ID`, so that branch is unreachable
    here and a witnessed seat gets the list or nothing.

    **THE 'WORK IT' ACT IS BUILT, AND IT IS `console_resolve_escalation`
    BELOW (R4a, ruled the same council).** This docstring used to name it as
    the next arc's; it landed on the shape it predicted — a POST behind this
    same dependency, fed `operator.handle`. THIS read still takes no acts:
    it carries `task_id` so the surface can name the row the human closes,
    and nothing more of the person than it ever did.
    """
    tenant_id = os.environ["SPINE_TENANT_ID"]
    with _conn() as conn:
        return read_escalations(conn, tenant_id=tenant_id)


@router.get("/cards/{card_id}/ledger", response_model=CardLedger)
def console_card_ledger(card_id: uuid.UUID) -> CardLedger:
    """One card's sealed entries, and the condition of the chain beneath them
    (DESIGN.md §5.7 — the ledger's header states entries AND breaks).

    A READ. Nothing on this path can write an event; `spine.events` refuses
    UPDATE/DELETE/TRUNCATE at the trigger anyway (0002, `ENABLE ALWAYS`).

    **THE ROLE THIS RUNS AS IS A MEASUREMENT, AND `console/ledger.py`'s
    docstring is where it is recorded** — `spine_console_reader` holds SELECT
    on three `console.` views and no base table, so the chain tables are
    outside its grants and a `console.ledger` view is a migration this arc
    may not write. The read carries its tenant predicate explicitly instead,
    the way `console/posture.py` did at the same wall.
    """
    tenant_id = os.environ["SPINE_TENANT_ID"]
    with _conn() as conn:
        try:
            return read_ledger(conn, tenant_id=tenant_id,
                               card_id=str(card_id))
        except LookupError:
            raise HTTPException(status_code=404, detail=_FLAT_MISS) from None


@router.get("/cards/{card_id}/notices", response_model=CardNotices)
def console_card_notices(card_id: uuid.UUID) -> CardNotices:
    """One card's notices — §5.6's case-room read: each notice's triad
    (owner · the named approver + reason + time · expiry), its per-channel
    delivery ladder classed presumed-vs-confirmed, and its confession
    linkage where it corrects a sealed event.

    A READ, and only a read. This endpoint cannot change a notice; the acts
    are their own routes behind `require_operator` (`…/approve` and
    `…/withdraw` below). **It carries `recipient_count` for the act that sits
    on it** — §5.2's consequence-in-people, and the number the approval binds
    (`compose.NEWEST_SNAPSHOT`, one home). §5.8's freeze switch is still
    unbuilt and still blocked on the founder's ruling (§11-A7).

    **THE ROLE IS A MEASUREMENT**, recorded in `console/notice_read.py`'s
    docstring: `spine_console_reader` holds no grant on `spine.notices`,
    `spine.approvals` or `spine.delivery_projections`, so — like the ledger
    and posture reads — this carries its tenant predicate explicitly instead
    of a `console.` DEFINER view this arc may not mint.
    """
    tenant_id = os.environ["SPINE_TENANT_ID"]
    with _conn() as conn:
        try:
            return read_notices(conn, tenant_id=tenant_id,
                                card_id=str(card_id))
        except LookupError:
            raise HTTPException(status_code=404,
                                detail=_FLAT_MISS_NOTICE) from None


@router.get("/cards/{card_id}/export")
def console_card_export(card_id: uuid.UUID) -> dict:
    """The sealed bundle a skeptic verifies OFFLINE — §5.7's export, exposed.

    `proof/export.py::export_card` already mints it and `proof/verify.py::
    verify_export` already checks it against a CA the skeptic pins OUT OF
    BAND; §10 has carried this row as **"owed route (phase 2) — the function
    exists"** since the map was written. This is the route, and it adds no
    proof of its own: the bytes it serves are the bytes `write_export` writes.

    **NO `response_model`, DELIBERATELY.** The bundle's shape is the
    verifier's contract, not this edge's — a pydantic model here would be a
    second, weaker statement of it, and a field the model dropped would leave
    a skeptic verifying something the record does not contain.

    **⚠ THIS ROUTE'S REACH IS WIDER THAN ANY CONSOLE READ BEFORE IT, AND IT
    IS FLAGGED, NOT DECIDED.** The export carries the tenant's FULL
    genesis-rooted chain — every card's events and every payload, not this
    card's — because `proof/verify.py` refuses a window that cannot prove its
    own prefix, and `export.py`'s own header names that as a residual it
    inherited. On an UNAUTHENTICATED edge (the declared house posture above,
    §6's SSO still owed) that means one card id serves the campus's whole
    sealed record. The queue read has a column-level shield under it; this
    has none, because the proof is the whole chain or it is not a proof. The
    recommendation is in the phase-2 report; nothing here rules on it.
    """
    tenant_id = os.environ["SPINE_TENANT_ID"]
    with _conn() as conn:
        with conn.cursor() as cur:
            # `export_card` calls `assert_session_tenant` first — with the GUC
            # unset RLS empties every read below it and an empty chain would
            # be minted as a "proof" of nothing (THE SILENT-ZERO LAW). Set
            # from the SAME env var it is then asked about, so the mismatch
            # branch of that guard is unreachable here and the only ValueError
            # that can arrive is one of the two refusals below.
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant_id,))
        try:
            return export_card(conn, tenant_id=tenant_id, card_id=str(card_id))
        except ValueError:
            # BOTH of `export_card`'s refusals land here as one answer, and
            # the flattening is the point. It raises "card has no events"
            # BEFORE it raises "tenant has no checkpoint" — so on a campus
            # that has never anchored, a real card would answer "no
            # checkpoint" and a fabricated id would answer "no events". Two
            # different words for two different card ids is an enumeration
            # oracle built out of an honest error message.
            raise HTTPException(status_code=404, detail=_FLAT_MISS) from None


# ── THE FIRST ACTING ROUTE — withdraw-from-approved (safety fork #1) ─────────
class WithdrawIn(BaseModel):
    """The withdraw body — a REASON, and only a reason.

    The withdrawer is NOT here and cannot be: it is the session's witnessed
    operator (`require_operator`), resolved from the signed cookie, never a
    string the client supplies. A body that even TRIES to name a withdrawer
    is REFUSED (`extra="forbid"` → 422), not silently dropped — because on an
    act whose whole point is WHO did it, quietly discarding the client's
    stated actor and attributing to a different person is the reinterpretation
    the covenant distrusts (the withdraw door's parity nit, taken as the
    honest posture, matching `session.py::LoginIn`). The identity comes from
    the session or the request is refused; it is never re-decided for the
    caller.
    """
    model_config = ConfigDict(extra="forbid")
    reason: str = Field(min_length=1, max_length=2000)


@router.post("/notices/{notice_id}/withdraw")
def console_withdraw_notice(
    notice_id: uuid.UUID, body: WithdrawIn,
    operator: WitnessedOperator = Depends(require_operator),
) -> dict:
    """THE FIRST REAL ACT BEHIND THE AUTH GUARD (safety fork #1, founder
    ruling 2026-08-12): a NAMED HUMAN ends an approved-but-undispatched
    notice. Until this route, no human act could end 'approved' — a wrong
    approval flew, unrecallable. Now it is RECALLABLE before it flies.

    **THE WITHDRAWER IS THE SESSION'S, NEVER THE BODY'S.** `operator` comes
    from `Depends(require_operator)` — the signed cookie resolved against the
    directory — and the act is fed `operator.handle`. The body carries only
    the reason; there is no parameter a client could bind a withdrawer to.
    This is the first witnessed-name → act binding the seam was built for.

    The refusals, each its own honest answer:
      * no session → 401 (the guard, before this body runs);
      * a blank/whitespace reason → 422 (an ending nobody can explain);
      * a notice not 'approved' → 409 (the CAS — the statespec's own edge);
      * a notice this seat cannot see (absent / cross-campus) → 404, the
        FLAT miss the sibling reads use, so the route is not an enumeration
        oracle for which notice ids exist.
    """
    tenant_id = os.environ["SPINE_TENANT_ID"]
    if not body.reason.strip():
        # `Field(min_length=1)` already refuses "" at the model; this refuses
        # a whitespace-only reason, which is the same false record one space
        # over. Refused before the connection opens — nothing is written.
        raise HTTPException(
            status_code=422,
            detail="a withdrawal carries its reason — an ending nobody can "
                   "explain is an ending nobody can appeal")
    with _conn() as conn:
        try:
            return withdraw_from_approved_notice(
                conn, tenant_id=tenant_id, notice_id=str(notice_id),
                actor_ref=operator.handle, reason=body.reason)
        except LookupError:
            # absent / cross-tenant / RLS-hidden — one flat answer, never
            # "exists but wrong state" for an id this seat cannot see.
            raise HTTPException(status_code=404,
                                detail=_FLAT_MISS_NOTICE) from None
        except ValueError as e:
            # the CAS refusal: the notice is not 'approved'. A wrong-state
            # conflict, distinct from the missing-record 404 above; the
            # message names the state it actually found.
            raise HTTPException(status_code=409, detail=str(e)) from None


# ── THE COVENANT-CENTRAL ACT — hold-to-sign (the approval's named human) ─────
class ApproveIn(BaseModel):
    """The approve body — a REASON, and only a reason.

    **THE APPROVER IS NOT HERE AND CANNOT BE.** That is the whole point of
    this route: `record_approval` has always taken `approver_ref` as an
    ARGUMENT (the C1 door's F1), and its own comment admits membership cannot
    be verified there. Here the name is the session's witnessed operator, and
    a body that even TRIES to name an approver is REFUSED (`extra="forbid"` →
    422) rather than silently dropped — on the act whose entire meaning is WHO
    signed, quietly discarding the client's stated approver and attributing to
    someone else is the reinterpretation the covenant distrusts (`WithdrawIn`'s
    posture, and `session.py::LoginIn`'s).
    """
    model_config = ConfigDict(extra="forbid")
    reason: str = Field(min_length=1, max_length=2000)


@router.post("/notices/{notice_id}/approve")
def console_approve_notice(
    notice_id: uuid.UUID, body: ApproveIn,
    operator: WitnessedOperator = Depends(require_operator),
) -> dict:
    """**A NAMED HUMAN, AT THEIR SEAT, APPROVES A NOTICE WITH THEIR OWN HAND.**

    §5.6's invariant says *"a named human decides who a machine may reach"*.
    Until this route the name was a string a caller supplied — the last major
    trust-the-arg boundary in the acting plane. `approver_ref` is now
    `operator.handle`, resolved from the SIGNED COOKIE against the directory,
    so the human sealed into `notice.approved` is one the system WITNESSED.
    `record_approval` is unchanged; what feeds it is not.

    **ONLY A NAMED HUMAN — there is no machine path.** `Depends(require_operator)`
    has no parameter a body, query or path could bind to, so this route cannot
    be handed a forged approver, and it is the only writer of `approved` this
    API exposes.

    The refusals, each its own honest answer:
      * no session → 401 (the guard, before this body runs);
      * a body naming an approver → 422 (`extra="forbid"`, never a silent
        re-attribution);
      * a blank/whitespace reason → 422 (a signature with nothing above it);
      * a notice this seat cannot see (absent / cross-campus) → 404, the FLAT
        miss the sibling reads use, so the route is not an enumeration oracle
        for which notice ids exist;
      * anything else `record_approval` refuses → 409, the wrong-state
        conflict, carrying its own sentence: a notice already in flight (the
        CAS — an approval MOVES a `draft` or a re-touched `pending_approval`,
        and re-signing what already flew would record a ceremony that did not
        happen), a lineage with no sealed assessment to bind, or a confession
        under a live send-freeze.

    **WHY THE MISS IS READ HERE AND NOT INFERRED FROM THE ERROR.**
    `record_approval` raises `ValueError` for every refusal including the
    missing notice, so — unlike `lifecycle.py`, which has a `LookupError` leg —
    the route cannot tell "no such notice" from "wrong state" without asking.
    It asks, with the same tenant-scoped predicate `record_approval` itself
    uses, so a cross-campus notice is the same flat miss as a fabricated id.
    String-matching the exception message would make the 404/409 boundary a
    property of a sentence somebody might reword. **The residual, named:** a
    notice that vanished between this read and the act would answer 409 with
    "no notice …" — unreachable today (nothing in the schema deletes a notice)
    and honest when it is not, because the sentence says what happened.
    """
    tenant_id = os.environ["SPINE_TENANT_ID"]
    if not body.reason.strip():
        # `Field(min_length=1)` refuses "" at the model; this refuses the
        # whitespace-only reason, which is the same false record one space
        # over. Refused before the connection opens — nothing is written.
        raise HTTPException(
            status_code=422,
            detail="§5.6 has the approval carry a RECORDED REASON — an "
                   "approval with no reason is a signature with nothing "
                   "above it")
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM spine.notices WHERE tenant_id = %s "
                        "AND notice_id = %s", (tenant_id, str(notice_id)))
            if cur.fetchone() is None:
                raise HTTPException(status_code=404,
                                    detail=_FLAT_MISS_NOTICE)
        try:
            approval_id = record_approval(
                conn, tenant_id=tenant_id, notice_id=str(notice_id),
                approver_ref=operator.handle, reason=body.reason)
        except ValueError as e:
            raise HTTPException(status_code=409, detail=str(e)) from None
    # The witnessed name rides back so the surface can say who signed without
    # re-asking — it is the server's own answer, never the client's claim.
    return {"approval_id": approval_id, "state": "approved",
            "approved_by": operator.handle}


# ── THE LAST INCH IS CLOSED BY A NAME — the resolve act (R4a) ────────────────
class ResolveIn(BaseModel):
    """The resolve body — a REASON, and only a reason.

    **THE RESOLVER IS NOT HERE AND CANNOT BE**, the third time this file
    states it and for the same reason (`WithdrawIn`, `ApproveIn`,
    `session.py::LoginIn`): the name is the session's witnessed operator, and
    a body that even TRIES to name a resolver is REFUSED (`extra="forbid"` →
    422) rather than silently dropped. It matters most here of the three. A
    resolve is a human's CLAIM to have reached a person the machine could
    not — the one act in the product whose entire evidence is that a named
    human says so — and quietly re-attributing that claim to whoever happens
    to hold the cookie would put a walk nobody took under a name that never
    took it.
    """
    model_config = ConfigDict(extra="forbid")
    reason: str = Field(min_length=1, max_length=2000)


@router.post("/escalations/{task_id}/resolve")
def console_resolve_escalation(
    task_id: uuid.UUID, body: ResolveIn,
    operator: WitnessedOperator = Depends(require_operator),
) -> dict:
    """**A NAMED HUMAN CLOSES THE LAST INCH** (founder ruling R4a, frontier
    council 2026-08-12: *"the RESOLVE act behind require_operator — named
    human closes the last inch, reasoned, sealed — the withdraw precedent"*).

    The read above surfaces the people the machine did not reach. This is the
    other end of that: the operator reached one of them BY HAND — a call, a
    knock, a coordinator relay — and closes the task with their name and their
    reason on it. Until this route, `restore_reach_tasks.resolved_at` was a
    column nothing in `packages/` had ever written: the queue could only fill.

    **WHAT IS RECORDED IS A CLAIM, NOT A RECEIPT.** No wire proves a knock on
    a door. The sealed word is `restore_reach.resolved` — the TASK is closed —
    and neither it nor this route says anyone was confirmed reached. That is
    §5.6a's presumed-vs-confirmed line held on the one act whose only evidence
    is a human's word, which is exactly why the human's name is on it.

    **THE RESOLVER IS THE SESSION'S, NEVER THE BODY'S** — `operator.handle`
    from `Depends(require_operator)`, the signed cookie resolved against the
    directory. There is no parameter a body, query or path could bind a
    resolver to.

    The refusals, each its own honest answer:
      * no session → 401 (the guard, before this body runs), and it names
        nobody — the same flat sentence the read above answers with, so an
        unwitnessed caller cannot learn that a person is unreached from the
        shape of the refusal;
      * a body naming a resolver → 422 (`extra="forbid"`, never a silent
        re-attribution);
      * a blank/whitespace reason → 422 (a walk with no account of itself);
      * a task already closed → 409, carrying WHO closed it and WHEN, so the
        second operator learns a colleague already walked it instead of
        recording a walk that did not happen (the re-approval lesson). It
        names the resolver, never the person;
      * a task this seat cannot see (absent / cross-campus) → 404, flat.

    **THE ROW AND ITS SEAL LAND TOGETHER OR NOT AT ALL.** `resolve_restore_
    reach_task` opens ONE transaction over the CAS and the staged
    `restore_reach.resolved`, on the AUTOCOMMIT connection `_conn` gives it —
    which that function REFUSES to run without (ARC-β door P2-1: the
    per-act transaction property "holds only on autocommit"). So there is no
    closed task with no record of the closing, and no record of a closing
    that did not happen.

    **THE 404/409 BOUNDARY IS STRUCTURAL, NOT A STRING MATCH** — the act
    raises `LookupError` for the record this seat cannot see and `ValueError`
    for the wrong-state conflict, the `lifecycle.py` shape the withdraw route
    already reads, so neither answer is a property of a sentence somebody
    might reword (the approve route has to ask the database instead, and says
    so). **The residual, named:** the act's OTHER `ValueError` arms — a
    connection that is not autocommit, and a task whose notice this tenant
    cannot read — would also land as 409 here. Both are unreachable from this
    route (`_conn` is autocommit; 0091's FK makes the orphan
    unconstructible), both are refusals to write rather than writes, and the
    sentence each carries says what actually happened, which is what makes a
    wrong status code survivable.
    """
    tenant_id = os.environ["SPINE_TENANT_ID"]
    if not body.reason.strip():
        # `Field(min_length=1)` refuses "" at the model; this refuses the
        # whitespace one space over. Refused before the connection opens —
        # nothing is written, and the act's own guard refuses it again for
        # any caller that does not come through here.
        raise HTTPException(
            status_code=422,
            detail="closing the last inch carries its reason — how this "
                   "person was reached, or why the obligation is closed. A "
                   "task that closes with no account is a person taken off "
                   "the queue on somebody's word alone")
    with _conn() as conn:
        try:
            return resolve_restore_reach_task(
                conn, tenant_id=tenant_id, task_id=str(task_id),
                resolver_ref=operator.handle, reason=body.reason)
        except LookupError:
            # absent / cross-tenant / RLS-hidden — one flat answer. The
            # route is not an enumeration oracle for which people a campus
            # failed to reach.
            raise HTTPException(status_code=404,
                                detail=_FLAT_MISS_TASK) from None
        except ValueError as e:
            # the CAS refusal: already closed. A wrong-state conflict,
            # distinct from the missing-record 404 above, carrying the act's
            # own sentence — which names the OPERATOR who closed it and the
            # time, and never the person.
            raise HTTPException(status_code=409, detail=str(e)) from None
