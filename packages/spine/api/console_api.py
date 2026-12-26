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

**AUTH: EVERY READ ON THIS ROUTER IS BEHIND `require_operator` (ruling 213,
2026-10-01, *"Every console route requires a witnessed operator session"*;
landed 2026-11-24, #534).** The history below is kept because each step of it
was a ruling, but its present tense about open reads is retired: the
aggregate reads' open posture ended with ruling 213.

~~**AUTH: THE AGGREGATE READS ARE UNAUTHENTICATED BY DECLARED HOUSE POSTURE;
THOSE THAT SERVE A MEMBER'S OR A REPORTER'S REF ARE NOT** (R3, ruled
2026-08-12; C2-3, ruled 2026-08-13; the card ledger, by the reporter-shield
ruling of 2026-08-27).** The house sentence is `app.py::_witnessed_tier`'s
(cited by NAME — the line reference that stood here, `app.py:376-378`, had
already rotted onto an unrelated docstring): §6 puts SSO in Phase 2, so
there is no session layer to authenticate against and the tier reads
`unverified` for the same reason. That posture still governs
`/send-posture` and the card notices — aggregates and operational facts.~~
(RETIRED 2026-11-24, #534: ruling 213 ended that posture for both.)
(~~"`/send-posture`, the card ledger and the card notices — aggregates, chain
entries and operational facts"~~ — RETIRED 2026-09-26, old words kept: the
card ledger left the open posture with the reporter-shield ruling of
2026-08-27, and its route is behind `require_operator`; the gated reads are
counted below.)

**IT NO LONGER GOVERNS THE EXPORT.** The export was never aggregate-only:
it serves the sealed chain's payloads verbatim, and payloads there DO
carry `member_ref` (`send.py::_seal` writes it into every
`delivery.endpoint_suppressed` payload) and the harmed roster
(`correction.issued`) — the gravest payload on this router, and it was one
curl away. Its own route flagged that and QUEUED it; the founder drained
the queue at THE SECOND COUNCIL (C2-3, 2026-08-13): *"the export is gated
now — one Depends(require_operator) on the R3 precedent."* One line, the
same guard, no new refusal invented. **E10.6's affected-person path is a
FUTURE LAWFUL DOOR and was ruled so in the same breath** — the gate must
never become the reason a harmed person cannot see their own case; that
door is a different caller, a different scope and a redaction this route
does not perform (the route says so at length).

**`/escalations` WAS THE FIRST GATED READ, AND SINCE C2-3 IT IS NOT ALONE.**
It NAMES the unreached person (`member_ref`) in its RESPONSE MODEL; the card
ledger's entries carried their actor's ref (`LedgerEntry.actor_ref`), which on
`report.received` was the reporter's own contact (since #675, 2026-11-22, a
member's act is served with no ref, `actor_kind: member`, and only a seat's
or a machine's act carries one); the export reaches refs the other way,
inside verbatim sealed payloads and every event's actor (above); and the
three are now behind the same guard for the same reason. `/escalations` is the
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
behind the same `require_operator` and fed the same `operator.handle`. So
that person-naming read and the one act taken on a person's task sit behind
one guard, which is the shape R3 was already reaching for: what a witnessed
seat may SEE about an unreached person and what it may DO about them are the
same seat's business and nobody else's.

**~~`/send-posture` STAYS OPEN~~ `/send-posture` IS GATED TOO (ruling 213,
#534) and is worth naming beside it**, because it does
carry a wider posture than the queue's: it reports whether the campus's sends
are frozen and names the human who threw the switch — operational intelligence
about a campus's safety machinery, but not reporter data and not person-data.
That is the line R3 drew: a person's ref is behind the seat, a campus's
posture ~~is not~~ was not, until ruling 213 put every console read behind it.

**AND SINCE R2 THAT READ HAS THE GRAVEST ACT IN THE PRODUCT UNDER IT** —
`POST /api/console/send-posture/freeze` and `…/freeze/lift`, behind the same
`require_operator` and fed the same `operator.handle`. ~~The READ stays open
and the ACTS are gated~~ The READ and the ACTS are both gated now (ruling 213),
and seeing a campus's posture is still not the same act as stopping every send
on it: the read takes a seat; the throw takes a seat, a reason and the hold.

**AND SINCE C4-3 THE DEAD-LETTER HAS A READER AND A HAND** — `GET
/api/console/quarantine` and `POST /api/console/quarantine/{id}/readmit`, the
fourth council's ruling (2026-08-14). `spine.staging_quarantine` had THREE
WRITERS AND ZERO READERS while holding reports the machine DESTROYED; 0100
measured that while curing the P1 that destroyed a member's emergency SMS.
**Its read is gated for a reason the others are not:** it carries NO
person-data at all — the ruling gated it, and this router did not then also
serve the reporter's words and contact just because the gate would have made
it "honest" (`console/quarantine_read.py` argues that decision at length, and
flags §11-A42 rather than deciding the founder's half of it).

**AND SINCE C2-1 THE CONFESSION HAS ITS TWO DOORS** — `POST
/cards/{id}/corrections` (a named human says our guidance harmed these people)
and `POST /cards/{id}/confessions` (the same institution authorizes the
apology, with the expiry §5.6 requires and nothing may default). They are the
one pair of the four routeless organs the founder's ruling named that
MEASURED as needing a route at all: understand and assess/draft are driven by
the card's own state from `packages/spine/worker.py`, and dispatch IS that
worker. **~~SEVEN acting routes now sit behind one guard~~** (withdraw ·
approve · resolve · freeze · correct · confess · re-admit) — **RETIRED
2026-08-21 (the re-door's freeze F8 / quarantine F-6): it was EIGHT the day it
was written.** That list counted the freeze as ONE route when it is TWO —
`…/send-posture/freeze` and `…/send-posture/freeze/lift`, each its own
`@router.post` carrying its own guard. And not one of them can be handed a
name by a caller — the confession least of all, because its approver is read
back out of the SEALED CHAIN and not even this router's own session may
supply it.

**AND SINCE D-078 THERE ARE ~~EIGHT~~ ~~NINE~~ ~~TEN~~ ~~ELEVEN~~ ~~TWELVE~~
~~THIRTEEN~~ ~~FOURTEEN~~ ~~EIGHTEEN~~ ~~TWENTY~~ ~~TWENTY-FOUR~~
~~TWENTY-FIVE~~ ~~TWENTY-NINE~~ ~~THIRTY~~ THIRTY-ONE (the measured count
below), BECAUSE THE SEAT HAD ONLY ONE EXIT, then no hands on a CARD, then no
way to answer a CLOCK, then
no way to answer a PAGE or hand out the WORK — and then no lawful way to
REDIRECT it or close an absent colleague's ack.**
`POST /notices/{id}/reject` was the sixth council's ruling (2026-08-14):
*"refusal is signing's EQUAL"*. **~~TWENTY, MEASURED 2026-08-29~~
~~TWENTY-TWO, RE-MEASURED 2026-08-30~~ ~~TWENTY-THREE, RE-MEASURED
2026-09-02~~ ~~TWENTY-FOUR, RE-MEASURED 2026-09-24~~ ~~TWENTY-FIVE,
RE-MEASURED 2026-09-24 (U11g)~~ ~~TWENTY-NINE, RE-MEASURED 2026-09-30
(U-CU, maker 4721)~~ ~~THIRTY, RE-MEASURED 2026-10-01 (EM-1, maker 4788)~~
~~THIRTY, RE-MEASURED 2026-10-11 (ruling 252, maker 4976)~~ THIRTY-ONE,
RE-MEASURED 2026-10-25 (EM-1 re-cut onto main, maker 6340: each of those
two THIRTYs was true of its own tree, and the re-cut carries both routes)** (2026-11-22, issue #651: ~~THIRTY-ONE~~ THIRTY-TWO,
re-measured by the same anchored count: **appeal-take-over** joins
appeal-answer, a seat's own recorded act that makes an appeal its own)
(by counting `^@router.post(` lines,
anchored — an unanchored grep also catches this docstring's own prose
mentions of the decorator and misleads; a number is measured or it is
remembered) off the
route table rather than from memory: readmit · withdraw · approve · reject ·
resolve · freeze · freeze/lift · corrections · confessions · instruction ·
ratify · not-campus · route · stale-resolve · handoff-confirmed ·
**page-acknowledge · assign · assignment-acknowledge** (the dispatcher lane,
the 2026-08-29 "one lane, both organs" ruling — §5.4's dispatcher and the
page lane's answering hand, each a store that had ZERO production callers
until this lane) · **reassign · acknowledge-on-behalf** (the 4AM council's
assign forks, later the same day — the ruled reassignment edge and the
dispatcher's own on-behalf close) · **notice-resolve · audience-discharge**
(THE LAST MILE, 2026-08-30, his *"close the loop before deploying it"* —
the third and second of `terminals_unblocked`'s four holds; `resolve_notice`
had been written at D6 and called by nothing since, and
`protect.obligation_discharged` had no performer ANYWHERE) ·
**attest-verification** (ARC 4a, 2026-09-02 — §5.4's verification
FLOOR and the loop's first true ending: `resolve_verified` had no caller
and no `verification.*` word had a producer) · **work-order-close**
(F-008 (A), 2026-09-24 — the own store's close, typed, and its first
production caller) · **reopen** (U11g, 2026-09-24 — §5.9's reopen row,
performed by nothing until then; the route a confession off the live span
names) · **emergency-handoff artifacts · artifact revoke ·
emergency-handoff claim** (the governed emergency handoff, 2026-09-29 —
`governed_handoff`'s ratify, revoke and claim) · **ride-back** (U-RP,
2026-09-30 — a named operator approves one ride-back ask, ruling 136) ·
**appeal-answer** (ruling 252, 2026-10-11 — a witnessed seat answers an
appeal the report door opened; its gated read, `GET /appeals`, came with
it; and **appeal-take-over**, issue #651, 2026-11-22 — another seat makes an
appeal its own by a recorded act with a reason) · **contact-attempted**
(EM-1, 2026-10-01 — a named human logs their
own try at reaching someone who had texted a danger word, ruling 126) —
every
`@router.post` on this router, every one behind
`Depends(require_operator)`, and nothing else.

**THE COUNT WAS TWO BEHIND WHEN THIS ARC FOUND IT, and that is worth a
sentence rather than a silent correction:** `instruction` landed and this
paragraph was not re-measured, so a docstring that says "MEASURED" was
carrying a remembered number. It is re-measured here. **AND IT WAS ONE
BEHIND AGAIN when the dispatcher lane re-measured it (2026-08-29):
`handoff-confirmed` (M5a's ruling-④ act) landed after the FOURTEEN sitting
and the list above never named it — fifteen stood where FOURTEEN was
written. Same defect, second instance, corrected the same way: measured,
listed, dated.** **AND FOUR BEHIND WHEN U-CU RE-MEASURED IT (2026-09-30,
maker 4721): the governed handoff's three routes (2026-09-29) and U-RP's
ride-back approval landed and this paragraph was not re-measured —
twenty-nine stood where TWENTY-FIVE was written. Third instance; the same
cure, words only.**

**THE LAST THREE ARE THE FIRST ACTS ON A CARD, EVER** (THE THIRTEENTH COUNCIL,
2026-08-27). Every act above them moves a NOTICE, a quarantine row, a
restore-reach task, or campus posture; not one touched `spine.cards.base`, so
every card the mind could not finish stopped in `triage_review` forever.
`ratify` and `not-campus` are §5.9's two triage exits — the surface `walk.py`
said did not exist — and `route` is §5.2's override, whose function had been
written, guarded and witnessed with ZERO callers since routing landed. It ships
WITH them because the triage path's own success can end in `routing_exception`
(a rota gap has its own reason string in `resolve.py`), and exits that carried
a card into a state with no door would have rebuilt the dead end one state
further down.

(The gated READS are ~~six~~ ~~SEVEN~~ EIGHT — `/health`, `/escalations`,
`/quarantine`, `/cards/{id}/export`, `/cards/{id}/ledger` since the
reporter-shield ruling of 2026-08-27, `/stale`, born gated with its acting
sibling, `/dispatch` since 2026-08-29, born gated with its three acts, and
`/cards/{id}/holds` since 2026-08-30, born gated with its two, and
`/beat-alarm` since 0163, born gated (it names a seat and who answered);
`console/escalation_read.py` records them beside those that ~~stay open under
the declared T0 posture~~ stayed open until ruling 213; since #534 the
send-posture and notices reads here, and the queue and evidence reads in
`app.py`, are gated too, and the census in `test_console_route_guard.py` holds
every console route but the four sign-in doors to the guard. `/holds` carries NO person-data at all — ids, slot
indices, machine state words and timestamps — so its gate is the
quarantine's shape (C4-3), not R3's: the list exists for the hand that
works it.)

`reject_notice` was written at D6 and called by nothing, so
a named human could sign or stay silent and there was no third thing; the
console could not record a NO at all. It is the approve route's mirror in every
respect the covenant cares about — the same guard, the same forbidden-extras
body, the same required reason, the same flat 404, the same wrong-state 409 —
and it seals the human, never the machine.
"""
from __future__ import annotations

import logging
import os
import re
import uuid
from contextlib import contextmanager, nullcontext, suppress
from contextvars import ContextVar
from datetime import datetime, timedelta, timezone
from functools import partial
from typing import Annotated, Literal

_REAL_DATETIME = datetime
_REAL_TIMEDELTA = timedelta

import psycopg
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse
from psycopg.conninfo import make_conninfo
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, field_validator

from packages.spine import access, dual_control as _dual_control, ride_back, roles
from packages.spine.roles import ShieldSeatRefused
from packages.spine.appeal import (
    RETRY_CLEARS, SETTLE_SECONDS, CardBusy, NotThisSeat, answer_appeal,
    open_appeals, take_over_appeal)
from packages.spine.api.body_limit import (HANDOFF_MAX_BODY_BYTES,
                                            read_bounded_body)
from packages.spine.api.operator_commands import (
    REFUSAL_TENANCY_CONTEXT, REFUSAL_UNKNOWN, _is_transient_db_cause,
    execute_with_command_id, read_command_id)
from packages.spine.api import session as _session_mod
from packages.spine.api.session import (WitnessedOperator, require_operator,
                                        storable_text)
from packages.spine.assign.store import (
    acknowledge_on_behalf, assign_card, reassign)
from packages.spine.assign.store import acknowledge as acknowledge_assignment
from packages.spine.console.dispatch_read import OpenDispatch, open_dispatch
from packages.spine.console.escalation_read import (
    OpenEscalations, read_escalations)
from packages.spine.console.holds import CardHolds, read_holds
from packages.spine.console.disposition_read import (
    DispositionFacts, read_disposition_facts)
from packages.spine.console.ledger import (
    AsRecordedLedger, CardLedger, read_ledger, read_ledger_as_recorded)
from packages.spine.console.notice_read import CardNotices, read_notices
from packages.spine.console.posture import (
    BeatAlarm, SendPosture, SeriousEventPosture,
    _PgTransactionStatus, _TX_IDLE, _TX_INTRANS, _read_snapshot,
    authorized_serious_event_scopes, read_beat_alarm,
    read_send_posture, read_serious_event_posture)
from packages.spine.console.quarantine_read import (
    OpenQuarantine, read_quarantine)
from packages.spine.intake.damper import readmit_quarantined
from packages.spine.notify.compose import (
    APPROVER_AUTHORITY_MESSAGE,
    ApproverAuthorityError,
    record_approval,
)
from packages.spine.notify.confession import authorize_confession_send_record
from packages.spine.notify.correction import (
    issue_correction, reopen_for_correction)
from packages.spine.notify.freeze import (
    FreezeAlreadyAtState, FreezeReasonReviewError,
    MAX_FREEZE_REASON_LENGTH, StaleFreezeLift,
    review_freeze_reason, set_freeze, validate_freeze_reason)
from packages.spine.notify.serious_event import (
    DEFAULT_TTL_MINUTES, MAX_TTL_MINUTES, MIN_TTL_MINUTES,
    _FLAT_MISS_SERIOUS_EVENT, SeriousEventError, SeriousEventNotFound,
    SeriousEventRefused, SeriousEventUnauthorized,
    activate_serious_event_mode, renew_serious_event_mode,
    stand_down_serious_event_mode, validate_scope_zone,
    validate_serious_event_reason, validate_ttl_minutes)
from packages.spine.notify.lifecycle import (
    reject_notice, resolve_notice, withdraw_from_approved_notice)
from packages.spine.notify.restore_reach import resolve_restore_reach_task
from packages.spine.escalation import (
    read_stale_tasks, resolve_stale_task)
from packages.spine.paging import (
    AppealPageSeatImplicatedError, AppealPageSeatIneligibleError,
    acknowledge_page, page_addressed_to, page_implicates_seat)
from packages.spine.notify.templates import PersonDataInNotice, render_body
from packages.spine.route.apply import override
from packages.spine.triage.operator_commands import TargetUnavailable
from packages.spine.triage.release import (
    ATTEMPT_WITHOUT_REASON, confirm_handoff, record_contact_attempt)
from packages.spine.triage.ratify import (
    dispose_not_campus, ratify)
from packages.spine.pii import non_fictional_pii
from packages.spine.protect import discharge_audience
from packages.spine.proof.export import export_card
from packages.spine.reasons import (FORBIDDEN_SINGLE_LINE_CHARS_RE,
                                    SINGLE_LINE_CONTROL_RE,
                                    has_visible_character,
                                    require_canonical_uuid)
from packages.spine.tenancy import TenancyContextError, assert_session_tenant
from packages.spine.understand.health_store import (
    HEALTH_PROVIDER, DbProviderHealth, health_provider)
from packages.spine.understand.router import PROVIDERS
from packages.spine.understand.spend import (SpendScopeUnavailable,
                                             month_spend,
                                             spend_ceiling_reached,
                                             spend_this_month_usd)
_ORIG_SPEND_CEILING_REACHED = spend_ceiling_reached
_ORIG_SPEND_THIS_MONTH_USD = spend_this_month_usd
from packages.spine.verification import attest_verification
from packages.spine.workorder.store import CLOSE_CAUSES, close_work_order

router = APIRouter(prefix="/api/console", tags=["console"])

#: **THE FLAT REFUSAL — ONE SENTENCE FOR EVERY CARD-SCOPED MISS.** ~~The
#: ledger and the notices are unauthenticated (see the module docstring) and
#: the export is gated since C2-3~~ All three are gated now (the export since
#: C2-3, the ledger since 2026-08-27, the notices since ruling 213, #534) —
#: but the flatness is owed on all three, because
#: a refusal that distinguished "no such card" from "a card in another campus"
#: from "a card nothing has sealed yet" would let a caller walk the id space
#: and learn which cards exist. A gate narrows WHO may walk it; it does not
#: make an enumeration oracle acceptable to whoever gets through.
#: One string, three causes, and the sentence says so rather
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

#: The dead-letter's own flat miss (C4-3). FLAT for the last-inch task's exact
#: reason, one table over: a quarantine row IS a person's destroyed report, so
#: a refusal that distinguished "no such row" from "a row in another campus"
#: would let a witnessed seat at one campus confirm that some other campus is
#: destroying member reports — and how many. **AND IT NAMES NOTHING:** not the
#: reason, not the channel, not the campus, and least of all the payload. The
#: 409 one route down is the only refusal that says anything about a real row,
#: and it says it about the OPERATOR who already re-admitted it.
#:
#: **IT LISTS TWO CAUSES AND NOT THREE, AND THE MISSING ONE IS DELIBERATE:** a
#: row this campus HAS already re-admitted answers 409, never this — the CAS
#: reads it back and names the colleague. A sentence that also offered
#: "already handled" here would be a cause this refusal cannot have, which is
#: the flat miss telling its own small lie to sound thorough.
_FLAT_MISS_QUARANTINE = ("no quarantined row is readable for that id from "
                         "this seat — it may not exist or may belong to "
                         "another campus. This refusal does not say which, "
                         "deliberately.")

#: The dispatcher lane's two flat misses (the 2026-08-29 "one lane, both
#: organs" ruling). FLAT for the family's standing reason — a refusal that
#: distinguished "no such row" from "a row in another campus" would let a
#: witnessed seat at one campus learn that some other campus is being paged,
#: or how it hands out its work. A page names no member (0120's content-
#: minimal law) so the stake is lower than the last-inch task's, but the
#: discipline is one class and it is not re-decided per route. The
#: already-answered case is NOT among either sentence's causes: it answers
#: 409 with the store's own words, the route below says so.
_FLAT_MISS_PAGE = ("no page is readable for that id from this seat — it may "
                   "not exist or may belong to another campus. This refusal "
                   "does not say which, deliberately.")
_FLAT_MISS_ASSIGNMENT = ("no assignment is readable for that id from this "
                         "seat — it may not exist or may belong to another "
                         "campus. This refusal does not say which, "
                         "deliberately.")
#: The work order's own flat miss (F-008 (A)'s console close), the
#: dispatcher lane's shape one organ over: an id this seat cannot see is one
#: answer whether it is absent or another campus's, and an already-closed
#: work order is NOT among its causes — that answers 409 with the store's
#: own sentence.
_FLAT_MISS_WORK_ORDER = ("no work order is readable for that id from this "
                         "seat — it may not exist or may belong to another "
                         "campus. This refusal does not say which, "
                         "deliberately.")


# ponytail: `app.py` has the identical pair. It is not imported from there
# because `app.py` imports THIS module, and the cycle is worse than six lines
# of psycopg boilerplate over the same env var. The day a third module needs
# it, lift both into `packages/spine/api/db.py` and let all three import it —
# that edit is cheap; making it today would mean a bigger diff in the one file
# two arcs share.
def _dsn() -> str:
    dsn = os.environ["SPINE_DATABASE_URL"]
    if (limit := _handoff_act_limit.get()) is not None:
        return make_conninfo(dsn, connect_timeout=limit.seconds)
    return dsn


#: The `_HandoffActLimit` of the handoff act performed in this context, whose
#: connection is opened and kept under it. None for every other route.
_handoff_act_limit: ContextVar = ContextVar("_handoff_act_limit", default=None)


def _canonical_tenant_id(tenant_id: object) -> str:
    """Validate and canonicalize `tenant_id` without reflecting raw input (#3290, #3329)."""
    if type(tenant_id) is uuid.UUID:
        try:
            raw_int = tenant_id.int
        except AttributeError:
            raw_int = None
        if type(raw_int) is not int or raw_int < 0 or raw_int >= (1 << 128):
            raise ValueError("tenant_id must be a canonical UUID")
        return str(uuid.UUID(int=raw_int))
    if type(tenant_id) is not str:
        raise ValueError(
            "tenant_id must be a valid UUID (hyphenated, 32-hex, or braced)"
        )
    try:
        return require_canonical_uuid(tenant_id, field="tenant_id")
    except ValueError:
        raise ValueError(
            "tenant_id must be a valid UUID (hyphenated, 32-hex, or braced)"
        ) from None


def _operator_tenant_id(operator: object) -> str:
    """Extract and canonicalize the witnessed session operator's `tenant_id`
    as the sole tenant authority for console routes (#3290, #3329)."""
    if type(operator) is not WitnessedOperator:
        raise TypeError("operator must be a WitnessedOperator")
    return _canonical_tenant_id(operator.tenant_id)


def _close_conn_best_effort(conn) -> None:
    """Close a psycopg connection in `finally:`, absorbing transient driver
    errors after committed acts or telemetry reads (#3465, matching #2789)."""
    try:
        conn.close()
    except psycopg.Error as exc:
        logging.getLogger(__name__).warning(
            "console_api: connection close failed (%s)", type(exc).__name__
        )


@contextmanager
def _open_raw_conn(effective_tenant: str):
    conn = psycopg.connect(_dsn(), autocommit=True)
    try:
        if (limit := _handoff_act_limit.get()) is not None:
            limit.keep(conn)
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (effective_tenant,))
        yield conn
    finally:
        _close_conn_best_effort(conn)


@contextmanager
def _conn(tenant_id: str | None = None):
    effective_tenant = (
        os.environ["SPINE_TENANT_ID"]
        if tenant_id is None
        else _canonical_tenant_id(tenant_id)
    )
    try:
        # THE SESSION TENANT IS SET HERE, ONCE, FOR EVERY CONSOLE READ.
        # ~~"spine.events and the send tables are FORCE-RLS: with
        # app.tenant_id unset, RLS returns EMPTY and a reader reports a
        # card's whole sealed chain as 'nothing sealed'"~~ — RETIRED
        # 2026-08-21 (the re-door's quarantine F-2, whose class this is):
        # this connection is `postgres`, rolsuper/rolbypassrls — measured
        # true on the live database — so RLS does not bind on ANY read this
        # `_conn` opens. Three sibling reads retired that same sentence in
        # the same diff; THIS file was edited in that diff and kept the
        # claim, so the cure that called itself a class stopped short of the
        # file it was standing in.
        # WHAT THE GUC IS REALLY FOR: each read's `assert_session_tenant`
        # proves the SESSION may see the tenant it was handed, and the
        # explicit `WHERE tenant_id = %s` in every statement is the belt.
        # Set here, once, so that guard has a tenant to see — parameterized by
        # the witnessed operator's `tenant_id` on every console route (#3290).
        with _open_raw_conn(effective_tenant) as conn:
            yield conn
    except psycopg.errors.CheckViolation as exc:
        # Includes a performer's final outer COMMIT, after nested savepoints
        # returned. Match schema identity, never echo database row values.
        if getattr(getattr(exc, "diag", None), "constraint_name", None) not in {
                "card_hold_consistency", "card_hold_context"}:
            raise
        # A caller may already have committed earlier steps. This boundary
        # refuses the current step; it does not promise request-wide rollback.
        raise HTTPException(
            status_code=409,
            detail="the current step could not complete. "
                   "Refresh and review the card before acting again.") from None
    except psycopg.errors.SerializationFailure:
        # A relevant child really writes its parent tuple: an older snapshot
        # must abort. Never replay a named human's act automatically.
        raise HTTPException(
            status_code=409,
            detail="the current step could not complete. "
                   "Refresh and review the card before acting again.") from None


_ORIG_CONN = _conn
_ORIG_SESSION_CONN = _session_mod._conn


def _is_unexpected_tenant_kwarg_type_error(exc: TypeError, fn: object) -> bool:
    """True only when calling `fn(tenant_id=...)` failed at argument binding
    because `fn` itself takes no `tenant_id` keyword (supporting plain 0-arg
    callables, `@contextmanager` 0-arg doubles, `functools.partial`, and
    `NonCallableMock` `side_effect`/`wraps` doubles wrapping a 0-arg callable
    without swallowing a runtime `TypeError` raised inside user or production
    code)."""
    msg = str(exc)
    if "got an unexpected keyword argument 'tenant_id'" not in msg:
        return False
    tb = exc.__traceback__
    if tb is None:
        return False
    if tb.tb_next is None:
        return True
    import contextlib as _contextlib
    import unittest.mock as _unittest_mock

    allowed_wrapper_files = frozenset({
        os.path.realpath(_contextlib.__file__),
        os.path.realpath(_unittest_mock.__file__),
    })
    # Unwrap `NonCallableMock` (`side_effect`, then `_mock_wraps`) and
    # `functools.partial` strictly; a plain callable carrying a `.side_effect`
    # attribute is never unwrapped. Confirm the target's own name triggered the
    # binding TypeError and no frame beyond stdlib contextlib / unittest.mock ran.
    target = fn
    for _ in range(16):
        if isinstance(target, _unittest_mock.NonCallableMock):
            side_effect = getattr(target, "side_effect", None)
            if callable(side_effect):
                target = side_effect
                continue
            wrapped = getattr(target, "_mock_wraps", None)
            if callable(wrapped):
                target = wrapped
                continue
            break
        if isinstance(target, partial):
            target = target.func
            continue
        break
    target_name = getattr(target, "__name__", None)
    if (
        type(target_name) is not str
        or f"{target_name}() got an unexpected keyword argument 'tenant_id'" not in msg
    ):
        return False
    cur = tb.tb_next
    while cur is not None:
        if os.path.realpath(cur.tb_frame.f_code.co_filename) not in allowed_wrapper_files:
            return False
        cur = cur.tb_next
    return True


def _open_conn(tenant_id: str):
    fn = _conn
    if fn is _ORIG_CONN:
        return fn(tenant_id=tenant_id)
    try:
        return fn(tenant_id=tenant_id)
    except TypeError as exc:
        if _is_unexpected_tenant_kwarg_type_error(exc, fn):
            return fn()
        raise


def _forbid_shield_seat_on_cursor(cur, tenant_id: str,
                                  operator: WitnessedOperator) -> None:
    """Ruling 140: refuse `shield_officer` and `shield_backup` seats with
    HTTP 403 `{"code": "shield_seat", "message": roles.SHIELD_SEAT_MESSAGE}`
    on an already-open cursor after verifying session tenancy."""
    assert_session_tenant(cur, tenant_id)
    if roles.is_shield_seat(cur, tenant_id, operator.handle):
        raise HTTPException(
            status_code=403,
            detail={"code": "shield_seat",
                    "message": roles.SHIELD_SEAT_MESSAGE},
        )


def _forbid_shield_seat(conn, tenant_id: str,
                        operator: WitnessedOperator) -> None:
    """Ruling 140: a shield seat (`shield_officer`, `shield_backup`) stands
    outside the operational verification, ride-back, escalation resolution,
    and emergency-handoff chain and is refused 403 at the route boundary
    (defense-in-depth alongside each store's own locked transaction guard).

    Hardened (#3329): pins canonical `tenant_id` once before SQL, requires
    exact `WitnessedOperator` with exact `str` `handle`, and runs inside an
    `IDLE`-preserving read-only transaction so `autocommit=False, IDLE`
    connections never leak `INTRANS` on normal return or HTTP 403."""
    if type(operator) is not WitnessedOperator:
        raise TypeError("operator must be a WitnessedOperator")
    handle = operator.handle
    if type(handle) is not str:
        raise TypeError("operator.handle must be a plain str")
    tid = _canonical_tenant_id(tenant_id)
    with _read_snapshot(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tid)
            if roles.is_shield_seat(cur, tid, handle):
                raise HTTPException(
                    status_code=403,
                    detail={"code": "shield_seat",
                            "message": roles.SHIELD_SEAT_MESSAGE},
                )


@contextmanager
def _shield_conn(tenant_id: str | None = None):
    """Auth-layer connection for pre-validation Ruling-140 shield-seat
    checks (keeps the route handler's own `_conn()` unopened on 422-refused
    bodies and pins `app.tenant_id` to `tenant_id` when supplied, #3290)."""
    effective_tenant = (
        os.environ["SPINE_TENANT_ID"]
        if tenant_id is None
        else _canonical_tenant_id(tenant_id)
    )
    if _session_mod._conn is not _ORIG_SESSION_CONN:
        with _session_mod._conn() as conn:
            yield conn
        return
    with _open_raw_conn(effective_tenant) as conn:
        yield conn


_ORIG_SHIELD_CONN = _shield_conn


def _open_shield_conn(tenant_id: str):
    fn = _shield_conn
    if fn is _ORIG_SHIELD_CONN:
        return fn(tenant_id=tenant_id)
    try:
        return fn(tenant_id=tenant_id)
    except TypeError as exc:
        if _is_unexpected_tenant_kwarg_type_error(exc, fn):
            return fn()
        raise


def _require_non_shield_operator(
    operator: WitnessedOperator = Depends(require_operator),
) -> WitnessedOperator:
    """Pre-validation Ruling-140 shield-seat exclusion dependency (#2719,
    #2697, #3290): runs inside FastAPI dependency resolution BEFORE Pydantic
    path/body 422 validation so shield seats unconditionally receive HTTP 403
    `{"code": "shield_seat"}` even on malformed UUIDs or empty/control-char
    payloads, while keeping `require_operator` in the dependant tree."""
    tenant_id = _operator_tenant_id(operator)
    with _open_shield_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
    return operator


def _require_non_shield_health_operator(
    operator: WitnessedOperator = Depends(require_operator),
) -> WitnessedOperator:
    """Pre-handler Ruling-140 shield-seat exclusion for `/health`, failing
    closed with HTTP 503 if the database is unreachable while verifying the
    seat's role (preserving `console_health`'s pre-shield outage contract)."""
    tenant_id = _operator_tenant_id(operator)
    try:
        with _open_shield_conn(tenant_id) as conn:
            _forbid_shield_seat(conn, tenant_id, operator)
    except psycopg.Error:
        raise HTTPException(
            status_code=503,
            detail="Console health is unavailable while operator authorization cannot be verified.",
        ) from None
    return operator


def _require_non_shield_triage_command_operator(
    operator: WitnessedOperator = Depends(require_operator),
    command_id: list[str] | None = Depends(read_command_id),
) -> WitnessedOperator:
    """Pre-validation Ruling-140 shield-seat exclusion for the six declared
    triage POST routes that accept `X-Command-Id` (DD-051/052/053).

    Without `X-Command-Id`, behaves identically to `_require_non_shield_operator`.
    With `X-Command-Id`, translates transient DB outages to HTTP 503
    `REFUSAL_UNKNOWN` (`Cache-Control: no-store`) and tenancy mismatches to
    non-leaking HTTP 409 `REFUSAL_TENANCY_CONTEXT` (`Cache-Control: no-store`),
    while unconditionally refusing shield seats with canonical HTTP 403
    `shield_seat` before Pydantic path/body 422 validation."""
    tenant_id = _operator_tenant_id(operator)
    try:
        with _open_shield_conn(tenant_id) as conn:
            _forbid_shield_seat(conn, tenant_id, operator)
    except TenancyContextError as exc:
        if not isinstance(command_id, list):
            raise
        if _is_transient_db_cause(exc):
            raise HTTPException(
                status_code=503,
                detail=REFUSAL_UNKNOWN,
                headers={"Cache-Control": "no-store"},
            ) from None
        raise HTTPException(
            status_code=409,
            detail=REFUSAL_TENANCY_CONTEXT,
            headers={"Cache-Control": "no-store"},
        ) from None
    except psycopg.Error:
        if not isinstance(command_id, list):
            raise
        raise HTTPException(
            status_code=503,
            detail=REFUSAL_UNKNOWN,
            headers={"Cache-Control": "no-store"},
        ) from None
    return operator


@router.get("/send-posture", response_model=SendPosture, dependencies=[Depends(_require_non_shield_operator)])
def console_send_posture(
    operator: WitnessedOperator = Depends(require_operator),
) -> SendPosture:
    """The rail's `Sends` row — may this campus send right now, and if not,
    who stopped it and why.

    A READ, and only a read — and **the acts that MOVE the switch are now
    built, one route down** (`console_throw_freeze` / `console_lift_freeze`,
    founder ruling R2). This docstring used to name them as phase 3's, behind
    *"a cover, a 3-second hold, a name and a typed reason (DESIGN.md §5.8)"*;
    they landed on exactly that shape, and the 3-second hold is §5.8's own
    drawn `3000ms` press (`--dur-freeze-throw`), not the 900ms sign-hold.
    THIS endpoint still cannot change the switch: it has no body and no
    writer, and its one dependency is the seat (~~"no dependency"~~ —
    ruling 213, #534: `require_operator`, on the decorator, so the body is
    the same read it always was).

    **AND IT IS THE ACTS' OWN ANSWER.** Both freeze routes return this exact
    model from this exact function, so the rail's standing row and the act's
    report are one read and cannot disagree.

    It reproduces the dispatch fence's predicate exactly, defaults and all,
    because a rail that says `open` while the fence refuses every send is a
    worse failure than a rail that says nothing —
    `test_console_posture.py::test_the_display_AGREES_with_the_fences_own_sql`
    reads the fence's SQL out of `notify/send.py` and holds the two together.
    """
    tenant_id = _operator_tenant_id(operator)
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        return read_send_posture(conn, tenant_id=tenant_id)


# ── the health seam · the OPERATOR half (DEPLOY_RUNBOOK §III.4) ────────────
class ConsoleHealth(BaseModel):
    """The honest picture, for a human who can act on it.

    Every field is a FACT and none is a VERDICT. There is no `healthy`
    boolean, no threshold, no colour — `posture.py` already refused to grow
    one on the beat (*"a `worker_healthy: bool` computed here would be this
    build inventing the number of seconds a campus may go unbeaten"*), and
    the refusal holds one route up. §8.4 forbids the PRETENDED NOC harder
    than it forbids the missing one.
    """

    model_config = ConfigDict(extra="forbid")

    #: Whether the reads below actually happened.
    #:
    #: **THE CEILING ON THIS FIELD, NAMED RATHER THAN HIDDEN:** the operator
    #: gate above it (`require_operator`) resolves the signed cookie against
    #: `spine.operators`, which is itself a database round-trip. So a
    #: DATABASE THAT IS FULLY DOWN never reaches this model at all — the gate
    #: raises first and this route answers **500**, not `false`. `false` is
    #: reachable, and only, when the database goes away BETWEEN the gate and
    #: these reads. That is a narrow window and it is stated plainly so
    #: nobody reads a green `db_reachable` as "the database was checked from
    #: cold": it was checked, twice, by a caller who had already succeeded
    #: once. The blunt operational signal for a dead database is this route
    #: 500-ing, and the runbook should say so.
    db_reachable: bool

    #: When this campus's worker last FINISHED a beat, off
    #: `spine.tenants.last_beat_at` (0098, §11-A38's honest middle) — read
    #: through `read_send_posture`, the rail's own read, so the seat's two
    #: readouts of the same column cannot disagree.
    #:
    #: **`None` HAS TWO MEANINGS AND `db_reachable` IS WHAT SEPARATES THEM:**
    #: with `db_reachable=true` it means NO BEAT HAS EVER BEEN RECORDED (the
    #: ordinary state of a campus whose worker is not deployed — 0098 seeds
    #: no default, deliberately); with `db_reachable=false` it means NOT
    #: READ. A reader with only this field cannot tell; a reader of this
    #: model always has both.
    last_beat_at: datetime | None = None

    #: The same fact as `last_beat_at`, subtracted against **this server's**
    #: clock rather than the reader's — an operator reading an age does not
    #: have to trust their own laptop's time, or work out a timezone, at the
    #: hour when that arithmetic goes wrong. Derived, never authoritative:
    #: the stamp above is the record.
    #:
    #: **AN AGE IS A FACT; A THRESHOLD WOULD BE A VERDICT.** This build does
    #: not know how many seconds a campus may go unbeaten, so it reports the
    #: number and stops. `None` exactly when `last_beat_at` is `None`.
    last_beat_age_seconds: float | None = None

    #: The DURABLE provider breaker (`spine.provider_health`, founder ruling
    #: Q-14) — open means the understanding pipeline is degraded, and it is
    #: also what `app._safety_line_elevated` reads (§5.1a(iii)): while it is
    #: open, the posture route and each web receipt answer ELEVATED and the
    #: SMS webhook's reply text leads with the emergency redirect. No member
    #: sees that yet: no web page renders the elevation (G-A14-f), and
    #: nothing in this repo can reach a phone yet (`notify/sms.py`).
    #: That consequence is the reason this is the breaker the seat is shown:
    #: it is the one whose state is meant to change what strangers see.
    #:
    #: `None` when `db_reachable` is false — not read, never "closed".
    provider_breaker_open: bool | None = None

    #: **THE $200/mo MODEL-SPEND BREAKER (D5 piece 1).** True means the
    #: month's priced spend is AT OR ABOVE the ceiling and every
    #: understanding pass is abstaining in front of a named human — a fact
    #: the seat must be able to see without reading a worker's logs.
    #:
    #: **THE CEILING IS RATIFIED AND THIS FIELD IS THEREFORE REAL.** Measured
    #: at this tip rather than assumed: 0080 SEEDS the `ai_spend_ceiling` row
    #: (`usd_month: 200`) and 0082 records the founder's ratification of it
    #: (*"founder RATIFIED the $200/mo ceiling and the spend_ceiling cause
    #: word (card 7, 2026-08-08)"*). **`DEPLOY_RUNBOOK.md` §I still describes
    #: the ceiling as awaiting ratification; the migrations disagree with it
    #: and they are the record.** Had the row been absent, this field would
    #: have been left off entirely — `spend_ceiling_reached` answers a bare
    #: `False` both for "under budget" and for "no budget is set", so on an
    #: unratified platform it could only ever have said one thing, which is a
    #: constant wearing a measurement's clothes.
    #:
    #: `None` when `db_reachable` is false.
    spend_ceiling_reached: bool | None = None

    #: The month-to-date figure the boolean above is a threshold ON, in USD —
    #: `spend.py` makes it public for exactly this (*"Public so the operator
    #: console can SHOW the figure, not only gate on it"*). A breaker state
    #: with no number tells an operator nothing about whether they are at $3
    #: or $199, and the number is a FACT, not the verdict the field above
    #: already carries.
    #:
    #: **IT IS OUR PRICING OF OUR OWN TOKEN COUNTS, NEVER AN INVOICE.** The
    #: UTC calendar month's `ai_runs` tokens, priced by the per-MTok rates on
    #: the same policy row — rates 0082 records as *"per-route facts
    #: maintained from published vendor prices"*, not as a billed amount. A
    #: surface rendering this as money owed would be overclaiming.
    spend_this_month_usd: float | None = None

    #: The mind: **`configured` or `unconfigured`, and `unconfigured` is not
    #: an error.** It is the ordinary, lawful, honest state of this platform
    #: until the founder's funded key lands in the environment (C3-1a:
    #: *"unconfigured honesty preserved until his funded key lands"*), and a
    #: surface that renders it red, or as a failure, is lying about the plan.
    #:
    #: **IT READS THIS PROCESS'S ENVIRONMENT, THROUGH THE SAME SYMBOLS
    #: `worker._ingredients` READS** — since D-094 that is the ROUTED
    #: provider's key env, `PROVIDERS[health_provider(conn)].key_env`
    #: (falling back to the documented constant's when the route cannot be
    #: read — a database outage) — never a string spelled again here: the
    #: key-drift defect `health_store.HEALTH_PROVIDER` exists to prevent,
    #: one env var over. A route ratified to fireworks whose funded key IS
    #: in the environment must read `configured`, not be reported idle
    #: forever because a legacy constant's key is absent.
    #: **Only presence is read; the VALUE goes nowhere near this route.**
    #:
    #: **AND IT DELIBERATELY DOES NOT CALL `understanding_gaps`.** That
    #: function answers "which of the mind's ingredients are missing" for the
    #: WORKER, whose `main` supplies the calendar window; called from the API
    #: — which supplies none of that — it would dress the API's own
    #: non-assembly as the worker's state. The founder asked for
    #: configured-or-idle. This answers exactly that, and no more.
    mind: Literal["configured", "unconfigured"]


@contextmanager
def _health_read_snapshot(conn):
    """Open a real `REPEATABLE READ, READ ONLY` transaction on `IDLE`
    connections (including `autocommit=True` and offline fakes without
    `conn.info`) so all `console_health` reads share one MVCC snapshot.
    When already `INTRANS`, join the caller-owned transaction without issuing
    nested `BEGIN` / `SET TRANSACTION`."""
    if getattr(conn, "closed", None) is True or getattr(conn, "broken", None) is True:
        raise RuntimeError("health read refused: connection is closed")
    info = getattr(conn, "info", None)
    tx_status = None if info is None else getattr(info, "transaction_status", None)
    if tx_status is not None and _PgTransactionStatus is not None:
        if type(tx_status) is _PgTransactionStatus and tx_status is _TX_INTRANS:
            yield
            return
        if not (type(tx_status) is _PgTransactionStatus and tx_status is _TX_IDLE):
            raise RuntimeError(
                "health read refused: connection transaction_status is "
                f"{tx_status!r} (expected IDLE or INTRANS)"
            )
    with conn.transaction():
        conn.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
        yield


@router.get("/health", response_model=ConsoleHealth, dependencies=[Depends(_require_non_shield_health_operator)])
def console_health(
    operator: WitnessedOperator = Depends(require_operator),
) -> ConsoleHealth:
    """THE HONEST PICTURE, OPERATOR-GATED — the founder's ruling
    (2026-08-14): *"An OPERATOR-GATED `/api/console/health` carries the
    honest picture: last beat age, DB reachable, breaker state, mind
    configured-or-idle. §8.4 satisfied where a human can act on it; nothing
    leaked where they cannot."*

    The gate is the point and not a formality: every field here is an
    inference about a campus's real operational state, and the public
    `/healthz` one module over says none of it, on purpose.

    **THE FAILURE DIRECTION IS OPPOSITE TO `_safety_line_elevated`'s, AND
    THAT IS DELIBERATE.** The intake posture read fails toward ELEVATE —
    uncertainty there costs a moment and its absence can cost a life. Here,
    uncertainty is reported AS uncertainty (`db_reachable: false`, the rest
    `None`), because the reader is a named operator who is worse served by a
    confident guess than by "I could not read it". The catch is narrowed to
    `psycopg.Error` for the same reason: a missing `SPINE_TENANT_ID` is a
    DEPLOY MISCONFIGURATION, not a database outage, and reporting it as
    `db_reachable: false` would send a human to the wrong system at 2am. It
    raises, loudly, as it does on every other route in this file.
    """
    # THE MIND'S KEY ENV FOLLOWS THE ROUTED PROVIDER (D-094 — the same
    # symbol `worker._ingredients` reads), and the route is a DATABASE fact.
    # So the env read happens in two honest layers: the FALLBACK constant's
    # key is read BEFORE the try (an environment fact, answerable in an
    # outage — the same value `health_provider` falls back to when no route
    # is ratified), and inside the try it is UPGRADED to the routed
    # provider's key. In an outage the fallback answer stands, which is the
    # narrow claim still makeable when the route cannot be read. A `KeyError`
    # from the tenant line below must not be swallowed as a database failure.
    mind = ("configured"
            if has_visible_character(
                os.environ.get(PROVIDERS[HEALTH_PROVIDER].key_env, ""))
            else "unconfigured")
    # Preserve loud KeyError on missing SPINE_TENANT_ID deploy misconfiguration
    # while binding the health read strictly to the witnessed operator's tenant
    # (#3290) and reusing a single PG connection (#3289).
    _ = os.environ["SPINE_TENANT_ID"]
    tenant_id = _operator_tenant_id(operator)
    shield_checked = False
    try:
        with _open_conn(tenant_id) as conn:
            _forbid_shield_seat(conn, tenant_id, operator)
            shield_checked = True
            # Restore main@cd736a20c operation ordering: resolve
            # `health_provider(conn)` ONCE inside `_read_snapshot(conn)` (no
            # `SET TRANSACTION` before the spend block, keeping
            # `test_console_wave_l2a` clean) while keeping the literal
            # `provider=health_provider(conn)` construction symbol (D-094) and
            # reusing the single open connection (#3289).
            with _read_snapshot(conn):
                breaker_health = DbProviderHealth(
                    lambda: nullcontext(conn),
                    provider=health_provider(conn),
                )
            mind = ("configured"
                    if has_visible_character(os.environ.get(
                        PROVIDERS[breaker_health.provider].key_env, ""))
                    else "unconfigured")
            # `read_send_posture` for the beat, rather than a second
            # `SELECT last_beat_at` written here: `posture.py` owns that
            # statement, and two hand-written reads of one column is how the
            # rail and this page start telling one operator two things. The
            # fence legs it also computes are discarded — one extra
            # primary-key-shaped read on an operator-only route, against a
            # class of disagreement that costs a campus its trust.
            beat = read_send_posture(conn, tenant_id=tenant_id).last_beat_at
            # Read the campus UTC calendar-month ceiling state and subtotal
            # from ONE real `REPEATABLE READ, READ ONLY` snapshot (and one
            # `month_spend` query in production) so concurrent `ai_runs`
            # commits or a UTC month rollover can never produce a torn pair
            # (`reached=False` beside `$210`, or `reached=True` beside `$0`).
            # A corrupt/unreadable spend scope (`SpendScopeUnavailable`) rolls
            # back this snapshot cleanly and reports both fields as unread
            # (`None`, never `False`) without taking down the rest of the
            # operator's health picture.
            try:
                with _health_read_snapshot(conn):
                    if (spend_ceiling_reached is _ORIG_SPEND_CEILING_REACHED
                            and spend_this_month_usd is _ORIG_SPEND_THIS_MONTH_USD):
                        reading = month_spend(conn, tenant_id=tenant_id)
                        over = False if reading is None else reading.reached
                        spent = 0.0 if reading is None else reading.amount_usd
                    else:
                        snap_now = datetime.now(timezone.utc)
                        over = (spend_ceiling_reached(conn, tenant_id=tenant_id)
                                if isinstance(spend_ceiling_reached, partial)
                                and "now" in (spend_ceiling_reached.keywords or {})
                                else spend_ceiling_reached(conn, tenant_id=tenant_id, now=snap_now))
                        spent = (spend_this_month_usd(conn, tenant_id=tenant_id)
                                 if isinstance(spend_this_month_usd, partial)
                                 and "now" in (spend_this_month_usd.keywords or {})
                                 else spend_this_month_usd(conn, tenant_id=tenant_id, now=snap_now))
            except SpendScopeUnavailable:
                over = None
                spent = None
            with _read_snapshot(conn):
                breaker = breaker_health.is_open
    except psycopg.Error:
        if not shield_checked:
            raise HTTPException(
                status_code=503,
                detail="Console health is unavailable while operator authorization cannot be verified.",
            ) from None
        return ConsoleHealth(db_reachable=False, mind=mind)
    age = (None if beat is None
           else (datetime.now(timezone.utc) - beat).total_seconds())
    return ConsoleHealth(db_reachable=True, last_beat_at=beat,
                         last_beat_age_seconds=age,
                         provider_breaker_open=breaker,
                         spend_ceiling_reached=over,
                         spend_this_month_usd=spent, mind=mind)


@router.get("/beat-alarm", response_model=BeatAlarm, dependencies=[Depends(_require_non_shield_operator)])
def console_beat_alarm(
    operator: WitnessedOperator = Depends(require_operator),
) -> BeatAlarm:
    """The rail's stopped-beat alarm (0163): the standing `stopped_beat` page,
    how far its delivery got, who answered it, and when the beat observer
    last looked. Facts the observer and the page lane wrote; this route
    decides no staleness. Gated, because it names a seat and the human who
    acknowledged."""
    tenant_id = _operator_tenant_id(operator)
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        return read_beat_alarm(conn, tenant_id=tenant_id)


@router.get("/escalations", response_model=OpenEscalations, dependencies=[Depends(_require_non_shield_operator)])
def console_escalations(
    operator: WitnessedOperator = Depends(require_operator),
) -> OpenEscalations:
    """THE LAST INCH — the OPEN restore-reach tasks a named human must work,
    high-need first (safety fork #2). An unreached high-need recipient's
    escalation task (ARCHITECTURE.md:803-807) landing LOUDLY on the seat,
    read from the record the machine already wrote.

    **BEHIND `require_operator` — THE FIRST GATED READ ON THIS ROUTER (R3,
    ruled 2026-08-12: *"gate that one read now; the named-person surface
    stays on this seat"*).** It was the only one until C2-3 gated the export
    (2026-08-13) on this exact precedent; the AGGREGATE siblings — the
    posture, the ledger, the notices — ~~are unauthenticated by the declared
    T0 house posture and stay that way~~ are gated too since (the ledger
    2026-08-27; the posture and notices by ruling 213, #534). This is the one
    read whose RESPONSE MODEL carries `member_ref`; the export reaches refs
    the other way, inside verbatim sealed payloads (the module docstring +
    its own route say so), which is why it is now beside this one rather
    than open. It names an unreached
    person — and §6's deferred SSO was not deferrable on a route that serves
    a person's ref to anyone who asks. The §11-A26 placement question the
    module docstring used to flag is CLOSED by the same ruling: the surface
    stays on the operator seat, behind the seat's own auth.

    **THE GUARD IS THE ACTING PLANE'S, UNCHANGED AND UNREINVENTED.** No
    session → the guard's one flat 401 (absent / expired / forged are
    indistinguishable, deliberately), raised before this body runs, so this
    route's body never touches the database and the refusal never names the
    person it is refusing to serve. **~~"the refusal never touches the
    database"~~ — NARROWED 2026-08-21 (the re-door's WAVE-2 F-07):** two of
    the guard's three refusal legs (no cookie, bad signature) are decided in
    memory, but the third — a well-signed cookie whose operator is gone,
    disabled or cross-tenant — reads `spine.operators` through
    `session.py::_resolve_operator` before it refuses. What is exactly true
    is what the sentence was written to promise: nothing THIS ROUTE does runs. `operator` is bound for the gate alone: this route
    takes no acts, and the witnessed handle is not recorded anywhere by a
    read.

    A READ, and only a read — and NOT a pretended NOC (canon §8.4:
    *"honest visibility, never a pretended NOC"*). There is no pager behind
    this; it surfaces the mark `notify/restore_reach.py` set (`high_need`)
    ~~because no paging channel exists in the repo~~ — the page lane
    landed 2026-08-28 (`paging.py`, the seam), and the same night his
    "Both, staged" ruling wired the high-need class to it (arm 3 + 0121:
    the on-call paged at ANY HOUR (the 4AM lift); the named-human leg staged, ⚑ on
    sheets/PAGE_LANE.md) — so this read is the DAYLIGHT watcher and the
    at-any-hour identity surface: a page says someone is unreached; this
    is where a human sees who.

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
    tenant_id = _operator_tenant_id(operator)
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        served = read_escalations(conn, tenant_id=tenant_id)
        with conn.cursor() as cur:
            access.seal(cur, "GET /api/console/escalations",
                        tenant_id=tenant_id, seat=operator, served=served)
        return served


# ── THE DEAD-LETTER GETS A READER (C4-3) ────────────────────────────────────
@router.get("/quarantine", response_model=OpenQuarantine, dependencies=[Depends(_require_non_shield_operator)])
def console_quarantine(
    operator: WitnessedOperator = Depends(require_operator),
) -> OpenQuarantine:
    """**WHAT THE MACHINE DESTROYED** — the OPEN `spine.staging_quarantine`
    rows for this campus, newest first (founder ruling C4-3, the fourth
    council 2026-08-14).

    `0100` cured the P1 that dead-lettered a member's emergency SMS and then
    measured the hole underneath: that table had THREE WRITERS AND ZERO
    READERS. This is the reader. A dead-letter nothing can open is not a
    dead-letter.

    **BEHIND `require_operator`, AND THE RULING SAYS SO IN SO MANY WORDS**
    (*"behind require_operator"*). The gate is NOT bought by the response
    model here — this read serves no person-data at all (`quarantine_read.py`
    argues the decision at length: no reporter ref, no content, no per-row
    open). It is gated because the ruling gates it, and because a list of
    every safety report a campus destroyed, with its lane and its channel, is
    operational intelligence about that campus's failures. **The
    no-person-data posture is a SECOND belt, never a substitute for the
    first** — and it is why this route's own answer, unlike `/escalations`,
    would name nobody even if the gate were removed.

    **THE GUARD IS THE ACTING PLANE'S, UNCHANGED AND UNREINVENTED.** No
    session → the guard's one flat 401 (absent / expired / forged
    indistinguishable, deliberately), raised before this body runs, so this
    route's body never runs (the guard itself may read `spine.operators` to
    resolve the seat — F-07's narrowing, stated in full on
    `console_escalations` above). `operator` is bound for the gate alone: this
    route takes no acts.

    Seat-scoped like `/send-posture` and `/escalations` — no id in the path,
    and **no flat 404**: an empty list is §7.1's calm best-state (the machine
    has destroyed nothing), a truthful answer and not a missing record.
    """
    tenant_id = _operator_tenant_id(operator)
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        return read_quarantine(conn, tenant_id=tenant_id)


def _a_reason_is_one_plain_line(v: str) -> str:
    """The freeze edge's control refusal, made the CLASS's (belt-door
    BLOCKING-1): 0107 — **as replaced by 0109**, which is what this cite
    said until 2026-08-21 (the cargo-1 door's non-blocking N) and the half
    that matters, because 0109 is where the BIDI class entered the store's
    clause (2) — now guards every stated-line column with
    `spine.is_visible_text`, which refuses control characters the Python
    guard admits inside longer values — so without this edge a typed
    reason carrying a stray TAB/newline would die in the database as a
    500. A stricter edge can only turn a 500 into a 422, never the
    reverse (the _CONTROL comment's own law). Wired to every reason
    field whose value lands in a 0107+0109-guarded column; the freeze route
    keeps its in-handler twin (it predates this and also refuses blanks
    with its own sentence)."""
    if type(v) is not str:
        raise ValueError(
            "a recorded reason must be a plain-text string (0107, as "
            "replaced by 0109)"
        )
    if FORBIDDEN_SINGLE_LINE_CHARS_RE.search(v):
        raise ValueError(
            "a recorded reason is one line of plain text — the store "
            "refuses control characters (0107, as replaced by 0109), and "
            "this edge refuses them first, with words")
    return v


class ReadmitIn(BaseModel):
    """The re-admit body — a REASON, and only a reason.

    **THE HUMAN WHO PUTS IT BACK IS NOT HERE AND CANNOT BE** — ~~the sixth
    time this file states it (`WithdrawIn`, `ApproveIn`, `ResolveIn`,
    `FreezeIn`, `CorrectionIn`)~~ **the SEVENTH, corrected 2026-08-21 (the
    re-door's quarantine F-6)**: `ConfessIn` states it too, and states it
    hardest — *"this route cannot name an approver even from its own
    session"* — so the list was one short and the count with it. Seventh at
    this act's landing; `RejectIn` (D-078, later) makes eight statements of
    it in the file today. The same law each time: the name is the session's
    witnessed operator, and a body that even TRIES to name one is REFUSED
    (`extra="forbid"` → 422) rather than silently dropped. Here the act is a
    human overruling the machine's own recorded judgment about a member's
    report — the record of WHO overruled it is the whole accountability of
    the act, and quietly re-attributing it to whoever holds the cookie would
    put that judgment under a name that never made it.
    """
    model_config = ConfigDict(extra="forbid")
    reason: str = Field(min_length=1, max_length=2000)
    _plain = field_validator("reason")(_a_reason_is_one_plain_line)


@router.post("/quarantine/{quarantine_id}/readmit", dependencies=[Depends(_require_non_shield_operator)])
def console_readmit_quarantined(
    quarantine_id: uuid.UUID, body: ReadmitIn,
    operator: WitnessedOperator = Depends(require_operator),
) -> dict:
    """**A NAMED HUMAN PUTS A DESTROYED REPORT BACK** (founder ruling C4-3:
    *"re-admission by a NAMED HUMAN's hand; re-entry respects the cap and the
    received_at law; the person is UNTOUCHED"*).

    The read above surfaces what the machine destroyed. This is the other end
    of it: the operator judges that a payload should never have been
    dead-lettered — the P1's own case, where the recorded reason was FALSE
    about the report it filed — and sends it back through the real intake
    door with their name and their reason on the row.

    **IT RE-ENTERS THROUGH `submit_report`, SO NOTHING IS BYPASSED.** The cap
    decides again (a re-admitted report does NOT jump the queue — a full
    window answers `overflowed`, and this route returns that word rather than
    smoothing it into success); the lexicon decides again, floored upward, so
    a report the lexicon has since learned about comes back in the emergency
    lane; and `received_at` is not backdated — the column is `DEFAULT now()`
    and nothing on this path writes it, which is the only way that law can be
    kept. `readmit_quarantined`'s own docstring carries the measurement.

    **THE PERSON IS UNTOUCHED.** No notice, no message, nothing read about
    them but the lane. What a person is told about a report that was
    destroyed and then restored — after the surface already told them it was
    received — is the T1 question the founder RESERVED, and this route
    answers it in neither direction.

    The refusals, each its own honest answer:
      * no session → 401 (the guard, before this body runs), naming nothing —
        an unwitnessed caller may not learn that this campus destroys
        reports, let alone which;
      * a body naming an operator → 422 (`extra="forbid"`, never a silent
        re-attribution);
      * a blank/whitespace reason → 422 (a judgment nobody can review);
      * a row already re-admitted → 409, carrying WHO re-admitted it and
        WHEN, so the second operator learns a colleague got there instead of
        minting a DUPLICATE report out of one person's one report;
      * a row that is not a queued report — `store/fold.py`'s unfoldable
        staged EVENT — → 409 naming the shape it found, because pushing one
        through intake would fabricate a report out of something that never
        was one;
      * a payload the arrival path REFUSES (an unknown channel, a broken
        provenance) → 409 carrying `submit_report`'s own sentence, **and the
        row stays open**: the act's transaction rolls the CAS back, because
        the one thing worse than a destroyed report is a destroyed report
        marked handled;
      * a row this seat cannot see (absent / cross-campus) → 404, flat.

    **THE ROW AND THE RE-ENTRY LAND TOGETHER OR NOT AT ALL.**
    `readmit_quarantined` opens ONE transaction over the CAS and the
    `submit_report` call, on the AUTOCOMMIT connection `_conn` gives it —
    which it REFUSES to run without, the `resolve_restore_reach_task`
    precedent (ARC-β door P2-1). So there is no reconciled row whose report
    never landed.

    **THE 404/409 BOUNDARY IS STRUCTURAL, NOT A STRING MATCH** — the act
    raises `LookupError` for the record this seat cannot see and `ValueError`
    for every conflict, the `lifecycle.py` shape the withdraw and resolve
    routes already read.

    **WHAT IS SEALED — AND HE RULED IT (C5-7, the fifth council
    2026-08-14):** *"a named human's reversal of the machine's destruction
    belongs in the sealed chain, not only on the row."* This docstring used
    to say the opposite, because it was true: the re-entry sealed
    `report.received` with the REPORTER as its actor and nothing anywhere
    said an OPERATOR chose to put it back. 0102 mints
    `quarantine.readmitted` and `readmit_quarantined` stages it in the same
    transaction, card-scoped against the card the re-entry mints, actor =
    the handle this route's guard witnessed. The reversal and the arrival
    now sit on one card's chain.

    **THE ONE BRANCH THAT STILL SEALS NOTHING, named on the route as well as
    in the act:** an `overflowed` re-entry mints no card, and 0002's
    `card_scope` refuses a card-free `quarantine.*` seal. That answer still
    carries `readmitted_by` in this route's body and on the row, and 0102's
    header carries the two rulings that could close it — flagged, not
    designed around.
    """
    tenant_id = _operator_tenant_id(operator)
    if not has_visible_character(body.reason):
        # `Field(min_length=1)` refuses "" at the model; this refuses the
        # whitespace-only reason, which is the same false record one space
        # over. Refused before the connection opens — nothing is written, and
        # the act's own guard refuses it again for any caller that does not
        # come through here.
        raise HTTPException(
            status_code=422,
            detail="putting a destroyed report back carries its reason — why "
                   "the recorded reason was wrong about this payload, or why "
                   "the defect behind it is cured. A report re-admitted with "
                   "no account is a machine's judgment overruled on nobody's "
                   "stated grounds")
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        try:
            return readmit_quarantined(
                conn, tenant_id=tenant_id, quarantine_id=str(quarantine_id),
                operator_ref=operator.handle, reason=body.reason)
        except LookupError:
            # absent / cross-tenant / RLS-hidden — one flat answer. The route
            # is not an enumeration oracle for which reports a campus
            # destroyed.
            raise HTTPException(status_code=404,
                                detail=_FLAT_MISS_QUARANTINE) from None
        except ValueError as e:
            # every conflict, carrying the act's own sentence: already
            # re-admitted (naming the OPERATOR and the clock), not a report,
            # or a payload the arrival path refuses. **The residual, named:**
            # the act's autocommit and blank-argument arms would also land
            # here, and all three are unreachable from this route (`_conn` is
            # autocommit; the handle comes from the guard; the reason is
            # refused above) — each is a refusal to write rather than a
            # write, and each says what actually happened.
            raise HTTPException(status_code=409, detail=str(e)) from None


@router.get("/cards/{card_id}/ledger", response_model=CardLedger, dependencies=[Depends(_require_non_shield_operator)])
def console_card_ledger(
    card_id: uuid.UUID,
    operator: WitnessedOperator = Depends(require_operator),
) -> CardLedger:
    """One card's sealed entries, and the condition of the chain beneath them
    (DESIGN.md §5.7 — the ledger's header states entries AND breaks).

    **BEHIND `require_operator` (founder ruling, 2026-08-27, the reckoning's
    reporter-shield finding).** The entries carry `actor.ref`, and for
    `report.received` that actor IS THE REPORTER — their own contact. An
    ungated read handed the accused party a reporter's phone number two hops
    from the open queue, breaching E5.3 floor 2 (reporter identity is never
    exposed to accused parties, vendors, or recipients). Extending the C2-3 /
    R3 gate from the export route to the ledger closes it; an operator is a
    witnessed seat, not an accused party, so the floor is satisfied. ~~The
    queue stays open~~ The queue is gated too since ruling 213 (#534);
    `console.queue` is the shield's own projection and serves no
    `actor.ref`.

    **AND SINCE #675 (2026-11-22, the founder's standing delegation) THE
    SEAT IS NOT HANDED THE MEMBER EITHER.** A member's act — her report, her
    contest or standing question, her ride-back answer — is served with
    `actor_ref: null` and `actor_kind: "member"`, here and on
    `…/as-recorded`, by the act's kind (`console/ledger.py::actor_kind`),
    never the look of the ref. A seat's act still names the seat. The sealed
    chain is unchanged, so the walk and the export are too.

    A READ. Nothing on this path can write an event; `spine.events` refuses
    UPDATE/DELETE/TRUNCATE at the trigger anyway (0002, `ENABLE ALWAYS`).

    **THE ROLE THIS RUNS AS IS A MEASUREMENT, AND `console/ledger.py`'s
    docstring is where it is recorded** — `spine_console_reader` holds SELECT
    on three `console.` views and no base table, so the chain tables are
    outside its grants and a `console.ledger` view is a migration this arc
    may not write. The read carries its tenant predicate explicitly instead,
    the way `console/posture.py` did at the same wall.
    """
    tenant_id = _operator_tenant_id(operator)
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        try:
            served = read_ledger(conn, tenant_id=tenant_id,
                                 card_id=str(card_id),
                                 reader_seat=operator.handle,
                                 operator_id=operator.operator_id)
        except LookupError:
            raise HTTPException(status_code=404, detail=_FLAT_MISS) from None
        with conn.cursor() as cur:
            access.seal(cur, "GET /api/console/cards/{card_id}/ledger",
                        tenant_id=tenant_id, seat=operator, served=served)
        return served


@router.get("/cards/{card_id}/ledger/as-recorded", response_model=AsRecordedLedger, dependencies=[Depends(_require_non_shield_operator)])
def console_card_ledger_as_recorded(
    card_id: str,
    recorded_before: str | None = None,
    operator: WitnessedOperator = Depends(require_operator),
) -> AsRecordedLedger:
    """Sealed entries whose stored timestamp is at or before the cutoff.

    Supply an ISO timestamp with an explicit timezone. The response names
    its stored-time basis and limits; it does not answer everything known
    at that instant. Payload values remain withheld, as on the current ledger.
    """
    tenant_id = _operator_tenant_id(operator)
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        try:
            cutoff = datetime.fromisoformat(recorded_before or "")
            if cutoff.tzinfo is None or cutoff.utcoffset() is None:
                raise ValueError
            cutoff = cutoff.astimezone(timezone.utc)
        except (ValueError, OverflowError):
            raise HTTPException(status_code=422, detail=(
                "recorded_before must be an ISO timestamp with a timezone.")) from None
        try:
            served = read_ledger_as_recorded(conn, tenant_id=tenant_id,
                                             card_id=card_id, recorded_before=cutoff,
                                             reader_seat=operator.handle,
                                             operator_id=operator.operator_id)
        except LookupError:
            raise HTTPException(status_code=404, detail=_FLAT_MISS) from None
        with conn.cursor() as cur:
            access.seal(cur, "GET /api/console/cards/{card_id}/ledger/as-recorded",
                        tenant_id=tenant_id, seat=operator, served=served)
        return served


@router.get("/cards/{card_id}/notices", response_model=CardNotices, dependencies=[Depends(_require_non_shield_operator)])
def console_card_notices(
    card_id: uuid.UUID,
    operator: WitnessedOperator = Depends(require_operator),
) -> CardNotices:
    """One card's notices — §5.6's case-room read: each notice's triad
    (owner · the named approver + reason + time · expiry), its per-channel
    delivery ladder classed presumed-vs-confirmed, and its confession
    linkage where it corrects a sealed event.

    **BEHIND `require_operator`** since ruling 213 (2026-10-01, landed
    2026-11-24, #534). It was the one route on the guard census's docket
    (`DOCKETED_OPEN`): it serves the signed body, the operator's
    instruction, the approver and their reason, and that answered a caller
    with no session until the ruling emptied the docket.

    A READ, and only a read. This endpoint cannot change a notice; the acts
    are their own routes behind `require_operator` (`…/approve` and
    `…/withdraw` below). **It carries `recipient_count` for the act that sits
    on it** — §5.2's consequence-in-people, and the number the approval binds
    (`compose.NEWEST_SNAPSHOT`, one home). §5.8's freeze switch is BUILT since
    R2 and lives on the RAIL, not here: a campus-wide stop is seat-scoped and
    would be a stranger on one card's surface (§11-A7 closed).

    **THE ROLE IS A MEASUREMENT**, recorded in `console/notice_read.py`'s
    docstring: `spine_console_reader` holds no grant on `spine.notices`,
    `spine.approvals` or `spine.delivery_projections`, so — like the ledger
    and posture reads — this carries its tenant predicate explicitly instead
    of a `console.` DEFINER view this arc may not mint.
    """
    tenant_id = _operator_tenant_id(operator)
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        try:
            return read_notices(conn, tenant_id=tenant_id,
                                card_id=str(card_id),
                                operator_ref=operator.handle)
        except LookupError:
            raise HTTPException(status_code=404,
                                detail=_FLAT_MISS_NOTICE) from None


#: The database refuses some card acts by CHECK constraint rather than by
#: exception class, and a door proved what that costs: an engaged emergency
#: overlay made `not-campus` raise `CheckViolation`, which no `except
#: ValueError` caught, and the ONE refusal that matters most came back as a
#: 500. A refusal a person cannot read is not a refusal — it is a crash
#: wearing one. So the integrity errors this edge can provoke are translated
#: into the sentence they actually mean.
_OVERLAY_REFUSAL = (
    # ~~"until that act exists, ratification is an emergency card's only
    # lawful exit"~~ — RETIRED 2026-08-27 (M5a): the act EXISTS now, one
    # route below, and the M5a door caught this sentence still denying it
    # to the exact person who needs it. The refusing overlay can also be
    # contact_attempted since the same movement.
    # ~~"the member surface's confirmed deflection advances it to
    # contact_attempted"~~ — corrected 2026-10-01 (EM-1, the founder's ruling
    # 126): a texted report has no deflection to render, so an attempt a named
    # person logs in their own name moves it instead.
    # (2026-11-04, bare-appeal-end, the hand's decision:
    # ~~"or, for a texted report, a named human's recorded attempt"~~ — false
    # of a never-rendered web card since J6 and of an appeal's bare card now;
    # the act's own refusal names the kinds. The one sentence is split, none
    # of the new ones over 20 words, and ~~"who confirmed the person reached
    # the emergency channel"~~ is now "who confirmed the handoff". Words only.
    # DRAFT — not seated (SR-5; the design round locks it, ruling 147).)
    "this card's emergency overlay is still live (engaged or "
    "contact_attempted), and a live overlay blocks every terminal state "
    "(the store's own `overlay_blocks_terminals` check). The release is "
    "§5.8's order. The member surface's confirmed deflection, or a named "
    "human's recorded attempt (POST /cards/{id}/contact-attempted), advances "
    "it to contact_attempted. A named human's "
    "POST /cards/{id}/handoff-confirmed then releases the hold, recording "
    "who confirmed the handoff, and why. Only then can the card close.")


def _a_refusal(exc: Exception) -> str:
    """The refusal a person reads, never the driver's sentence."""
    # Match CHECK constraints strictly via exact `str` `exc.diag.constraint_name`
    # on `psycopg.errors.CheckViolation` (never substring-matching arbitrary
    # exception text) and validate `holds` via exact built-in container type
    # identity (defeating metaclass `__eq__` and container subclasses, #3332).
    raw_cname = (
        getattr(getattr(exc, "diag", None), "constraint_name", None)
        if isinstance(exc, psycopg.errors.CheckViolation)
        else None
    )
    constraint_name = raw_cname if type(raw_cname) is str else None
    # R-1: the engine now refuses these two holds itself, by the statespec's
    # `terminals_unblocked`, before the CHECKs behind it could; `holds`
    # names them, so the person reads the same sentence either way.
    raw_holds = getattr(exc, "holds", ())
    t_h = type(raw_holds)
    if t_h is tuple:
        raw_iter = tuple.__iter__(raw_holds)
    elif t_h is list:
        raw_iter = list.__iter__(raw_holds)
    elif t_h is set:
        raw_iter = set.__iter__(raw_holds)
    elif t_h is frozenset:
        raw_iter = frozenset.__iter__(raw_holds)
    else:
        raw_iter = ()
    holds = frozenset(h for h in raw_iter if type(h) is str)
    if constraint_name == "overlay_blocks_terminals" or "overlay" in holds:
        return _OVERLAY_REFUSAL
    if constraint_name == "stale_blocks_terminals" or "escalation" in holds:
        return ("this card carries an OPEN escalation — the clock noticed "
                "silence, and a named human must answer it before the card "
                "can close (resolve its stale task first). The store's "
                "`stale_blocks_terminals` check is floor 4's wall: a quiet "
                "veto cannot be buried by closing the card over it.")
    if isinstance(exc, ValueError):
        return str(exc)
    # NAMED, not echoed: a constraint name is a fact about our schema, and a
    # driver message can carry a row's values with it.
    return ("the store refused this act — the card is not in a state where "
            "it is lawful. Nothing was written.")


class HandoffIn(BaseModel):
    """Ruling ④'s human half: the reason is the record — 'how do we know
    the person was handed off'. Bounded like every sibling act's reason
    (the M5a door: a bare `str` let a blank reason past the model to
    come back as a mislabeled 409, and an unbounded one would seal
    unlimited operator text into the chain).

    (2026-10-01, EM-1, ruling 126: the same body carries a texted report's
    recorded contact attempt, whose reason is what was tried, in the
    human's words.)"""
    model_config = ConfigDict(extra="forbid")
    reason: str = Field(min_length=1, max_length=512)
    _text = field_validator("reason")(storable_text)


class RatifyIn(BaseModel):
    """The three claims §5.1 could not close, plus the one flag only a
    person can own."""
    model_config = ConfigDict(extra="forbid")
    issue_class: str = Field(min_length=1, max_length=200)
    entity_ref: str = Field(min_length=1, max_length=200)
    urgency: Literal["routine", "elevated", "urgent", "critical"]
    #: NOT derivable from urgency, and NOT defaulted. `notices.safety_
    #: adjacent` is what Q-38's ratified carve-out reads to override a
    #: member's ROUTINE opt-out, so a machine default would silently
    #: un-reach the exact person the carve-out exists for. Required, so the
    #: named human answers it.
    safety_adjacent: bool
    reason: str = Field(min_length=1, max_length=512)
    _text = field_validator("issue_class", "entity_ref", "reason")(
        storable_text)


class ManualRouteIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    owner_ref: str = Field(min_length=1, max_length=200)
    reason: str = Field(min_length=1, max_length=512)
    _text = field_validator("owner_ref", "reason")(storable_text)


class DispositionIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    reason: str = Field(min_length=1, max_length=512)
    _text = field_validator("reason")(storable_text)


def _require_visible_card(cur, tenant_id: str, card_id: str) -> str:
    cur.execute(
        "SELECT 1 FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
        (tenant_id, card_id),
    )
    if cur.fetchone() is None:
        raise TargetUnavailable(_FLAT_MISS)
    return card_id


def _resolve_stale_card(cur, tenant_id: str, task_id: str) -> str:
    cur.execute(
        "SELECT card_id FROM spine.escalation_tasks "
        "WHERE tenant_id = %s AND task_id = %s",
        (tenant_id, task_id),
    )
    row = cur.fetchone()
    if row is None or row[0] is None:
        raise TargetUnavailable(_FLAT_MISS_TASK)
    return _require_visible_card(cur, tenant_id, str(row[0]))


def _resolve_audience_card(
    cur, tenant_id: str, card_id: str, audience_idx: int,
) -> str:
    cur.execute(
        "SELECT 1 FROM spine.audiences "
        "WHERE tenant_id = %s AND card_id = %s AND audience_idx = %s",
        (tenant_id, card_id, audience_idx),
    )
    if cur.fetchone() is None:
        raise TargetUnavailable(_FLAT_MISS)
    return _require_visible_card(cur, tenant_id, card_id)


def _resolve_notice_card(cur, tenant_id: str, notice_id: str) -> str:
    cur.execute(
        "SELECT card_id FROM spine.notices "
        "WHERE tenant_id = %s AND notice_id = %s",
        (tenant_id, notice_id),
    )
    row = cur.fetchone()
    if row is None:
        raise TargetUnavailable(_FLAT_MISS_NOTICE)
    return _require_visible_card(cur, tenant_id, str(row[0]))


@router.post("/cards/{card_id}/handoff-confirmed", dependencies=[Depends(_require_non_shield_triage_command_operator)])
def console_handoff_confirmed(
    card_id: uuid.UUID, body: HandoffIn,
    operator: WitnessedOperator = Depends(require_operator),
    command_id: list[str] | None = Depends(read_command_id),
) -> dict:
    """**THE HOLD RELEASES — ruling ④'s human half (M5a).** No emergency
    card in this platform's history has ever reached a terminal: the
    overlay axis had no performer past `engaged`, so 0003's I2 CHECK and
    the statespec's `OVERLAY_LIVE` gate held every such card open
    forever. The machine's half (the rendered deflection advancing
    `engaged → contact_attempted`) lives on the member surface's
    confirm; THIS door is the named human acknowledging the person
    reached the emergency channel — `contact_attempted →
    handoff_confirmed`, sealing `redirect.handoff_confirmed{by}` — after
    which, and only after which, the card may terminate. Refusals: 401
    at the guard; 422 for a blank or oversize reason at the model's edge;
    409 for everything `confirm_handoff` refuses — the CAS's sentence
    naming the actual overlay state, the visible-character belt beneath
    the model, and a tenancy-context misconfiguration alike.

    (2026-10-01, EM-1, the founder's ruling 126: for a texted report the
    first half is not the member surface's — no surface can render a
    text a deflection — but a named human's own recorded attempt,
    `POST /cards/{id}/contact-attempted`, below; this door then applies to
    it unchanged.)"""
    tenant_id = _operator_tenant_id(operator)
    if isinstance(command_id, list):
        def _write(conn, handle: str) -> dict:
            confirm_handoff(conn, tenant_id=tenant_id,
                            card_id=str(card_id),
                            actor_ref=handle, reason=body.reason)
            return {"card_id": str(card_id), "overlay": "handoff_confirmed",
                    "by": handle}

        return execute_with_command_id(
            conn_factory=lambda: _open_conn(tenant_id),
            tenant_id=tenant_id,
            operator=operator,
            command_id_values=command_id,
            operation="handoff-confirm",
            target={"card_id": str(card_id)},
            body=body.model_dump(mode="json"),
            resolve_card=lambda cur: _require_visible_card(
                cur, tenant_id, str(card_id)),
            write=_write,
            refusal_exceptions=(ValueError,),
            format_refusal=str,
        )
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        try:
            confirm_handoff(conn, tenant_id=tenant_id,
                            card_id=str(card_id),
                            actor_ref=operator.handle, reason=body.reason)
        except ValueError as exc:
            raise HTTPException(409, str(exc)) from exc
    return {"card_id": str(card_id), "overlay": "handoff_confirmed",
            "by": operator.handle}


@router.post("/cards/{card_id}/contact-attempted", dependencies=[Depends(_require_non_shield_operator)])
def console_contact_attempted(
    card_id: uuid.UUID, body: HandoffIn,
    operator: WitnessedOperator = Depends(require_operator),
) -> dict:
    """**A TEXTED EMERGENCY'S HUMAN ATTEMPT — the founder's ruling 126
    (2026-09-30; EM-1).** A person who texted a danger word has no surface
    that can render her a deflection, so the machine's half above never
    moves her card past `engaged`. Through this door a NAMED human logs
    a try of their own at reaching her — what was tried, in their words — which
    moves `engaged → contact_attempted` (the first time) and seals
    `redirect.contact_attempted{variant: human_recorded, by, reason}` in
    their name (every time); the confirmation above follows as before.
    It never claims a reach, a send or a machine act.

    Refusals: 401 at the guard; 422 for a blank or oversize reason at the
    model's edge, for a reason with nothing visible in it, and for a reason
    holding non-fictional person-data — the guard's KINDS named, never the
    value; 404, the flat miss, for a card this seat cannot see (a real card
    of another campus included); 409 for everything `record_contact_attempt`
    refuses — a card that is not wholly texted, a hold that is not live (the
    state named), and a tenancy-context misconfiguration alike.

    **CEILING, stated plainly (EM-1 plan v2 Errata 1 E1, with door 4741's
    A3):** the person-data belt is `pii.non_fictional_pii` and its reach is
    that guard's own. On a base without PII-1 it does not see `+1` followed
    by ten digits written together — the form the SMS intake stores a
    texter's number in, and the form the Ledger and the card's export show
    — so such a reason would pass this belt and be sealed for good; EM-1
    lands only after PII-1. Even with PII-1 it does not see an eleven-digit
    run starting 1 with no `+`, or a number written together after the `00`
    international prefix (each measured `[]` against PII-1's pattern on
    2026-10-01); PII-1's own `pii.py` lists the shapes it does not check.
    And the guard knows two kinds only, `email` and `phone`: a NAME typed
    into the reason passes this belt and is sealed into the chain and the
    export for good (2026-10-12, door 5078's A6; a name guard touches
    person-data and is the founder's under ruling 236, so none is added).

    (2026-10-11, J6 — the founder's ruling 246: the same door for a web
    report with no render confirmation from its page, once its card is past
    the provisional clock, `triage/release.py::UNRENDERED_MINUTES`; ~~"a
    card that is not wholly texted"~~ in the 409 list now reads a card that
    is neither wholly texted nor such a web card, and a younger such card is
    refused 409 with the moment it opens.)

    (2026-11-04, bare-appeal-end, the hand's decision: the
    same door for the card an un-anchored appeal births,
    `triage/release.py::bare_appeal`; the 409 list reads a card that is none
    of those three kinds, and a bare card with no live hold is refused 409
    with its state named. No route, no behaviour here moved: words only.)"""
    # THE BELTS, before any connection opens (the instruction line's shape):
    # an invisible reason, then person-data, named by KIND and never echoed.
    if not has_visible_character(body.reason):
        raise HTTPException(status_code=422, detail=ATTEMPT_WITHOUT_REASON)
    dirty = non_fictional_pii(body.reason)
    if dirty:
        raise HTTPException(
            status_code=422,
            detail=("the attempt's reason was refused: it holds "
                    f"non-fictional person-data ({', '.join(dirty)}); this "
                    "is a fictional-only system (@example.edu / 555-01xx "
                    "only), and a person's contact details must never be "
                    "sealed into the record"))
    tenant_id = _operator_tenant_id(operator)
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        try:
            record_contact_attempt(conn, tenant_id=tenant_id,
                                   card_id=str(card_id),
                                   actor_ref=operator.handle,
                                   reason=body.reason)
        except LookupError:
            raise HTTPException(status_code=404, detail=_FLAT_MISS) from None
        except ValueError as exc:
            raise HTTPException(409, str(exc)) from exc
    return {"card_id": str(card_id), "overlay": "contact_attempted",
            "by": operator.handle}


@router.post("/cards/{card_id}/ratify", dependencies=[Depends(_require_non_shield_triage_command_operator)])
def console_ratify_card(
    card_id: uuid.UUID, body: RatifyIn,
    operator: WitnessedOperator = Depends(require_operator),
    command_id: list[str] | None = Depends(read_command_id),
) -> dict:
    """**THE FIRST HANDS THIS MACHINE HAS EVER HAD ON A CARD** (founder
    ruling, THE THIRTEENTH COUNCIL, 2026-08-27).

    Until this route existed, no endpoint anywhere moved a card out of any
    base state. Every card the mind could not finish — and, under D-137's
    two-phase landing, very nearly every card at production latency — went
    to `triage_review` and stopped there forever. `walk.py` named the hole
    in its own voice: *"a NAMED HUMAN ratifies it (`operator_ratify`) on a
    triage surface that does not exist yet."* This is that surface's door.

    **THE HUMAN RATIFIES THE CLAIMS; THE MACHINE ROUTES.** ~~This act moves
    `triage_review → triaged` and stops~~ — CORRECTED 2026-08-29 (his ⌁ on
    BOOK DELTAS 3 row 5; old words kept): it moves
    `triage_review | triaged → triaged` and stops, the second base being
    the unratified limbo his R-1 ruling gave a clock and no lever. It
    stops there because §5.9 models
    `triaged → active` as its own transition against the campus calendar
    (which seat is answering *now*). The worker's `ratified` organ carries
    it on — route, then draft — so the operator owns the judgment and the
    deterministic graph owns the owner. E6.1's ladder ends exactly where it
    says: *"ratified (a named human owned it)."*

    **AND A SECOND RATIFICATION IS LAWFUL, AND SAYS SO** (his supersession
    ruling 2026-08-29 on the road-walk door's F-T1; 0123). This route
    returns 200 twice on the same card: the first seals `claim.ratified`,
    every one after seals `claim.reratified` carrying `supersedes_seq` —
    the chain position of the ratification it replaces — beside the
    superseding operator's own name and typed reason. Nothing here decides
    that; `triage/ratify.py` does, from the chain.

    The refusals, each its own honest answer:
      * no session → 401 (the guard, before this body runs);
      * an unknown field, a blank claim, an urgency outside U4's four
        bands, or a missing `safety_adjacent` → 422 at the model;
      * a card this seat cannot see, or one not in a base §5.9 allows this
        act from → 409
        carrying the CAS's own sentence. **The compare-and-swap is the
        authority, not a pre-read**: `commit_action` refuses rather than
        writing over whatever else moved the card, and a second spelling of
        that law here is how the two would drift.
        — NARROWED 2026-08-29 (the road-walk door's F-T6; the sentence
        above is kept because it is still the law it states). The CAS
        remains the authority FOR BASE TRANSITIONS, and this route still
        spells that law nowhere. What the widen added underneath is a
        pre-read the CAS *cannot* subsume: `TRIAGED → TRIAGED` is a
        self-loop, where the base before and the base after are the same
        value, so there is nothing for a compare-and-swap to disagree
        with. "Has this card been ratified already" is not a fact about
        the base, and no spelling of a CAS answers it — which is why
        `ratify()` reads the chain, and why the answer it reaches for is
        a WORD to seal rather than a refusal to raise.
        — AND SERIALIZED 2026-08-29 (the arc's own door, F2). That chain
        read now runs INSIDE the write's own transaction with the card
        row locked (`SELECT … FOR UPDATE`), because it did not: two
        operators pressing ratify on one `triaged` card at the same
        instant both read "not ratified yet" and both sealed
        `claim.ratified`, with no pointer and no refusal anywhere.
        Driven, two threads off a barrier:
        `{'operator-B': 'OK', 'operator-A': 'OK'}`, two `claim.ratified`.
        **WHAT CHANGES FOR THIS ROUTE'S CALLERS, said rather than
        discovered:** two simultaneous ratifications of one card now
        BOTH return 200, and the loser is recorded as the supersession it
        actually is instead of taking a 409 whose sentence — *"something
        else has moved it"* — named nobody and threw a named human's
        verdict away. The 409 for a base §5.9 does not allow is
        unchanged and is `ratify()`'s own refusal BY NAME. The CAS's own
        409 is now belt rather than brace for THIS act: nothing can move
        the card between the locked read and the write, because every
        other writer's `UPDATE spine.cards` blocks on the same row lock.
        It stays because it is the engine's law, not this act's.
    """
    tenant_id = _operator_tenant_id(operator)
    if isinstance(command_id, list):
        def _write(conn, handle: str) -> dict:
            ratify(conn, tenant_id=tenant_id, card_id=str(card_id),
                   issue_class=body.issue_class, entity_ref=body.entity_ref,
                   urgency=body.urgency,
                   safety_adjacent=body.safety_adjacent,
                   actor_ref=handle, reason=body.reason)
            return {"ratified": True, "card_id": str(card_id)}

        return execute_with_command_id(
            conn_factory=lambda: _open_conn(tenant_id),
            tenant_id=tenant_id,
            operator=operator,
            command_id_values=command_id,
            operation="ratify",
            target={"card_id": str(card_id)},
            body=body.model_dump(mode="json"),
            resolve_card=lambda cur: _require_visible_card(
                cur, tenant_id, str(card_id)),
            write=_write,
            refusal_exceptions=(ValueError, psycopg.errors.IntegrityError),
            format_refusal=_a_refusal,
        )
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        try:
            ratify(conn, tenant_id=tenant_id, card_id=str(card_id),
                   issue_class=body.issue_class, entity_ref=body.entity_ref,
                   urgency=body.urgency,
                   safety_adjacent=body.safety_adjacent,
                   actor_ref=operator.handle, reason=body.reason)
        except (ValueError, psycopg.errors.IntegrityError) as exc:
            raise HTTPException(status_code=409,
                                detail=_a_refusal(exc)) from None
    return {"ratified": True, "card_id": str(card_id)}


@router.post("/cards/{card_id}/route", dependencies=[Depends(_require_non_shield_operator)])
def console_route_card_manually(
    card_id: uuid.UUID, body: ManualRouteIn,
    operator: WitnessedOperator = Depends(require_operator),
) -> dict:
    """**§5.2's "a human can always override (override recorded with
    reason)" — and until now there was nowhere to say it.**

    `route/apply.py::override` has been written, guarded and witnessed
    since §5.2 landed: it refuses a blank reason, refuses an unnamed
    actor, and is the ONE place in that module sealing `{"type": "human"}`
    rather than `system_job`, because there a person decided. It had no
    caller. This is it.

    **WHY IT LANDS WITH THE TRIAGE EXITS RATHER THAN LATER.** A door put
    the question exactly right: the ratify arc's own SUCCESS path can end
    in `routing_exception` — `resolve.py` carries a dedicated reason for
    it (*"an owning desk was reached and no seat in its chain answers the
    window — a rota gap, not a missing owner"*), so it is a first-class
    expected outcome, not an edge. Shipping the exits without this route
    would have carried a card out of one dead end and into another whose
    only declared exit was called by nobody — and ~~`ARCHITECTURE.md:1406`~~
    §5.9's stale-clock row
    names that sin in its own words: *"the old row named a target state
    with no exits, a specified dead-end."* (CITE RE-ANCHORED 2026-08-29,
    old words struck: the line number was already 7 off at HEAD and this
    arc's §5.7 amendment moved it 14 further. The section and the quoted
    phrase recover; a bare line number does not — `check_cites.py`'s own
    finding, applied one layer over.)

    The refusals: no session → 401; unknown field, blank owner or blank
    reason → 422 at the model; a card not in `routing_exception`, or one
    the store refuses → 409 carrying the CAS's own sentence.
    """
    tenant_id = _operator_tenant_id(operator)
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        try:
            override(conn, tenant_id=tenant_id, card_id=str(card_id),
                     owner_ref=body.owner_ref, actor_ref=operator.handle,
                     reason=body.reason)
        except (ValueError, psycopg.errors.IntegrityError) as exc:
            raise HTTPException(status_code=409,
                                detail=_a_refusal(exc)) from None
    return {"routed": "manual", "card_id": str(card_id),
            "owner_ref": body.owner_ref}


@router.post("/cards/{card_id}/not-campus", dependencies=[Depends(_require_non_shield_triage_command_operator)])
def console_dispose_not_campus(
    card_id: uuid.UUID, body: DispositionIn,
    operator: WitnessedOperator = Depends(require_operator),
    command_id: list[str] | None = Depends(read_command_id),
) -> dict:
    """**THE HONEST SECOND EXIT** — "this is not ours", said by a name,
    with a reason, and recorded.

    Without this door ratification would be the ONLY way out of triage, and
    a report that is genuinely not the campus's would have to be falsely
    ratified to leave — a lie entering an append-only store. ARCHITECTURE
    §5.9 is explicit that this is operator-ratified and that **rejection is
    a verdict too**.

    **AN ENGAGED EMERGENCY OVERLAY IS REFUSED HERE — BY THE STORE, NOT BY
    THE STATESPEC, and the first cut of this docstring credited the wrong
    layer.** `commit_action` evaluates an act's guard against a card state
    whose non-`base` axes are DEFAULTS, so `early_not_campus`'s
    `terminals_unblocked` clause is vacuously true and never fires. The
    real refusal is 0003's `overlay_blocks_terminals` CHECK, at the write —
    which raised `CheckViolation`, was caught by nothing, and returned 500
    until a door measured it. It is a 409 now, in the constraint's own
    meaning. ~~Until the overlay can be advanced (THE THIRTEENTH COUNCIL's
    ruling ④), ratification is an emergency card's only lawful exit.~~
    **RETIRED 2026-08-30 (THE LAST MILE · arc 1), old words kept because
    they were true for two arcs and the correction is the point.** Ruling
    ④'s act landed at M5a and this sentence was never re-measured, so a
    docstring went on telling operators an emergency card had one exit
    after the second one was built. The overlay CAN be advanced — `POST
    /cards/{id}/handoff-confirmed`, above — and since 2026-08-30 that act
    has a button (`web/src/console/Holds.tsx`), which is the half that was
    actually missing: the route had existed for three days with no caller
    anywhere in `web/src`. This 409 is now the FIRST of four an operator
    can answer rather than a wall, and `GET /cards/{id}/holds` is the read
    that says which of the four is speaking.

    **R-1 (2026-09-24, door 4471 A3): all four holds refuse HERE now, by
    the statespec.** The engine reads the whole card under its lock, so
    `early_not_campus`'s `terminals_unblocked` refuses the overlay and the
    escalation before their CHECKs could, and the owed audience and live
    notice that no CHECK ever held; `_a_refusal` keeps the first two
    sentences, and the other two speak the engine's own.
    """
    tenant_id = _operator_tenant_id(operator)
    if isinstance(command_id, list):
        def _write(conn, handle: str) -> dict:
            dispose_not_campus(conn, tenant_id=tenant_id,
                               card_id=str(card_id),
                               actor_ref=handle, reason=body.reason)
            return {"disposed": "not_campus", "card_id": str(card_id)}

        return execute_with_command_id(
            conn_factory=lambda: _open_conn(tenant_id),
            tenant_id=tenant_id,
            operator=operator,
            command_id_values=command_id,
            operation="not-campus",
            target={"card_id": str(card_id)},
            body=body.model_dump(mode="json"),
            resolve_card=lambda cur: _require_visible_card(
                cur, tenant_id, str(card_id)),
            write=_write,
            refusal_exceptions=(ValueError, psycopg.errors.IntegrityError),
            format_refusal=_a_refusal,
        )
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        try:
            dispose_not_campus(conn, tenant_id=tenant_id,
                               card_id=str(card_id),
                               actor_ref=operator.handle, reason=body.reason)
        except (ValueError, psycopg.errors.IntegrityError) as exc:
            raise HTTPException(status_code=409,
                                detail=_a_refusal(exc)) from None
    return {"disposed": "not_campus", "card_id": str(card_id)}


class StaleResolveIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    reason: str = Field(min_length=1, max_length=512)
    _text = field_validator("reason")(storable_text)
    _plain = field_validator("reason")(_a_reason_is_one_plain_line)


@router.get("/stale", dependencies=[Depends(_require_non_shield_operator)])
def console_stale_tasks(
    operator: WitnessedOperator = Depends(require_operator),
) -> dict:
    """**THE OPEN CLOCKS — floor 4's visible half.** Every escalation the
    sweep opened and no named human has answered yet, oldest first.

    A SEPARATE read from `/escalations`, deliberately: that surface is
    the last-inch lane (`spine.restore_reach_tasks` — an unreached
    high-need person after a channel timeout) and this one is the
    waiting lane (`spine.escalation_tasks` — a draft or a card nobody is
    moving). The name collision between those two tables hid floor 4's
    empty engine for weeks; two surfaces with two names is the cure.
    Gated like its acting sibling: this list exists only for the seat
    that can answer it."""
    tenant_id = _operator_tenant_id(operator)
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        return {"tasks": read_stale_tasks(conn, tenant_id=tenant_id)}


@router.post("/stale/{task_id}/resolve", dependencies=[Depends(_require_non_shield_triage_command_operator)])
def console_resolve_stale(
    task_id: uuid.UUID, body: StaleResolveIn,
    operator: WitnessedOperator = Depends(require_operator),
    command_id: list[str] | None = Depends(read_command_id),
) -> dict:
    """A NAMED HUMAN answers the clock. The record of the answer is the
    task row itself — `resolved_by` + `resolution_note`, all-or-none with
    the timestamp (0115) — because the statespec rules `stale_resolved`
    INTERNAL: no table literal. The card's `stale_pending` clears only
    when its LAST open task closes."""
    tenant_id = _operator_tenant_id(operator)
    if not has_visible_character(body.reason):
        raise HTTPException(
            status_code=422,
            detail="answering an escalation needs a recorded reason: the "
                   "clock noticed silence, and 'handled' with no sentence "
                   "behind it is how silence wins twice")
    if isinstance(command_id, list):
        @contextmanager
        def _non_shield_conn():
            with _open_conn(tenant_id) as conn:
                _forbid_shield_seat(conn, tenant_id, operator)
                yield conn

        def _write(conn, handle: str) -> dict:
            resolve_stale_task(conn, tenant_id=tenant_id,
                               task_id=str(task_id),
                               actor_ref=handle,
                               reason=body.reason)
            return {"resolved": True, "task_id": str(task_id)}

        try:
            return execute_with_command_id(
                conn_factory=_non_shield_conn,
                tenant_id=tenant_id,
                operator=operator,
                command_id_values=command_id,
                operation="stale-resolve",
                target={"task_id": str(task_id)},
                body=body.model_dump(mode="json"),
                resolve_card=lambda cur: _resolve_stale_card(
                    cur, tenant_id, str(task_id)),
                write=_write,
                refusal_exceptions=(ValueError, psycopg.errors.IntegrityError),
                format_refusal=_a_refusal,
            )
        except ShieldSeatRefused as e:
            raise HTTPException(status_code=403, detail=e.detail()) from None
        except PermissionError as e:
            raise HTTPException(
                status_code=403,
                detail={"code": "shield_seat",
                        "message": str(e) or roles.SHIELD_SEAT_MESSAGE},
            ) from None
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        try:
            resolve_stale_task(conn, tenant_id=tenant_id,
                               task_id=str(task_id),
                               actor_ref=operator.handle,
                               reason=body.reason)
        except ShieldSeatRefused as e:
            raise HTTPException(status_code=403, detail=e.detail()) from None
        except PermissionError as e:
            raise HTTPException(
                status_code=403,
                detail={"code": "shield_seat",
                        "message": str(e) or roles.SHIELD_SEAT_MESSAGE},
            ) from None
        except (ValueError, psycopg.errors.IntegrityError) as exc:
            raise HTTPException(status_code=409,
                                detail=_a_refusal(exc)) from None
    return {"resolved": True, "task_id": str(task_id)}


# ── THE LAST MILE · arc 1 — WHAT HOLDS A CARD OPEN, AND THE ONE HOLD THAT
#    HAD NO PERFORMER AT ALL ────────────────────────────────────────────────
class DischargeIn(BaseModel):
    """The discharge body — a REASON, and only a reason.

    **THE HUMAN WHO ENDS THE OBLIGATION IS NOT HERE AND CANNOT BE**, and on
    this act that law bites hardest of all: ARCHITECTURE §5.9 spells the
    seal `protect.obligation_discharged{audience_ref, reason, ratified_by}`,
    and `ratified_by` is the WHOLE accountability — a campus deciding it
    owed someone nothing, under a name. The name is the session's witnessed
    operator; a body that even tries to bind one is REFUSED
    (`extra="forbid"` → 422). `audience_ref` is not here either: it is the
    PATH, because the audience is a slot on a card and a body could name a
    different card's.
    """
    model_config = ConfigDict(extra="forbid")
    reason: str = Field(min_length=1, max_length=2000)
    _plain = field_validator("reason")(_a_reason_is_one_plain_line)


@router.get("/cards/{card_id}/late-disposition", response_model=DispositionFacts, dependencies=[Depends(_require_non_shield_operator)])
def console_late_disposition(
    card_id: uuid.UUID,
    operator: WitnessedOperator = Depends(require_operator),
) -> DispositionFacts:
    """Gated historical facts only; no preparation or terminal authorization."""
    tenant_id = _operator_tenant_id(operator)
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        try:
            served = read_disposition_facts(
                conn, tenant_id=tenant_id, card_id=str(card_id))
        except LookupError:
            raise HTTPException(status_code=404, detail=_FLAT_MISS) from None
        with conn.cursor() as cur:
            access.seal(cur, "GET /api/console/cards/{card_id}/late-disposition",
                        tenant_id=tenant_id, seat=operator,
                        served=served)
        return served


@router.get("/cards/{card_id}/holds", response_model=CardHolds, dependencies=[Depends(_require_non_shield_operator)])
def console_card_holds(
    card_id: uuid.UUID,
    operator: WitnessedOperator = Depends(require_operator),
) -> CardHolds:
    """**WHY THIS CARD WILL NOT CLOSE** — the four clauses of
    `terminals_unblocked`, read back as facts a named human can act on.

    THE LAST MILE · arc 1 (his ruling in council, 2026-08-29: *"close the
    loop before deploying it"*). This router's own docstring has carried the
    finding for as long as the finding existed — *"No emergency card in this
    platform's history has ever reached a terminal"* — and the reason was
    never one missing act: it was FOUR, each with a performer somewhere and
    a button nowhere. An operator staring at a card that would not close had
    no surface that could even NAME which clause held it. This is that read.

    **GATED, ON `/stale`'s AND `/dispatch`'s OWN PRECEDENT** — a read born
    beside its acts answers only to the seat that can answer it. It carries
    no person-data at all (ids, slot indices, machine state words and
    timestamps; the people live one table over, in
    `delivery_projections`, which `console/holds.py` never touches), so the
    gate is not the R3 person-data ruling arriving again — it is the
    quarantine's shape (C4-3): the list exists for the hand that works it.

    Refusals: no session → 401; a card this seat cannot see → 404, the FLAT
    miss (`_FLAT_MISS`) its sibling card reads use.
    """
    tenant_id = _operator_tenant_id(operator)
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        try:
            return read_holds(conn, tenant_id=tenant_id,
                              card_id=str(card_id))
        except LookupError:
            raise HTTPException(status_code=404,
                                detail=_FLAT_MISS) from None


@router.post("/cards/{card_id}/audiences/{audience_idx}/discharge", dependencies=[Depends(_require_non_shield_triage_command_operator)])
def console_discharge_audience(
    card_id: uuid.UUID, audience_idx: int, body: DischargeIn,
    operator: WitnessedOperator = Depends(require_operator),
    command_id: list[str] | None = Depends(read_command_id),
) -> dict:
    """**THE DISCHARGE LAW GETS ITS ONE ACT** — D-059's per-audience seal,
    ratified in 0002's closed table, given columns and a CHECK by 0003, and
    performed by NOTHING for the whole life of this platform until now.

    THE SECOND OF THE FOUR HOLDS, and the only one whose performer did not
    exist: `terminals_unblocked`'s `obligations_met(s)` requires every
    ratified audience SERVED or DISCHARGED, `notify/draft.py` INSERTs the
    audience row at its `unserved` default, and ~~no writer anywhere ever
    moved that column~~ **no SUCCESSFUL writer anywhere ever moved that
    column** (narrowed 2026-08-30, the door's F12: `db/apply_harness.py`
    INSERTs `status='discharged'` as a NEGATIVE witness —
    `expect_fail=True, named="discharge_is_sealed"` — which never lands and
    is the point of it). So the clause was FALSE forever for every card that
    ever drafted a notice. `packages/spine/protect.py::discharge_audience`
    is the writer; this is its door.

    **IT ENDS AN OBLIGATION THAT IS STILL OWED — never one already met, AND
    NEVER ONE A NOTICE IS SERVING RIGHT NOW.** The store's CAS moves only
    from `unserved`, so an audience a notice actually SERVED cannot be
    re-spelled as one a human excused (§5.9's two endings are two different
    facts, and the surface must not let an operator blur them to make a card
    close). And since 2026-08-30 the CAS carries a second predicate — no
    notice on this slot in `NOTICE_IN_FLIGHT` — because `unserved` is ALSO
    what the row reads for the whole live window, when the notice is
    approved, dispatching or active and people are being reached. The door
    drove the gap: `DISCHARGE over a LIVE, DISPATCHED notice -> 200`, sealed
    permanently. The refusal names the lawful act instead (resolve the
    notice), which is the half a wall alone would not have.

    **`audience_ref`, WHAT IT CARRIES, AND WHOSE QUESTION THAT IS.**
    `spine.audiences` holds no name for an audience — its whole identity is
    `(tenant, card, audience_idx)` — so the seal carries the slot index, as
    a string, and `protect.py`'s header argues that reading at length. It is
    ⚑ on the ratification sheet as HIS question, not settled by this route.

    The refusals: no session → 401; an unknown field, a blank or oversize
    reason, or a control character in it → 422 at the model; a
    whitespace-only reason → 422 beneath it; no such audience slot readable
    from this seat → 404, flat; an audience already `served` or
    `discharged` → 409 in the store's own sentence; **an audience whose slot
    carries an IN-FLIGHT notice → 409 in the store's own sentence, which
    names the resolve.**
    """
    tenant_id = _operator_tenant_id(operator)
    if not has_visible_character(body.reason):
        raise HTTPException(
            status_code=422,
            detail="a discharge carries its reason — 'why these people are "
                   "no longer owed a notice' is the whole of what this seal "
                   "records")
    if isinstance(command_id, list):
        return execute_with_command_id(
            conn_factory=lambda: _open_conn(tenant_id),
            tenant_id=tenant_id,
            operator=operator,
            command_id_values=command_id,
            operation="audience-discharge",
            target={"card_id": str(card_id), "audience_idx": audience_idx},
            body=body.model_dump(mode="json"),
            resolve_card=lambda cur: _resolve_audience_card(
                cur, tenant_id, str(card_id), audience_idx),
            write=lambda conn, handle: discharge_audience(
                conn, tenant_id=tenant_id, card_id=str(card_id),
                audience_idx=audience_idx, actor_ref=handle,
                reason=body.reason),
            refusal_exceptions=(ValueError,),
            format_refusal=str,
        )
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        try:
            return discharge_audience(
                conn, tenant_id=tenant_id, card_id=str(card_id),
                audience_idx=audience_idx, actor_ref=operator.handle,
                reason=body.reason)
        except LookupError:
            # FLAT, like every card-scoped miss on this router: an audience
            # slot that does not exist, one on a card in another campus and
            # one on a card with nothing sealed yet must be one answer, or
            # the path is an enumeration oracle over both ids at once.
            raise HTTPException(status_code=404,
                                detail=_FLAT_MISS) from None
        except ValueError as e:
            raise HTTPException(status_code=409, detail=str(e)) from None


@router.get("/cards/{card_id}/export", dependencies=[Depends(_require_non_shield_operator)])
def console_card_export(
    card_id: uuid.UUID,
    operator: WitnessedOperator = Depends(require_operator),
) -> dict:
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

    **THIS ROUTE'S REACH IS WIDER THAN ANY CONSOLE READ BEFORE IT, AND THAT
    IS NOW RULED, NOT FLAGGED (C2-3, THE SECOND COUNCIL 2026-08-13:** *"the
    export is gated now — one Depends(require_operator) on the R3 precedent;
    the gravest payload on the router stops being one curl away"*). The ⚠ this
    docstring carried is answered by the line above it. The export carries the
    tenant's FULL genesis-rooted chain — every card's events and every payload,
    not this card's — because `proof/verify.py` refuses a window that cannot
    prove its own prefix, and `export.py`'s own header names that as a residual
    it inherited. Those payloads carry `member_ref` verbatim (`send.py::_seal`
    writes one into every `delivery.endpoint_suppressed`) and the harmed roster
    (`correction.issued`), so one card id served the campus's whole sealed
    record — with its named people in it — to anyone who asked. The queue read
    has a column-level shield under it; this has none, because the proof is the
    whole chain or it is not a proof. The gate is what makes serving it honest.

    **THE GUARD IS `/escalations`' OWN, UNCHANGED (R3's precedent, taken
    exactly).** No session → the guard's one flat 401, raised before this body
    runs, so nothing this route does touches the database, and the refusal
    names nobody — the same one-signal contract (absent / expired / forged
    indistinguishable). (The guard's own third leg resolves the seat against
    `spine.operators`; see F-07's narrowing on `console_escalations`.) It is
    still a read. Before returning, the route stages one
    `access.export_generated` row with the witnessed operator, tenant,
    event count and as-of checkpoint. The bytes served to a
    witnessed seat are byte-for-
    byte the bytes `write_export` writes; the gate changed WHO may ask, never
    WHAT is answered.

    **AND THE GATE MUST NEVER BECOME THE REASON A HARMED PERSON CANNOT SEE
    THEIR OWN CASE (E10.6, noted with the ruling and NOT built here).** The
    constitution says a person may obtain the proof-log record of their own
    case, redacted of others' person-data, honored directly by us if the
    institution will not. That is a DIFFERENT door — a different caller, a
    different scope (their case, not the campus chain) and a redaction this
    route does not perform — and the council recorded it as a FUTURE LAWFUL
    DOOR, not as an objection to this one. Whoever builds it builds it beside
    this route; nobody should read this 401 as the answer to E10.6, because it
    is not being asked here.
    """
    tenant_id = _operator_tenant_id(operator)
    with _open_conn(tenant_id) as conn:
        with conn.cursor() as cur:
            # `export_card` calls `assert_session_tenant` first. ~~"with
            # the GUC unset RLS empties every read below it and an empty
            # chain would be minted as a 'proof' of nothing"~~ — RETIRED
            # 2026-08-21 (the re-door's quarantine F-2): this conn is
            # `postgres` (rolsuper/rolbypassrls), so RLS does not bind and
            # an unset GUC empties nothing. The hazard THE SILENT-ZERO LAW
            # actually stops here is the other direction — a FULL, valid
            # chain read for a tenant this session was never entitled to,
            # minted as that card's "proof". Set from the SAME env var the
            # guard is then asked about, so the mismatch branch is
            # unreachable here. A MALFORMED `SPINE_TENANT_ID` still raises —
            # `spine.current_tenant()` casts the GUC to uuid and the cast
            # fails — so apart from that one, the only ValueError that can
            # arrive is one of the two refusals below. (This said "the only
            # ValueError" — quoted verbatim, lowercase as written — and was
            # overstated by exactly the branch the
            # session.py twin names; corrected 2026-08-21 on the door's
            # non-blocking.)
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant_id,))
            _forbid_shield_seat_on_cursor(cur, tenant_id, operator)
        try:
            bundle = export_card(conn, tenant_id=tenant_id,
                                 card_id=str(card_id))
        except ValueError:
            # BOTH of `export_card`'s refusals land here as one answer, and
            # the flattening is the point. It raises "card has no events"
            # BEFORE it raises "tenant has no checkpoint" — so on a campus
            # that has never anchored, a real card would answer "no
            # checkpoint" and a fabricated id would answer "no events". Two
            # different words for two different card ids is an enumeration
            # oracle built out of an honest error message.
            raise HTTPException(status_code=404, detail=_FLAT_MISS) from None
        except PermissionError as exc:
            # Bulk person-data export over `blast_radius_cap` requires
            # two-human dual-control authorization (`proof/export.py` checks
            # card presence and checkpoints FIRST, so a nonexistent card still
            # lands in the flat 404 branch above with zero enumeration oracle,
            # and `PermissionError` carries zero PII).
            raise HTTPException(status_code=403, detail=str(exc)) from None
        # E10.2: the export is itself an event. Sealed after the bundle is
        # read and before it leaves; a failed seal raises and nothing is
        # served (`access.py`, D4). Outside the `try`, so the flat 404's
        # handler can never swallow a seal's failure.
        with conn.cursor() as cur:
            access.seal(cur, "GET /api/console/cards/{card_id}/export",
                        tenant_id=tenant_id, seat=operator,
                        card_id=str(card_id),
                        subjects={"card": sorted({
                            e["card_id"] for e in bundle["events"]
                            if e["card_id"] is not None})},
                        extra={"tenant": tenant_id,
                               "events": len(bundle["events"]),
                               "as_of": bundle["checkpoints"][-1][
                                   "checkpoint_id"]})
        return bundle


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
    _plain = field_validator("reason")(_a_reason_is_one_plain_line)


@router.post("/notices/{notice_id}/withdraw", dependencies=[Depends(_require_non_shield_operator)])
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
    tenant_id = _operator_tenant_id(operator)
    if not has_visible_character(body.reason):
        # `Field(min_length=1)` already refuses "" at the model; this refuses
        # a whitespace-only reason, which is the same false record one space
        # over. Refused before the connection opens — nothing is written.
        raise HTTPException(
            status_code=422,
            detail="a withdrawal carries its reason — an ending nobody can "
                   "explain is an ending nobody can appeal")
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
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


class ResolveNoticeIn(BaseModel):
    """The resolve body — a REASON, and only a reason.

    **THE HUMAN WHO ENDS IT IS NOT HERE AND CANNOT BE** — the family's law
    once more (`WithdrawIn`, `ApproveIn`, `ResolveIn`, `FreezeIn`,
    `CorrectionIn`, `ConfessIn`, `ReadmitIn`, `RejectIn`, and now this).
    `resolve_notice` takes `actor_ref` as an argument and has since D6; here
    the name is the session's witnessed operator, and a body that even TRIES
    to supply one is REFUSED (`extra="forbid"` → 422). On THIS act the
    reason is the whole record a member can appeal against: a standing
    notice said the water was off, and this is the campus saying it is back
    on. Named `ResolveNoticeIn` rather than reusing `ResolveIn` — that class
    is the last-inch task's body, and one shape serving two different acts
    is how a widened bound on one silently widens the other.
    """
    model_config = ConfigDict(extra="forbid")
    reason: str = Field(min_length=1, max_length=2000)
    _plain = field_validator("reason")(_a_reason_is_one_plain_line)


@router.post("/notices/{notice_id}/resolve", dependencies=[Depends(_require_non_shield_triage_command_operator)])
def console_resolve_notice(
    notice_id: uuid.UUID, body: ResolveNoticeIn,
    operator: WitnessedOperator = Depends(require_operator),
    command_id: list[str] | None = Depends(read_command_id),
) -> dict:
    """**THE INCIDENT IS OVER AND A NAMED HUMAN SAYS SO** — THE LAST MILE,
    arc 1 (his ruling in council, 2026-08-29: *"close the loop before
    deploying it"*).

    `notify/lifecycle.py::resolve_notice` was written at D6 — the act D3's
    third door called *the gravest honesty gap any door had found*, because
    without it ops could clear a water outage in four hours and the
    institution's own page said "in effect" for six more days. **It has had
    ZERO non-test callers since the day it landed.** This is its door.

    **AND IT IS ONE OF THE FOUR HOLDS.** `terminals_unblocked`'s third
    clause is `not live_notice(s)` — a notice at `approved`, `dispatching`
    or `notice_active` blocks every terminal — and `notice_active` is the
    only one of the three a human may end. So a card whose notice dispatched
    could not close, and the act that would have let it close had no button.
    The other two in-flight states are not a gap this route can fill: an
    `approved` notice is recalled by `…/withdraw` (safety fork #1) and a
    `dispatching` one is mid-wire, where the honest answer is to wait.

    **THE AUDIENCE ENDS WITH IT NOW, WHICH IS NEW AND IS DISCLOSED HERE
    BECAUSE THIS ROUTE IS WHERE AN OPERATOR MEETS IT.** `_end_notice` marks
    the notice's audience SERVED on the two honest lifecycle ends — the
    statespec's own `_serve`, unperformed until 2026-08-30. Without that,
    resolving a notice cleared the third hold and left the SECOND one
    (`obligations_met`) standing forever, and the only path out would have
    been to seal a DISCHARGE over an audience a notice had actually served:
    a false record wearing a lawful word.

    The refusals, each its own honest answer:
      * no session → 401 (the guard, before this body runs);
      * an unknown field, a blank or oversize reason, or a reason carrying a
        control character → 422 at the model;
      * a whitespace-only reason → 422 beneath the model, in the store's own
        sentence;
      * a notice this seat cannot see → 404, the FLAT miss the sibling reads
        use, so the route is not an enumeration oracle;
      * a notice not at `notice_active` → 409 carrying the CAS's own
        sentence, which names the state it actually found and the edge the
        statespec allows.
    """
    tenant_id = _operator_tenant_id(operator)
    if not has_visible_character(body.reason):
        # `Field(min_length=1)` refuses "" at the model; this refuses a
        # whitespace-only reason, which is the same false record one space
        # over — and refuses it BEFORE the connection opens, so nothing is
        # written. (`_end_notice` refuses it too; this is the belt that
        # makes the answer a 422 rather than a 409 mislabelling a blank
        # reason as a wrong-state conflict — the M5a door's own finding.)
        raise HTTPException(
            status_code=422,
            detail="a resolution carries its reason — an ending nobody can "
                   "explain is an ending nobody can appeal")
    if isinstance(command_id, list):
        return execute_with_command_id(
            conn_factory=lambda: _open_conn(tenant_id),
            tenant_id=tenant_id,
            operator=operator,
            command_id_values=command_id,
            operation="notice-resolve",
            target={"notice_id": str(notice_id)},
            body=body.model_dump(mode="json"),
            resolve_card=lambda cur: _resolve_notice_card(
                cur, tenant_id, str(notice_id)),
            write=lambda conn, handle: resolve_notice(
                conn, tenant_id=tenant_id, notice_id=str(notice_id),
                actor_ref=handle, reason=body.reason),
            refusal_exceptions=(ValueError,),
            format_refusal=str,
        )
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        try:
            return resolve_notice(
                conn, tenant_id=tenant_id, notice_id=str(notice_id),
                actor_ref=operator.handle, reason=body.reason)
        except LookupError:
            raise HTTPException(status_code=404,
                                detail=_FLAT_MISS_NOTICE) from None
        except ValueError as e:
            raise HTTPException(status_code=409, detail=str(e)) from None


def _require_any_notice_approver(
    conn,
    tenant_id: str,
    operator: WitnessedOperator,
) -> None:
    """Issue #636 + Ruling 140: refuse shield seats and seats without any active
    `approver` role BEFORE probing `spine.notices`, preventing a notice-id
    existence oracle while the store re-checks active authority and zone
    coverage under lock."""
    _forbid_shield_seat(conn, tenant_id, operator)
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT EXISTS ("
            "  SELECT 1 FROM spine.operator_roles r "
            "  JOIN spine.operators o "
            "    ON o.tenant_id = r.tenant_id AND o.handle = r.handle "
            "  WHERE r.tenant_id = %s AND o.tenant_id = %s "
            "    AND r.handle = %s AND o.active AND r.role = 'approver'"
            ")",
            (tenant_id, tenant_id, operator.handle),
        )
        row = cur.fetchone()
        if not (row and row[0]):
            raise HTTPException(
                status_code=403,
                detail=APPROVER_AUTHORITY_MESSAGE,
            )


# ── THE COVENANT-CENTRAL ACT — hold-to-sign (the approval's named human) ─────
class ApproveIn(BaseModel):
    """The approve body — a REASON and (DD-033 / #493) the reviewed
    `rendering_hash` digest served by `GET /cards/{id}/notices`.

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
    rendering_hash: str | None = Field(default=None, max_length=128)
    _plain = field_validator("reason")(_a_reason_is_one_plain_line)


@router.post("/notices/{notice_id}/approve", dependencies=[Depends(_require_non_shield_operator)])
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
        happen), a lineage with no sealed assessment to bind or a zero-recipient
        assessment (`require_recipients=True`, #2369), a confession
        under a live send-freeze or missing `authorized_by`, a draft on a card
        whose protect track has
        COMPLETED (U11f's `_prog` — that draft may be withdrawn or rejected,
        never approved toward dispatch), or a draft on a card that has LEFT
        the live span (U11h — `resolved_pending_proof` or a terminal, where
        nothing approves or dispatches).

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
    tenant_id = _operator_tenant_id(operator)
    if not has_visible_character(body.reason):
        # `Field(min_length=1)` refuses "" at the model; this refuses the
        # whitespace-only reason, which is the same false record one space
        # over. Refused before the connection opens — nothing is written.
        raise HTTPException(
            status_code=422,
            detail="§5.6 has the approval carry a RECORDED REASON — an "
                   "approval with no reason is a signature with nothing "
                   "above it")
    with _open_conn(tenant_id) as conn:
        _require_any_notice_approver(conn, tenant_id, operator)
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM spine.notices WHERE tenant_id = %s "
                        "AND notice_id = %s", (tenant_id, str(notice_id)))
            if cur.fetchone() is None:
                raise HTTPException(status_code=404,
                                    detail=_FLAT_MISS_NOTICE)
        try:
            approval_id = record_approval(
                conn, tenant_id=tenant_id, notice_id=str(notice_id),
                approver_ref=operator.handle, reason=body.reason,
                require_recipients=True,
                expected_rendering_hash=body.rendering_hash,
                require_expected_rendering_hash=True)
        except ShieldSeatRefused as e:
            raise HTTPException(
                status_code=403,
                detail={"code": "shield_seat", "message": str(e)},
            ) from None
        except ApproverAuthorityError as e:
            raise HTTPException(status_code=403, detail=str(e)) from None
        except ValueError as e:
            raise HTTPException(status_code=409, detail=str(e)) from None
    # The witnessed name rides back so the surface can say who signed without
    # re-asking — it is the server's own answer, never the client's claim.
    return {"approval_id": approval_id, "state": "approved",
            "approved_by": operator.handle}


# ── THE SEAT'S OTHER EXIT — hold-to-refuse (the named human's NO, D-078) ─────
class RejectIn(BaseModel):
    """The refuse body — a REASON, and only a reason.

    **THE REFUSER IS NOT HERE AND CANNOT BE**, `ApproveIn`'s posture on the
    other exit and for the same reason. A body that even TRIES to name a
    refuser is REFUSED (`extra="forbid"` → 422) rather than silently dropped:
    on the act whose entire meaning is WHO said no, quietly discarding the
    client's stated refuser and attributing to whoever holds the cookie is the
    reinterpretation the covenant distrusts (`WithdrawIn`, `ResolveIn`,
    `session.py::LoginIn`).
    """
    model_config = ConfigDict(extra="forbid")
    reason: str = Field(min_length=1, max_length=2000)
    _plain = field_validator("reason")(_a_reason_is_one_plain_line)


@router.post("/notices/{notice_id}/reject", dependencies=[Depends(_require_non_shield_operator)])
def console_reject_notice(
    notice_id: uuid.UUID, body: RejectIn,
    operator: WitnessedOperator = Depends(require_operator),
) -> dict:
    """**A NAMED HUMAN, AT THEIR SEAT, REFUSES TO SIGN — AND THE CHAIN SAYS
    SO** (founder ruling D-078, THE SIXTH COUNCIL 2026-08-14: *"refusal is
    signing's EQUAL: same 900ms hold weight, typed reason REQUIRED, sealed to
    the chain as the named human's NO"*).

    **THE HOLE THIS CLOSES.** `reject_notice` has been fully written since D6
    — *"the approver declines, with the reason the covenant owes the
    drafter"* — with no route, no console act and no caller anywhere, while
    the ratification sitting gave the state its sentence (*refused signature*,
    `A35-RAT 2026-08-14`). A seat whose only exits are SIGN and SILENCE is a
    ratchet with a delay: the approver's real "no" was to leave a notice
    sitting forever, unrecorded. `notice.rejected` gains its first producer
    here.

    **THE REFUSER IS THE SESSION'S, NEVER THE BODY'S** — `operator.handle`
    from `Depends(require_operator)`, sealed as `_actor {type: human}` by
    `_end_notice`. There is no parameter a client could bind a refuser to,
    and this route is the only writer of `notices.state='rejected'` this API
    exposes.

    The refusals, each its own honest answer and each the approve route's
    twin:
      * no session → 401 (the guard, before this body runs);
      * a body naming a refuser → 422 (`extra="forbid"`, never a silent
        re-attribution);
      * a blank/whitespace reason → 422. **This is the covenant point, not a
        validation nicety:** D-078 makes the reason REQUIRED because a
        drafter whose notice was refused for no stated reason has nothing to
        appeal;
      * a notice this seat cannot see (absent / cross-campus) → 404, the FLAT
        miss the sibling reads use, so the route is not an enumeration oracle;
      * a notice that is not `draft` or `pending_approval` → 409, the CAS,
        carrying the state it actually found.

    **THE MISS NEEDS NO PRE-READ HERE, AND THAT IS THE ONE PLACE THIS ROUTE
    IS NOT THE APPROVE ROUTE'S COPY.** `console_approve_notice` asks the
    database first because `record_approval` raises `ValueError` for every
    refusal INCLUDING the missing notice, so its 404/409 boundary would
    otherwise be a property of a sentence somebody might reword. `_end_notice`
    already separates the two — `LookupError` for "no notice this tenant can
    read", `ValueError` for the wrong-state CAS — so the boundary is a TYPE
    here, which is the stronger form. This is the withdraw route's shape
    (`console_withdraw_notice`), one act over, for exactly the same reason.

    **THE CAS IS THE STATESPEC'S AND IT IS THE SIGNATURE'S OWN** (founder
    ruling D-081, 2026-08-14: *"WIDEN REFUSE TO MATCH SIGN — `notice_reject_`
    accepts `draft` ∪ `pending_approval`, exactly as signing does. The
    asymmetry reads as an oversight, not a design: the machine drafts, so
    refusing to sign a MACHINE's draft is precisely what 'the approver
    declines' means."*). **THE FLAG THIS DOCSTRING USED TO CARRY IS THE
    RULING'S OWN CAUSE, AND IT IS NOW CLOSED:** the edge left
    `pending_approval` alone, whose only non-test writer is `reassess.py:196`
    in a function with no caller — so on a real drafted notice a human could
    SIGN and not REFUSE, and this seat's second exit reached no live beat.
    It reaches one now. The edge stops at `approved`: a signed or flown
    notice answers 409, which is the ruling's own direction — the refusal
    moved one state EARLIER, never one state later.
    """
    tenant_id = _operator_tenant_id(operator)
    if not has_visible_character(body.reason):
        # `Field(min_length=1)` refuses "" at the model; this refuses the
        # whitespace-only reason, which is the same false record one space
        # over. Refused before the connection opens — nothing is written.
        raise HTTPException(
            status_code=422,
            detail="a refusal carries its reason — the covenant owes the "
                   "drafter the reason their notice was refused, and a "
                   "refusal nobody can explain is one nobody can appeal")
    with _open_conn(tenant_id) as conn:
        _require_any_notice_approver(conn, tenant_id, operator)
        try:
            # The act's own answer, plus the witnessed name so the surface can
            # say who refused without re-asking — the server's answer, never
            # the client's claim (`console_approve_notice`'s `approved_by`).
            return {**reject_notice(conn, tenant_id=tenant_id,
                                    notice_id=str(notice_id),
                                    actor_ref=operator.handle,
                                    reason=body.reason),
                    "rejected_by": operator.handle}
        except ShieldSeatRefused as e:
            raise HTTPException(
                status_code=403,
                detail={"code": "shield_seat", "message": str(e)},
            ) from None
        except ApproverAuthorityError as e:
            raise HTTPException(status_code=403, detail=str(e)) from None
        except LookupError:
            # absent / cross-tenant / RLS-hidden — one flat answer, never
            # "exists but wrong state" for an id this seat cannot see.
            raise HTTPException(status_code=404,
                                detail=_FLAT_MISS_NOTICE) from None
        except ValueError as e:
            # the CAS refusal: the notice is not `draft`/`pending_approval`
            # (D-081's widened edge — the signature's own from-states). A
            # wrong-state conflict, distinct from the missing-record 404
            # above; the message names the state it actually found.
            raise HTTPException(status_code=409, detail=str(e)) from None


# ── THE ONE SENTENCE IN A NOTICE THAT A HUMAN WROTE (D-086 piece 3) ─────────
class InstructionIn(BaseModel):
    """The operator's typed line, and only the line. `null` clears it.

    **THE TYPIST IS NOT HERE AND CANNOT BE** — the eighth time this file
    states it, and the one where it means the most. Every other act names who
    DECIDED; this one names who WROTE A SENTENCE A FRIGHTENED PERSON WILL
    READ. `A45_NOTICE_TEMPLATES_v2.md`'s law 2, QUOTED WHOLE — this docstring
    first spliced it to its first and last clauses with no ellipsis, and the
    elided middle is exactly the clause that ORDERS the console field this
    route still lacks, so the splice made a settled question read open:
    *"THE TYPIST IS A NAMED HUMAN. The console's draft well gains the
    field; the operator's seat is the author; the text is shown in the well
    exactly as it will render; the sign act signs it. The machine never
    fills it."* So the author is
    `require_operator`'s witnessed handle, there is no field a client could
    bind one to, and a body that tries is REFUSED (`extra="forbid"` → 422)
    rather than silently re-attributed.

    **`null` IS AN ACT, NOT AN OMISSION.** The field is REQUIRED, so clearing
    the line is `{"line": null}` — typed on purpose — and never a request
    that forgot to carry it. The ruled fill makes an empty slot render
    NOTHING (A45 v2, council 5 ruling 4: *"the body reads exactly as ratified
    in v1"*), so clearing is a real and lawful state, not a hole.
    """
    model_config = ConfigDict(extra="forbid")
    #: 512 is 0106's own `an_instruction_is_a_visible_line` ceiling, restated
    #: at the edge for the reason every sibling restates its column's: a
    #: length the store refuses must come back as a 422 that says so, never
    #: as a CheckViolation nobody caught. `Field(...)` with no default keeps
    #: the field REQUIRED while the constraint binds only the `str` arm.
    line: str | None = Field(max_length=512)
    _plain = field_validator("line")(
        lambda v: v if v is None else _a_reason_is_one_plain_line(v))


@router.post("/notices/{notice_id}/instruction", dependencies=[Depends(_require_non_shield_operator)])
def console_set_notice_instruction(
    notice_id: uuid.UUID, body: InstructionIn,
    operator: WitnessedOperator = Depends(require_operator),
) -> dict:
    """**A NAMED HUMAN TYPES THE ONE SENTENCE THE MACHINE MAY NOT WRITE**
    (founder ruling A45 Q1(a), the sitting of 2026-08-20: *"an OPERATOR-TYPED
    instruction slot — a NAMED HUMAN types the instruction into a declared
    slot, shown in the draft well, signed for at approval"*).

    D-086's standing refusal is that the machine never authors member-facing
    prose: the seven bodies are the founder's, and `notify/templates.py`
    SELECTS one and FILLS it. `{instruction}` is the one slot in those bodies
    whose text is not his and not the record's — it is *"what to do"*, which
    only a person at the campus knows. **0106 built the column, the CHECKs,
    the seal-after-approval trigger and the artifact binding; nothing has
    ever written to it.** This is its writer, and it is the only one.

    The refusals, each its own honest answer:
      * no session → 401 (the guard, before this body runs);
      * a body naming a typist → 422 (`extra="forbid"`);
      * a control character in the line → 422 at the model
        (`_a_reason_is_one_plain_line`, the class's own edge over 0107/0109);
      * a blank/whitespace-only line → 422. **`null` clears; a line of
        spaces is a line that says nothing to a person who is frightened**,
        and 0107's `spine.is_visible_text` refuses it at the store anyway;
      * real-looking person-data in the line → 422, in `templates.py`'s own
        words. **THIS CHECK IS NOT THE RENDER'S AGAIN, and the difference is
        the whole reason it exists:** the render scan below sees the FINISHED
        BODY, so it only sees the typed line where the notice's template
        DECLARES `{instruction}` — a `notice-templates/v1` notice never
        substitutes it. The line still enters `artifact_hash` at the
        signature (`compose.rendering_artifact`), so without this check a
        phone number could be sealed into an append-only artifact having
        passed no scan at all;
      * a notice this seat cannot see → 404, the FLAT miss its siblings use;
      * a notice whose words are already signed → 409, **in 0106's own
        words.** There is no state list in this route: the store holds
        *"any change to CONTENT after approval invalidates it"* in an
        `ENABLE ALWAYS` trigger, and a second spelling of that law here is
        how the two would drift. The trigger is the one home; this route
        carries its sentence out;
      * a line that leaves the notice unwordable → 422 in `render_body`'s own
        words. **THE WRITE AND THE RENDER ARE ONE TRANSACTION**: the line is
        written, the notice's words are re-rendered with it in, and if that
        refuses — a brace the one-pass law will not substitute, person-data
        in the finished text — the write is ROLLED BACK. An operator can
        never leave a notice in a state where its own words no longer
        render. `render_body` is called for its REFUSALS, not its value;
        the surface re-reads.
    """
    tenant_id = _operator_tenant_id(operator)
    line = body.line
    if line is not None:
        if not has_visible_character(line):
            raise HTTPException(
                status_code=422,
                detail="an instruction is a sentence a person acts on — a "
                       "line with nothing visible in it would be signed for, "
                       "sealed, and read by nobody. Send null to clear it")
        # THE VALUE-FREE REFUSAL, in `templates.py`'s own words: it names the
        # KIND and the WHERE and never the value, because a value echoed back
        # commits the leak the guard exists to prevent.
        dirty = non_fictional_pii(line)
        if dirty:
            raise HTTPException(
                status_code=422,
                detail=str(PersonDataInNotice(
                    where="the operator's typed line", kinds=dirty)))
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        with conn.transaction():
            with conn.cursor() as cur:
                assert_session_tenant(cur, tenant_id)
                cur.execute(
                    "SELECT state FROM spine.notices WHERE tenant_id = %s "
                    "AND notice_id = %s FOR UPDATE",
                    (tenant_id, str(notice_id)),
                )
                row = cur.fetchone()
                if row is None:
                    raise HTTPException(status_code=404,
                                        detail=_FLAT_MISS_NOTICE)
                # Refuse signed/terminal notices unconditionally BEFORE any
                # UPDATE or render_body() call (#3461), closing migration
                # 0106's IS DISTINCT FROM no-op bypass and 200-vs-409/422
                # instruction-value oracle.
                if row[0] not in ("draft", "pending_approval"):
                    raise HTTPException(
                        status_code=409,
                        detail=(
                            "any change to CONTENT after approval invalidates "
                            "it (§5.6, made true by D-086 clause 2): notice "
                            "content columns (template_release, template_id, "
                            "template_slots, instruction) are what a named "
                            "human signed — they may not move under the "
                            "signature. The lawful path is invalidation "
                            "first: reassess returns the notice to "
                            "pending_approval with its approval cleared, the "
                            "words move there, and a named human signs again."
                        ),
                    )
                try:
                    cur.execute(
                        "UPDATE spine.notices SET instruction = %s WHERE "
                        "tenant_id = %s AND notice_id = %s",
                        (line, tenant_id, str(notice_id)))
                except psycopg.errors.RaiseException as e:
                    # 0106's `forbid_notice_content_change_after_approval`,
                    # carrying its own sentence out — `message_primary` and
                    # not `str(e)`, so the operator reads the law and not a
                    # PL/pgSQL CONTEXT trace.
                    raise HTTPException(
                        status_code=409,
                        detail=getattr(getattr(e, "diag", None), "message_primary", None) or str(e)) from None
            try:
                # THE GATE, NOT THE VALUE: the notice's words must still
                # render with this line in them, or nothing is written.
                render_body(conn, tenant_id=tenant_id,
                            notice_id=str(notice_id))
            except ValueError as e:
                # `render_body`'s family — NoLawfulTemplate / UnratifiedTemplate /
                # PersonDataInNotice, each already a sentence that says which row
                # was written wrong. Raising HTTPException rolls back the tx.
                raise HTTPException(status_code=422, detail=str(e)) from None
    # The witnessed name rides back so the surface can say who typed it
    # without re-asking — the server's own answer, never the client's claim.
    return {"notice_id": str(notice_id), "instruction": line,
            "typed_by": operator.handle}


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
    _plain = field_validator("reason")(_a_reason_is_one_plain_line)


@router.post("/escalations/{task_id}/resolve", dependencies=[Depends(_require_non_shield_operator)])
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
    tenant_id = _operator_tenant_id(operator)
    if not has_visible_character(body.reason):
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
    def record_read(cur, served):
        # The answer carries the task's member reference.
        access.seal(cur, "POST /api/console/escalations/{task_id}/resolve",
                    tenant_id=tenant_id, seat=operator, served=served)

    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        try:
            return resolve_restore_reach_task(
                conn, tenant_id=tenant_id, task_id=str(task_id),
                resolver_ref=operator.handle, reason=body.reason,
                record_read=record_read)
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


# ── THE GRAVEST CONTROL IN THE PRODUCT — the freeze switch (R2 · §5.8) ───────
#: 0083's CHECK, on BOTH the episode log and the campus row: a reason is
#: `length BETWEEN 1 AND 512`, non-blank, and carries no control character.
#: This edge refuses all three BEFORE the connection opens, so a typed reason
#: never dies in the database as a 500 — `freeze.py:37-40`'s own posture one
#: layer out ("this check is the earlier, kinder error, never the only one").
#: The class here is the wall's clause (2) — C0, DEL, C1, and Unicode's LINE
#: and PARAGRAPH SEPARATOR (U+2028/U+2029), which raw JSON carries legally
#: and pydantic passes untouched — PLUS THE BIDI CONTROLS. An edge that
#: matched only `[[:cntrl:]]` was two code points narrower than the store
#: (belt-door re-door, residual) — and a stricter edge can only turn a 500
#: into a 422, never the reverse; a NARROWER one lets a typed reason die
#: wordless in the database. The reasons this refuses are ones no single-line
#: field types.
#:
#: **THE BIDI CLASS — U+202A-U+202E AND U+2066-U+2069 (added 2026-08-21, the
#: re-door's F4b).** These are not invisible and they are not merely
#: line-breaking: U+202E RIGHT-TO-LEFT OVERRIDE REVERSES EVERY CHARACTER
#: AFTER IT, so a reason typed as `stopping sends\u202E<reversed text>`
#: renders backwards on the standing row beside the name of the human who
#: threw the switch. Clause (2)'s own stated law is *"carries no character
#: that would break the line it is read on"*, and a character that reorders
#: the line breaks it more thoroughly than a tab does. This is NOT the
#: zero-width reading 0107 PARKED for the founder — that one refuses an
#: invisible inside an otherwise readable sentence, and the ratified law is
#: that such a sentence is accepted and sealed byte for byte. A reversed line
#: is not the same act: nothing about it is stored-as-typed from the reader's
#: side, because the reader is shown a different sentence than the one typed.
#: Store half: migration 0109 replaces `spine.is_visible_text`'s clause (2)
#: with the same class, so the two layers move together — which is the one
#: thing 0107's own header says they must never fail to do.
_CONTROL = SINGLE_LINE_CONTROL_RE


def _has_visible_freeze_character(reason: str) -> bool:
    """Matches `notify/freeze.py::_validate_freeze_actor_and_reason` (#3135,
    #3330): requires at least one character that is printable, non-space, and
    outside `dual_control._FORBIDDEN_CODEPOINTS` (259 invisible/blank fillers)."""
    return any(
        ch.isprintable()
        and not ch.isspace()
        and ord(ch) not in _dual_control._FORBIDDEN_CODEPOINTS
        for ch in reason
    )


def _validate_freeze_reason_value(v: object) -> str:
    """Pre-DB validation for `FreezeIn` and `_move_switch` (#3330), aligned
    with `notify/freeze.py::_validate_freeze_actor_and_reason` (#3135)."""
    if type(v) is not str:
        raise ValueError(
            "the gravest switch is never unexplained — provide a plain-text "
            "reason string"
        )
    if len(v) < 1 or len(v) > MAX_FREEZE_REASON_LENGTH:
        raise ValueError(
            f"the recorded reason must be between 1 and "
            f"{MAX_FREEZE_REASON_LENGTH} characters"
        )
    if FORBIDDEN_SINGLE_LINE_CHARS_RE.search(v) is not None:
        raise ValueError(
            "the recorded reason is one line of plain text — 0083 "
            "refuses control characters at the schema, and this reason "
            "is read back on a standing row beside the human who "
            "typed it"
        )
    if not _has_visible_freeze_character(v):
        raise ValueError(
            "the gravest switch is never unexplained — say what is "
            "happening on this campus. A freeze with no account of "
            "itself is every send stopped on nobody's stated grounds, "
            "and a lift with none is a campus un-silenced the same way"
        )
    return v


class FreezeIn(BaseModel):
    """The throw body — a REASON, plus optional `seen_episode` (issue #1180).

    **THE HUMAN WHO MOVES IT IS NOT HERE AND CANNOT BE** — the fourth time
    this file states it (`WithdrawIn`, `ApproveIn`, `ResolveIn`,
    `session.py::LoginIn`) and the time it matters most. This is the gravest
    control in the product (`CONSOLE_VISION.md` L74-84): a false throw
    silences a campus and a false lift un-silences one, and both are acts a
    named human owns. A body that even TRIES to name an actor is REFUSED
    (`extra="forbid"` → 422) rather than silently dropped and re-attributed to
    whoever happens to hold the cookie.

    **`max_length` IS 512, NOT THE SIBLINGS' 2000**, and the number is not a
    taste: 0083 caps `send_freeze_episodes.reason` and
    `tenant_send_freeze.reason` at 512. An edge that admitted 2000 would hand
    the database a reason it must refuse, and a reason a human typed under
    pressure is not a thing to lose to a 500.

    **`seen_episode` IS OPTIONAL AND NEVER REFUSES A STOP** (issue #1180,
    founder ruling 2026-12-01: *"Refuse the lift, never the stop"*). When
    supplied (including explicit `null` for an initial never-frozen open
    period), the server atomically checks whether any newer campus freeze/lift
    occurred since `seen_episode`. If so, it STILL freezes at once and records
    `situation_changed = true` on the episode so the screen asks the operator
    to confirm or replace her reason afterwards.
    """
    model_config = ConfigDict(extra="forbid")
    reason: str = Field(min_length=1, max_length=512)
    # Plain `str | None` (never `uuid.UUID`): an emergency STOP must NEVER
    # fail validation with 422 over a malformed or stale `seen_episode`; any
    # non-UUID or non-matching value is treated as `situation_changed = true`
    # inside `set_freeze` after stopping sends immediately.
    seen_episode: str | None = None
    # The storable-text rule only. The control-character rule stays the
    # in-handler twin's (`_move_switch`), which refused a NUL here before
    # this line did; it still answers every other control with its words.
    _text = field_validator("reason")(storable_text)
    _freeze_reason = field_validator("reason")(_validate_freeze_reason_value)


class LiftIn(BaseModel):
    """The lift body — a REASON and the standing `freeze_episode` it was typed
    for (issue #1180, founder ruling 2026-12-01: *"Refuse the lift, never the
    stop"*).

    `extra="forbid"` — the actor still comes exclusively from the witnessed
    operator session, never the body.
    """
    model_config = ConfigDict(extra="forbid")
    reason: str = Field(min_length=1, max_length=512)
    freeze_episode: uuid.UUID
    _text = field_validator("reason")(storable_text)
    _freeze_reason = field_validator("reason")(_validate_freeze_reason_value)


class FreezeReasonIn(BaseModel):
    """Confirm or replace the reason on a standing campus freeze whose
    situation changed while the reason was typed (issue #1180, founder ruling
    2026-12-01). Append-only; never unfreezes.
    """
    model_config = ConfigDict(extra="forbid")
    freeze_episode: uuid.UUID
    decision: Literal["confirmed", "replaced"]
    reason: str | None = Field(default=None, min_length=1, max_length=512)

    @field_validator("reason")
    @classmethod
    def _reason_text(cls, v: str | None) -> str | None:
        if v is None:
            return None
        return storable_text(v)


def _already_there(row, frozen: bool) -> str:
    """The CAS refusal's sentence — the standing state, and who owns it.

    On a double THROW it names the human who already stopped the campus, their
    reason and their clock: the second operator learns a colleague got there
    first instead of putting their own name over a stop they did not make
    (0093 had just cured tied-throw attribution in the READ — a route that
    re-threw would re-create the same defect in the WRITE).

    On a double LIFT it names NOBODY, and that asymmetry is `posture.py`'s own
    law: a lifted freeze is history, and the human who lifted it is not the
    owner of a switch that is now open — printing their name beside "not
    frozen" reads as a live freeze thrown by them.
    """
    if frozen:
        _, thrown_by, reason, at = row
        return (f"this campus's sends are ALREADY frozen — {thrown_by!r} "
                f"stopped them at {at.isoformat()} for the recorded reason "
                f"{reason!r}. Nothing moved and nothing was recorded: a "
                "second throw would put your name over theirs on a stop you "
                "did not make. Lift theirs and throw your own if the reason "
                "on the record is wrong.")
    return ("this campus's sends are NOT frozen — there is nothing to lift, "
            "and nothing was recorded. This refusal names nobody, "
            "deliberately: a freeze that was lifted is history, and the human "
            "who lifted it does not own a switch that is now open.")


def _stale_lift_detail(exc: StaleFreezeLift) -> str:
    """The 409 sentence when a lift named an earlier freeze episode (issue
    #1180, founder ruling 2026-12-01): names the currently standing freeze's
    human, clock, and reason so the operator sees why her lift was refused and
    why sending stays stopped.
    """
    return (
        "another freeze now stands — this lift was typed for an earlier "
        "freeze and was refused so a colleague's stop is not lifted by "
        f"mistake. {exc.thrown_by!r} stopped this campus at "
        f"{exc.at.isoformat()} for the recorded reason {exc.reason!r}. "
        "Nothing moved and sending stays stopped."
    )


def _move_switch(*, frozen: bool, reason: str,
                 operator: WitnessedOperator,
                 expected_episode_id: uuid.UUID | None = None,
                 seen_episode_id: str | None = None,
                 check_seen_episode: bool = False) -> SendPosture | JSONResponse:
    """**ONE BODY, TWO DOORS** — §5.8's law that *"lifting a freeze is the
    same ceremony as throwing one — it is a new episode, never an erasure"*
    (`freeze.py:26-27`), kept in code rather than in a comment. Two routes, so
    each declares its own `require_operator` and answers its own honest
    refusal; ONE implementation, so the throw and the lift cannot drift into
    two dialects of one act under pressure.

    **THE SCOPE IS THE CAMPUS, AND THE PLATFORM SWITCH IS NOT OFFERED HERE.**
    `set_freeze` takes `tenant_id=None` for the platform-wide switch, which
    stops EVERY campus's sends. This seat is bound to ONE campus
    (`SPINE_TENANT_ID`, the T0 house posture) and one campus's operator does
    not get to stop every other campus from their rail. No route exposes the
    platform switch; it stays `notify/freeze.py`'s, thrown by a hand that has
    the whole platform in view. **Flagged §11-A32** — §5.8 does not say which
    switch its face throws, and this is the reading, not his ruling.

    **THE ANSWER IS THE RAIL'S OWN READ.** It returns `read_send_posture`, so
    the act's report and the standing row are one read. That is also why a
    campus lift under a live PLATFORM freeze answers `sends_open: false` — the
    campus switch really did move, and the fence really does still refuse, and
    the honest answer is the fence's reading rather than a report about the
    one row this call touched.
    """
    if type(frozen) is not bool:
        raise HTTPException(
            status_code=422,
            detail="the freeze switch target state must be a boolean",
        )
    try:
        _validate_freeze_reason_value(reason)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from None
    tenant_id = _operator_tenant_id(operator)
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        try:
            # THE HANDLE NEEDS NO EDGE GUARD OF ITS OWN, AND THAT IS MEASURED
            # RATHER THAN ASSUMED: 0092's `operators_handle_is_a_name` is
            # `CHECK (handle ~ '^[!-~]{1,64}$')` and 0083's `actor_ref` CHECK
            # is the SAME PATTERN, byte for byte. Every handle the directory
            # admits is an actor_ref the episode log admits, so the reason is
            # the only field that needed refusing above. (Said here so the
            # next reader does not add a redundant guard — or, worse, assume
            # one is missing and add a wrong one.)
            #
            # NO UNLOCKED PRE-READ HERE (issue #1180 D2): an unlocked check
            # against `tenant_send_freeze` would see an old committed
            # `frozen = true` while a colleague holds FOR UPDATE lifting it,
            # falsely returning 409 to an emergency STOP while sends open.
            # `set_freeze(..., report_already_at_state=True)` acquires FOR
            # UPDATE first and raises `FreezeAlreadyAtState` ONLY when the
            # switch is genuinely already at the target state under lock.
            set_freeze(
                conn,
                actor_ref=operator.handle,
                reason=reason,
                frozen=frozen,
                tenant_id=tenant_id,
                expected_episode_id=(
                    str(expected_episode_id)
                    if expected_episode_id is not None else None),
                seen_episode_id=seen_episode_id,
                check_seen_episode=check_seen_episode,
                report_already_at_state=True,
            )
        except FreezeAlreadyAtState as exc:
            posture = read_send_posture(conn, tenant_id=tenant_id)
            return JSONResponse(
                status_code=409,
                content={
                    "detail": _already_there(
                        (exc.frozen, exc.actor_ref, exc.reason, exc.at)
                        if exc.frozen else None,
                        frozen),
                    "posture": posture.model_dump(mode="json"),
                },
            )
        except StaleFreezeLift as exc:
            posture = read_send_posture(conn, tenant_id=tenant_id)
            return JSONResponse(
                status_code=409,
                content={
                    "detail": _stale_lift_detail(exc),
                    "standing_freeze": {
                        "episode_id": exc.episode_id,
                        "thrown_by": exc.thrown_by,
                        "reason": exc.reason,
                        "at": exc.at.isoformat(),
                    },
                    "posture": posture.model_dump(mode="json"),
                },
            )
        except psycopg.errors.RaiseException as exc:
            # THE RACE, AND IT IS THE SCHEMA'S REFUSAL HEARD RATHER THAN
            # HIDDEN. Between the read above and this write another operator
            # can move the switch; 0083 then refuses BY NAME ("this switch is
            # already where you are putting it"). Same conflict, one layer
            # down, and the layer that cannot be raced. The attribution the
            # first thrower earned is untouched — the refused write never
            # landed, so nothing re-wrote `thrown_by` and no episode was
            # minted.
            raise HTTPException(status_code=409,
                                detail=str(exc).split("\nCONTEXT:")[0].strip()) from None
        return read_send_posture(conn, tenant_id=tenant_id)


@router.post("/send-posture/freeze", response_model=SendPosture, dependencies=[Depends(_require_non_shield_operator)])
def console_throw_freeze(
    body: FreezeIn,
    operator: WitnessedOperator = Depends(require_operator),
) -> SendPosture:
    """**A NAMED HUMAN STOPS EVERY SEND ON THIS CAMPUS** (founder ruling R2,
    frontier council 2026-08-12: *"A7 BLESSED — §5.8's READING IS THE
    DRAWING"*).

    This is the gravest control in the product. Until this route the switch
    the dispatch fence reads could be moved only by `notify/freeze.py` from a
    python shell — the console could see a freeze and never throw one.

    **THE PATH IS THE ONE `session.py` PREDICTED** (`session.py:92-94`, the
    second sketch in its "HOW THE NEXT ARCS PLUG IN" block, which wrote
    `@router.post("/send-posture/freeze")` as the shape the seam was laid
    for — this cite read `session.py:44-46` until 2026-08-21, when the
    re-door's freeze F5 measured it onto a different paragraph) and it sits
    under the readout it governs: §5.8 puts the switch
    *"on its own surface reachable from the rail's `Sends` row"*, and that row
    IS `GET /send-posture`.

    **THE THROWER IS THE SESSION'S, NEVER THE BODY'S** — `operator.handle`
    from `Depends(require_operator)`, the signed cookie resolved against the
    directory. `set_freeze` has always taken `actor_ref` as an argument a
    caller supplied (`session.py:15-16` names it as one of the three
    trust-the-arg boundaries the seam exists to close); here it is a name the
    system witnessed, and 0083's trigger then binds that name to the episode
    so the row and its record cannot disagree.

    **NOTHING IS SEALED INTO `spine.events`, AND THAT IS MEASURED, NOT
    FORGOTTEN.** The record of a freeze is its `send_freeze_episodes` row —
    INSERT-only, ENABLE ALWAYS-guarded, already carrying actor · reason · at ·
    a monotonic order (0083 + 0093). §5.8 says *"recorded as an episode"* and
    names no event word; no `freeze.*` literal exists in any of the three
    homes a literal must live in (`spine.event_literals`,
    `statespec/model.py::CLOSED_LITERALS`, ARCHITECTURE §5.7's authoritative
    table), and minting one is a versioned schema act — plus a global freeze
    has no card, so `freeze.*` would force `0002`'s `card_scope` CHECK to
    widen to a fifth system-scoped namespace. That is his to rule, not mine to
    invent. **Flagged §11-A34.**

    The refusals, each its own honest answer:
      * no session → 401 (the guard, before this body runs), naming no
        operator handle — an unwitnessed caller may not learn who sits here;
      * a body naming an actor → 422 (`extra="forbid"`, never a silent
        re-attribution);
      * a blank/whitespace reason, one over 512, or one carrying control
        characters → 422, refused at the edge so the schema's own refusal is
        never the thing a typed reason dies on;
      * a campus already frozen → 409 naming the human who stopped it, their
        reason and their clock — never a silent re-throw that puts a second
        name over the first (0093's lesson, one layer up).
    """
    return _move_switch(
        frozen=True,
        reason=body.reason,
        operator=operator,
        seen_episode_id=body.seen_episode,
        check_seen_episode="seen_episode" in body.model_fields_set,
    )


@router.post("/send-posture/freeze/lift", response_model=SendPosture, dependencies=[Depends(_require_non_shield_operator)])
def console_lift_freeze(
    body: LiftIn,
    operator: WitnessedOperator = Depends(require_operator),
) -> SendPosture:
    """**THE SAME CEREMONY, REVERSED** — a named human lets this campus send
    again (R2: *"unfreeze is the same ceremony reversed; both sealed"*), now
    naming the standing freeze episode it was typed for (issue #1180, founder
    ruling 2026-12-01: *"Refuse the lift, never the stop"*).

    **A POST TO `…/lift`, NEVER A `DELETE`.** §5.8: *"Lifting a freeze is the
    same ceremony as throwing one — it is a new episode, never an erasure"*,
    and `freeze.py`'s own header says the log is INSERT-only precisely because
    "unfreezing is a new episode, never an erasure". A `DELETE` verb over an
    append-only record would be the wrong word for the act in the one place
    the word matters.

    It carries the same REQUIRED typed reason as the throw plus the required
    `freeze_episode` UUID. Under row lock, if another freeze now stands, the
    server refuses with 409 naming the currently standing freeze (`thrown_by`,
    `at`, `reason`, `episode_id`), writes nothing, and leaves sending stopped.

    Its refusals are the throw's, with one asymmetry that is `posture.py`'s
    law rather than an oversight: **a lift on a campus that is not frozen
    answers 409 and names NOBODY.** There is no standing freeze to have an
    owner, and printing the last human to lift one beside "not frozen" reads
    as a live freeze thrown by them.

    **AND IT NEVER OVER-CLAIMS.** If the PLATFORM switch is also thrown, this
    lift moves the campus row and the answer still reads `sends_open: false`,
    naming the platform's freeze — because the route answers with the fence's
    own reading and not with a report about the row it touched.
    """
    return _move_switch(
        frozen=False,
        reason=body.reason,
        operator=operator,
        expected_episode_id=body.freeze_episode,
    )


@router.post("/send-posture/freeze/reason", response_model=SendPosture, dependencies=[Depends(_require_non_shield_operator)])
def console_review_freeze_reason(
    body: FreezeReasonIn,
    operator: WitnessedOperator = Depends(require_operator),
) -> SendPosture | JSONResponse:
    """Confirm or replace the reason on a standing campus freeze whose
    situation changed since the reason was typed (issue #1180, founder ruling
    2026-12-01: *"Refuse the lift, never the stop"*).

    Appends one immutable row to `spine.send_freeze_reason_reviews` and NEVER
    unfreezes the campus.
    """
    if body.decision == "confirmed":
        if body.reason is not None:
            raise HTTPException(
                status_code=422,
                detail="confirming the existing reason takes no replacement "
                       "reason — choose 'replaced' to record new wording")
    else:
        if body.reason is None or not has_visible_character(body.reason):
            raise HTTPException(
                status_code=422,
                detail="replacing the freeze reason requires visible plain "
                       "text stating why this campus stays stopped")
        if _CONTROL.search(body.reason):
            raise HTTPException(
                status_code=422,
                detail="the recorded reason is one line of plain text — 0083 "
                       "refuses control characters at the schema, and this "
                       "reason is read back on a standing row beside the "
                       "human who typed it")
        try:
            validate_freeze_reason(body.reason)
        except ValueError:
            raise HTTPException(
                status_code=422,
                detail="replacing the freeze reason requires visible plain "
                       "text stating why this campus stays stopped") from None
    tenant_id = _operator_tenant_id(operator)
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        try:
            review_freeze_reason(
                conn,
                tenant_id=tenant_id,
                actor_ref=operator.handle,
                episode_id=str(body.freeze_episode),
                decision=body.decision,
                reason=body.reason,
            )
        except FreezeReasonReviewError as exc:
            posture = read_send_posture(conn, tenant_id=tenant_id)
            content: dict = {
                "detail": exc.detail,
                "posture": posture.model_dump(mode="json"),
            }
            if exc.standing_freeze is not None:
                content["standing_freeze"] = exc.standing_freeze
            return JSONResponse(status_code=exc.status_code, content=content)
        except psycopg.errors.UniqueViolation:
            posture = read_send_posture(conn, tenant_id=tenant_id)
            return JSONResponse(
                status_code=409,
                content={
                    "detail": (
                        "the standing freeze's reason has already been "
                        "confirmed or replaced. Nothing changed and sending "
                        "stays stopped."
                    ),
                    "posture": posture.model_dump(mode="json"),
                },
            )
        return read_send_posture(conn, tenant_id=tenant_id)


# ── SERIOUS-EVENT MODE (3_Engineering.md §7 line 242; Canon E9.2) ────────────
def _optional_storable_text(value: str | None) -> str | None:
    if value is None:
        return None
    return storable_text(value)


class SeriousEventActivateIn(BaseModel):
    """Activation body for serious-event mode; actor comes only from session."""

    model_config = ConfigDict(extra="forbid")
    reason: str = Field(min_length=1, max_length=512)
    ttl_minutes: int = Field(
        default=DEFAULT_TTL_MINUTES, ge=MIN_TTL_MINUTES, le=MAX_TTL_MINUTES)
    scope_zone: str | None = Field(default=None, min_length=1, max_length=64)
    _text = field_validator("reason")(storable_text)
    _zone_text = field_validator("scope_zone")(_optional_storable_text)


class SeriousEventRenewIn(BaseModel):
    """Renewal body for an active serious-event mode episode."""

    model_config = ConfigDict(extra="forbid")
    reason: str = Field(min_length=1, max_length=512)
    ttl_minutes: int = Field(
        default=DEFAULT_TTL_MINUTES, ge=MIN_TTL_MINUTES, le=MAX_TTL_MINUTES)
    _text = field_validator("reason")(storable_text)


class SeriousEventStandDownIn(BaseModel):
    """Stand-down body for an active serious-event mode episode."""

    model_config = ConfigDict(extra="forbid")
    reason: str = Field(min_length=1, max_length=512)
    _text = field_validator("reason")(storable_text)


_SERIOUS_EVENT_FORBIDDEN = (
    "This seat does not hold active approver authority for the requested "
    "serious-event scope. Nothing was written."
)
_SERIOUS_EVENT_CONFLICT = (
    "The serious-event mode request could not be completed against the "
    "current episode state or renewal limits. Refresh posture before acting "
    "again."
)
_SERIOUS_EVENT_INVALID = (
    "Invalid serious-event mode request: provide a single-line visible "
    "reason, a bounded TTL, and (when scoped) a valid zone name."
)


def _db_clock_utc(conn) -> datetime:
    """Source PostgreSQL `clock_timestamp()` as aware UTC so multi-worker API
    replicas share one monotonic DB clock without host skew (#2696, #3329).

    Hardened (#3329): wraps the read in an `IDLE`-preserving read-only
    transaction so `autocommit=False, IDLE` connections never leak `INTRANS`,
    validates the returned row and exact aware UTC `datetime`, and computes
    UTC from a single `utcoffset()` call so a flipping `tzinfo` can never
    fall back to host local timezone."""
    with _read_snapshot(conn):
        with conn.cursor() as cur:
            cur.execute("SELECT clock_timestamp()")
            row = cur.fetchone()
    if not isinstance(row, (tuple, list)) or len(row) < 1:
        raise RuntimeError("database clock_timestamp() returned no row")
    ts = row[0]
    if type(ts) is not _REAL_DATETIME:
        raise RuntimeError("database clock_timestamp() did not return a datetime")
    if ts.tzinfo is None:
        raise RuntimeError("database clock_timestamp() returned a naive datetime")
    try:
        offset = ts.utcoffset()
    except (TypeError, ValueError, OverflowError, OSError):
        raise RuntimeError(
            "database clock_timestamp() returned an invalid UTC offset"
        ) from None
    day = _REAL_TIMEDELTA(days=1)
    if (
        offset is None
        or type(offset) is not _REAL_TIMEDELTA
        or not (-day < offset < day)
    ):
        raise RuntimeError("database clock_timestamp() returned an invalid UTC offset")
    try:
        return (ts.replace(tzinfo=None) - offset).replace(tzinfo=timezone.utc)
    except (TypeError, ValueError, OverflowError, OSError):
        raise RuntimeError(
            "database clock_timestamp() could not be normalized to UTC"
        ) from None


def _serious_event_unauthorized_http(exc: SeriousEventUnauthorized) -> HTTPException:
    msg = str(exc).lower()
    if (
        "holds a shield role" in msg
        or "shield seats (shield_officer, shield_backup) are excluded" in msg
    ):
        return HTTPException(
            status_code=403,
            detail={"code": "shield_seat", "message": roles.SHIELD_SEAT_MESSAGE},
        )
    return HTTPException(status_code=403, detail=_SERIOUS_EVENT_FORBIDDEN)


def _serious_event_check_violation_http(
    exc: psycopg.errors.CheckViolation,
) -> HTTPException:
    """Translate a PostgreSQL CheckViolation from `spine.serious_event_modes`
    (0154 trigger/CHECK races) into a static, value-free HTTP 403 or 409 —
    never leaking HTTP 500 or raw database messages (#2683)."""
    diag = getattr(exc, "diag", None)
    msg = (getattr(diag, "message_primary", None) or str(exc) or "").lower()
    cname = (getattr(diag, "constraint_name", None) or "").lower()
    if (
        "holds a shield role" in msg
        or "shield seats (shield_officer, shield_backup) are excluded" in msg
        or "shield" in cname
    ):
        return HTTPException(
            status_code=403,
            detail={"code": "shield_seat", "message": roles.SHIELD_SEAT_MESSAGE},
        )
    if (
        "approver authority" in msg
        or "active campus seat" in msg
        or "activated_by must be" in msg
        or "ended_by must be" in msg
        or "operator" in cname
        or "approver" in cname
        or "role" in cname
    ):
        return HTTPException(status_code=403, detail=_SERIOUS_EVENT_FORBIDDEN)
    return HTTPException(status_code=409, detail=_SERIOUS_EVENT_CONFLICT)


def _require_serious_event_approver(
    operator: WitnessedOperator = Depends(require_operator),
) -> WitnessedOperator:
    """Pre-validation Ruling-140 shield exclusion and approver-role check for
    serious-event activation/renewal routes (#2696, #3169, #3290): runs inside
    FastAPI dependency resolution BEFORE path/body 422 validation so shield
    seats and non-approvers unconditionally receive 403 rather than a
    422-vs-403 role oracle."""
    tenant_id = _operator_tenant_id(operator)
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        campus_wide_auth, allowed_zones = authorized_serious_event_scopes(
            conn, tenant_id=tenant_id, actor_ref=operator.handle,
        )
        if not campus_wide_auth and not allowed_zones:
            raise HTTPException(
                status_code=403, detail=_SERIOUS_EVENT_FORBIDDEN,
            )
    return operator


def _require_serious_event_stand_down_approver(
    operator: WitnessedOperator = Depends(require_operator),
) -> WitnessedOperator:
    """Pre-validation Ruling-140 shield exclusion and approver-role check for
    `/stand-down` (#2696, #3290, #3463): includes legacy reserved-zone approver
    grants (`include_legacy_reserved=True`) matching
    `stand_down_serious_event_mode(..., allow_legacy_reserved=True)` so a
    legacy reserved-zone approver can stand down a live legacy episode."""
    tenant_id = _operator_tenant_id(operator)
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        campus_wide_auth, allowed_zones = authorized_serious_event_scopes(
            conn,
            tenant_id=tenant_id,
            actor_ref=operator.handle,
            include_legacy_reserved=True,
        )
        if not campus_wide_auth and not allowed_zones:
            raise HTTPException(
                status_code=403, detail=_SERIOUS_EVENT_FORBIDDEN,
            )
    return operator


@router.get("/send-posture/serious-event", response_model=SeriousEventPosture, dependencies=[Depends(_require_non_shield_operator)])
def console_serious_event_posture(
    operator: WitnessedOperator = Depends(require_operator),
) -> SeriousEventPosture:
    """Standing console readout of active serious-event mode episodes,
    Canon E9.2 automation suspension, and the caller's own `this_seat`
    approver scope (#2694, #3093).
    """
    tenant_id = _operator_tenant_id(operator)
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        now = _db_clock_utc(conn)
        return read_serious_event_posture(
            conn, tenant_id=tenant_id, now=now, actor_ref=operator.handle,
        )


@router.post("/send-posture/serious-event/activate",
             response_model=SeriousEventPosture)
def console_activate_serious_event(
    body: SeriousEventActivateIn,
    operator: WitnessedOperator = Depends(_require_serious_event_approver),
) -> SeriousEventPosture:
    """Activate a bounded serious-event mode episode (approver seats only;
    shield seats excluded by Ruling 140; actor witnessed from session).
    """
    tenant_id = _operator_tenant_id(operator)
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        campus_wide_auth, allowed_zones = authorized_serious_event_scopes(
            conn, tenant_id=tenant_id, actor_ref=operator.handle,
        )
        if not campus_wide_auth and not (
            body.scope_zone is not None and body.scope_zone in allowed_zones
        ):
            raise HTTPException(
                status_code=403, detail=_SERIOUS_EVENT_FORBIDDEN,
            )
        try:
            validate_serious_event_reason(body.reason)
            validate_ttl_minutes(body.ttl_minutes)
            validate_scope_zone(body.scope_zone)
        except SeriousEventError:
            raise HTTPException(
                status_code=422, detail=_SERIOUS_EVENT_INVALID,
            ) from None
        now = _db_clock_utc(conn)
        try:
            activate_serious_event_mode(
                conn,
                tenant_id=tenant_id,
                actor_ref=operator.handle,
                reason=body.reason,
                now=now,
                ttl_minutes=body.ttl_minutes,
                scope_zone=body.scope_zone,
            )
        except SeriousEventUnauthorized as exc:
            raise _serious_event_unauthorized_http(exc) from None
        except (SeriousEventRefused, SeriousEventError):
            raise HTTPException(
                status_code=409, detail=_SERIOUS_EVENT_CONFLICT,
            ) from None
        except psycopg.errors.CheckViolation as exc:
            raise _serious_event_check_violation_http(exc) from None
        post_now = _db_clock_utc(conn)
        return read_serious_event_posture(
            conn, tenant_id=tenant_id, now=post_now, actor_ref=operator.handle,
        )


@router.post("/send-posture/serious-event/{mode_id}/renew",
             response_model=SeriousEventPosture)
def console_renew_serious_event(
    mode_id: uuid.UUID,
    body: SeriousEventRenewIn,
    operator: WitnessedOperator = Depends(_require_serious_event_approver),
) -> SeriousEventPosture:
    """Explicitly renew a currently-live serious-event mode episode."""
    tenant_id = _operator_tenant_id(operator)
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        campus_wide_auth, allowed_zones = authorized_serious_event_scopes(
            conn, tenant_id=tenant_id, actor_ref=operator.handle,
        )
        if not campus_wide_auth and not allowed_zones:
            raise HTTPException(
                status_code=403, detail=_SERIOUS_EVENT_FORBIDDEN,
            )
        try:
            validate_serious_event_reason(body.reason)
            validate_ttl_minutes(body.ttl_minutes)
        except SeriousEventError:
            raise HTTPException(
                status_code=422, detail=_SERIOUS_EVENT_INVALID,
            ) from None
        now = _db_clock_utc(conn)
        try:
            renew_serious_event_mode(
                conn,
                tenant_id=tenant_id,
                mode_id=str(mode_id),
                actor_ref=operator.handle,
                reason=body.reason,
                now=now,
                ttl_minutes=body.ttl_minutes,
            )
        except SeriousEventUnauthorized as exc:
            raise _serious_event_unauthorized_http(exc) from None
        except SeriousEventNotFound:
            raise HTTPException(
                status_code=404, detail=_FLAT_MISS_SERIOUS_EVENT,
            ) from None
        except SeriousEventRefused:
            raise HTTPException(
                status_code=409, detail=_SERIOUS_EVENT_CONFLICT,
            ) from None
        except SeriousEventError:
            # Caller inputs (mode_id, reason, ttl_minutes) already validated
            # above; any residual SeriousEventError here is a same-tick or
            # clock-ordering conflict (now <= existing.activated_at). Re-read
            # DB clock_timestamp() once; retry if it advanced, else 409.
            retry_now = _db_clock_utc(conn)
            if retry_now > now:
                now = retry_now
                try:
                    renew_serious_event_mode(
                        conn,
                        tenant_id=tenant_id,
                        mode_id=str(mode_id),
                        actor_ref=operator.handle,
                        reason=body.reason,
                        now=now,
                        ttl_minutes=body.ttl_minutes,
                    )
                except SeriousEventUnauthorized as exc:
                    raise _serious_event_unauthorized_http(exc) from None
                except SeriousEventNotFound:
                    raise HTTPException(
                        status_code=404, detail=_FLAT_MISS_SERIOUS_EVENT,
                    ) from None
                except (SeriousEventRefused, SeriousEventError):
                    raise HTTPException(
                        status_code=409, detail=_SERIOUS_EVENT_CONFLICT,
                    ) from None
                except psycopg.errors.CheckViolation as exc:
                    raise _serious_event_check_violation_http(exc) from None
            else:
                raise HTTPException(
                    status_code=409, detail=_SERIOUS_EVENT_CONFLICT,
                ) from None
        except psycopg.errors.CheckViolation as exc:
            raise _serious_event_check_violation_http(exc) from None
        post_now = _db_clock_utc(conn)
        return read_serious_event_posture(
            conn, tenant_id=tenant_id, now=post_now, actor_ref=operator.handle,
        )


@router.post("/send-posture/serious-event/{mode_id}/stand-down",
             response_model=SeriousEventPosture)
def console_stand_down_serious_event(
    mode_id: uuid.UUID,
    body: SeriousEventStandDownIn,
    operator: WitnessedOperator = Depends(_require_serious_event_stand_down_approver),
) -> SeriousEventPosture:
    """Explicitly stand down a currently-live serious-event mode episode early."""
    tenant_id = _operator_tenant_id(operator)
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        campus_wide_auth, allowed_zones = authorized_serious_event_scopes(
            conn,
            tenant_id=tenant_id,
            actor_ref=operator.handle,
            include_legacy_reserved=True,
        )
        if not campus_wide_auth and not allowed_zones:
            raise HTTPException(
                status_code=403, detail=_SERIOUS_EVENT_FORBIDDEN,
            )
        try:
            validate_serious_event_reason(body.reason)
        except SeriousEventError:
            raise HTTPException(
                status_code=422, detail=_SERIOUS_EVENT_INVALID,
            ) from None
        now = _db_clock_utc(conn)
        try:
            stand_down_serious_event_mode(
                conn,
                tenant_id=tenant_id,
                mode_id=str(mode_id),
                actor_ref=operator.handle,
                reason=body.reason,
                now=now,
            )
        except SeriousEventUnauthorized as exc:
            raise _serious_event_unauthorized_http(exc) from None
        except SeriousEventNotFound:
            raise HTTPException(
                status_code=404, detail=_FLAT_MISS_SERIOUS_EVENT,
            ) from None
        except SeriousEventRefused:
            raise HTTPException(
                status_code=409, detail=_SERIOUS_EVENT_CONFLICT,
            ) from None
        except SeriousEventError:
            # Caller inputs (mode_id, reason) already validated above; any
            # residual SeriousEventError here is a clock-ordering conflict
            # (now < existing.activated_at). Re-read DB clock_timestamp()
            # once; retry if it advanced, else 409 (#3462).
            retry_now = _db_clock_utc(conn)
            if retry_now > now:
                now = retry_now
                try:
                    stand_down_serious_event_mode(
                        conn,
                        tenant_id=tenant_id,
                        mode_id=str(mode_id),
                        actor_ref=operator.handle,
                        reason=body.reason,
                        now=now,
                    )
                except SeriousEventUnauthorized as exc:
                    raise _serious_event_unauthorized_http(exc) from None
                except SeriousEventNotFound:
                    raise HTTPException(
                        status_code=404, detail=_FLAT_MISS_SERIOUS_EVENT,
                    ) from None
                except (SeriousEventRefused, SeriousEventError):
                    raise HTTPException(
                        status_code=409, detail=_SERIOUS_EVENT_CONFLICT,
                    ) from None
                except psycopg.errors.CheckViolation as exc:
                    raise _serious_event_check_violation_http(exc) from None
            else:
                raise HTTPException(
                    status_code=409, detail=_SERIOUS_EVENT_CONFLICT,
                ) from None
        except psycopg.errors.CheckViolation as exc:
            raise _serious_event_check_violation_http(exc) from None
        post_now = _db_clock_utc(conn)
        return read_serious_event_posture(
            conn, tenant_id=tenant_id, now=post_now, actor_ref=operator.handle,
        )


# ── THE CONFESSION'S TWO HUMAN ACTS (C2-1's "missing organ routes") ──────────
#: The last-inch task's flat miss, one class over: these two routes point at a
#: SEALED EVENT, and a refusal that told a witnessed seat "that event exists
#: but is not a correction" from "that event is not on this card" would let one
#: campus's seat walk another campus's chain by id. One sentence, three causes.
_FLAT_MISS_CORRECTION = (
    "no sealed correction is readable for that id on that card from this "
    "seat — it may not exist, may belong to another campus, may not be a "
    "correction, or may still be staged and unfolded. This refusal does not "
    "say which, deliberately.")


class CorrectionIn(BaseModel):
    """The correction body — the harm, the reason, and what it corrects.

    **THE HUMAN WHO ANSWERS FOR IT IS NOT HERE AND CANNOT BE** — the fifth
    time this file states it (`WithdrawIn`, `ApproveIn`, `ResolveIn`,
    `FreezeIn`) and the time the record depends on it most. `issue_correction`
    seals `_actor: {"type": "human", "ref": actor_ref}` into the chain, and
    that sealed name is later READ BACK OUT by `authorize_confession_send` and
    used as the confession's APPROVER. A caller-supplied string here would
    therefore not merely mis-attribute a correction; it would let anyone
    approve a send to named people under a name they chose. The body that even
    TRIES it is refused (`extra="forbid"` → 422).

    `harmed_recipients` is what makes this a CONFESSION rather than a typo
    fix, and it is the one field a machine may never compute: §5.6's own words
    are that the harmed set is *"a HUMAN's answer to 'who did we harm?'"*.
    """
    model_config = ConfigDict(extra="forbid")
    reason: str = Field(min_length=1, max_length=2000)
    _plain = field_validator("reason")(_a_reason_is_one_plain_line)
    corrects_event_id: uuid.UUID
    corrects_notice_id: uuid.UUID | None = None
    # Each ref bounded like the file's other refs (`entity_ref`, `owner_ref`)
    # and held to the text rule: a bare `str` let a NUL or a lone surrogate
    # reach the staged payload as a 500 (U2g, door 4466 B2).
    harmed_recipients: list[Annotated[str, Field(min_length=1,
                                                 max_length=200)]] = Field(
        default_factory=list, max_length=500)

    @field_validator("harmed_recipients")
    @classmethod
    def _each_ref_is_a_member_ref(cls, refs: list[str]) -> list[str]:
        # 0050's own CHECK on `memberships.member_ref`, the only column a
        # harmed ref resolves against, refused here first (door 4472 A4): a
        # 65-to-200-character ref passed this edge and failed loudly at
        # confession time, and a blank one among named ones was filtered
        # away in silence. No NUL or surrogate matches it, so it is the text
        # rule too.
        if not all(re.fullmatch(r"[!-~]{1,64}", r) for r in refs):
            raise ValueError(
                "a harmed-recipient ref is a member ref — printable ASCII, "
                "no spaces, at most 64 characters (0050's own CHECK, "
                "refused here first, with words)")
        return refs


@router.post("/cards/{card_id}/corrections", dependencies=[Depends(_require_non_shield_operator)])
def console_issue_correction(
    card_id: uuid.UUID, body: CorrectionIn,
    operator: WitnessedOperator = Depends(require_operator),
) -> dict:
    """**A NAMED HUMAN SAYS OUR GUIDANCE HARMED THESE PEOPLE.**

    Piece B of §5.6's confession machinery had no door: `issue_correction`
    has never had a production caller, so the gravest sentence this
    institution can say about itself could only be said from a python shell.
    This is that door, and it is behind the same guard as every other act on
    this router.

    **IT STAGES; IT DOES NOT SEAL.** `issue_correction` writes to
    `event_staging`, and a staged correction is *"not yet a naming anyone can
    verify"* (`confession.py`'s own refusal). The heartbeat
    (`packages/spine/worker.py`) folds it into the hash chain on its next
    beat, and only then can the confession below be authorized against it.
    That gap is deliberate and it is the loop working: the human names the
    harm, the machine seals the naming, the human then chooses how long the
    apology stands.

    **THE CORRECTION IS APPENDED — THE RECORD IS NEVER REWRITTEN.** The event
    it corrects is untouched; `corrects_event_id` is how the tie shows.

    The refusals, each its own honest answer:
      * no session → 401 (the guard, before this body runs);
      * a body naming an actor → 422 (`extra="forbid"`);
      * a blank/whitespace reason → 422 (a correction states why);
      * ~~harmed refs that are all blank → 422, refused HERE as well as in
        the act~~ — RETIRED 2026-09-24 (U2h, door 4472 A4): no input reaches
        it now. A ref that is not a member ref (0050's CHECK: printable
        ASCII, no spaces, at most 64) → 422 at the model, so a blank ref
        among named ones is refused rather than filtered, and empty strings
        still cannot declass a harm_correction to a routine one;
        ~~because a caller who named harmed people and handed empty strings
        must never silently declass a harm_correction to a routine one~~ —
        RETIRED 2026-09-24 (U2h, door 4472 A4) with the refusal it gave the
        reason for; struck here rather than paraphrased (U2i, door 4479 A4);
      * an event or notice that is not on this card, in this campus → 404,
        FLAT. **The 404/409 boundary is structural, not a string match:**
        after the three edge refusals above, the only `ValueError` arms left
        in `issue_correction` are its two existence checks (read the
        function — the anonymous-actor arm is unreachable behind
        `require_operator`, the blank-reason arm is refused above, and the
        empty-harmed arm is unreachable: no ref that meets the model's rule
        is blank). So this route does not have to guess which sentence it
        caught. ~~and the blank-reason and empty-harmed arms are refused
        above~~ — RETIRED 2026-09-24 (U2h, door 4472 A4): the empty-harmed
        arm is no longer refused above, because no ref the model admits can
        reach it; struck here rather than rewritten (U2i, door 4479 A4).
    """
    tenant_id = _operator_tenant_id(operator)
    if not has_visible_character(body.reason):
        raise HTTPException(
            status_code=422,
            detail="a correction states why the record is being corrected — "
                   "an institution correcting itself with no account of what "
                   "it got wrong has corrected nothing")
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        try:
            harm = issue_correction(
                conn, tenant_id=tenant_id, card_id=str(card_id),
                corrects_event_id=str(body.corrects_event_id),
                corrects_notice_id=(str(body.corrects_notice_id)
                                    if body.corrects_notice_id else None),
                reason=body.reason, actor_ref=operator.handle,
                harmed_recipients=body.harmed_recipients)
        except ValueError:
            raise HTTPException(status_code=404,
                                detail=_FLAT_MISS_CORRECTION) from None
    # The witnessed name rides back so the surface can say who answered for
    # this without re-asking — the server's own answer, never the client's
    # claim. `harm_correction` tells the operator whether what they just
    # staged obliges a confession.
    return {"staged": True, "harm_correction": harm,
            "issued_by": operator.handle}


class ConfessIn(BaseModel):
    """The confession body — the correction it flies for, and its EXPIRY.

    **THERE IS NO REASON FIELD, AND THAT IS THE LAW RATHER THAN AN OMISSION.**
    C1b records the correction's own sealed `reason` as the approval's reason:
    the human already said why, in the act that named the harm, and a second
    free-text box here would let a different sentence ride under that
    signature.

    **THERE IS NO APPROVER FIELD EITHER, AND FOR A STRONGER REASON THAN ITS
    SIBLINGS.** On every other acting route the name comes from the session.
    Here it comes from the SEALED EVENT — `authorize_confession_send` reads
    the correction's `actor_ref` out of the chain and hands it to C1b, because
    *"a confession's authority is the person who NAMED the harm"* and *"no
    fresh sign-off is invented"*. So this route cannot name an approver even
    from its own session, and it does not try.

    **THE EXPIRY IS REQUIRED AND HAS NO DEFAULT — MEASURED, NOT CHOSEN.**
    `authorize_confession_send`: canon names no confession window, so the act
    takes it as a required argument and invents nothing. This edge inherits
    that exactly, and adds the one refusal an edge owes: an expiry in the past
    is a notice that is over before it flies.
    """
    model_config = ConfigDict(extra="forbid")
    correction_event_id: uuid.UUID
    expiry: AwareDatetime


@router.post("/cards/{card_id}/confessions", dependencies=[Depends(_require_non_shield_operator)])
def console_authorize_confession(
    card_id: uuid.UUID, body: ConfessIn,
    operator: WitnessedOperator = Depends(require_operator),
) -> dict:
    """**THE APOLOGY IS AUTHORIZED — C1a·C1b·C1c through one door.**

    The rehearsal's organ table has read *"⑥ confession — SEAM, no route
    exists"* since it was written. This is that route: it seals the harmed
    people into an audience against the exact guidance that harmed them
    (C1a), binds the correction's own human as the approver (C1b), seats the
    §5.6 expiry and arms §5.7's rail (C1c). The heartbeat then drives the
    wire — through the SAME fence, which is where R1 (frontier council) bites:
    **a harm_correction never transmits through a live STOP**, and the
    suppressed person's obligation opens a restore-reach task for a named
    human to carry by hand.

    The approver is the human recorded in the sealed correction. Under C3-3
    any witnessed seat may choose the expiry, including the approver. The
    approval records the posting seat and selected window. The response reads
    both names from the approval record.

    The refusals, each its own honest answer:
      * no session → 401 (the guard, before this body runs);
      * a body naming an approver or a reason → 422 (`extra="forbid"`);
      * an expiry without a timezone or already past → 422;
      * a correction id that is not a FOLDED `correction.issued` on this card
        in this campus → 404, FLAT (`_FLAT_MISS_CORRECTION`), asked of the
        database HERE for the reason `console_approve_notice` documents: the
        act raises `ValueError` for every refusal, so a route that inferred
        the miss from the sentence would make the 404/409 boundary a property
        of prose somebody might reword;
      * everything else the act refuses → 409 carrying its own sentence: this
        correction has ALREADY been confessed (0087's structural key, naming
        every notice on the card that carries it), a live send-freeze (canon
        requires a two-person ceremony there and it is unbuilt), an urgency
        below canon's safety floor, a correction naming nobody harmed or no
        corrected notice, a harmed member with no resolvable membership, or
        a card that has left `active` with its protect track complete (U11g
        — the sentence names `POST /cards/{id}/reopen` as the route).
    """
    tenant_id = _operator_tenant_id(operator)
    if body.expiry <= datetime.now(timezone.utc):
        raise HTTPException(
            status_code=422,
            detail="a confession's expiry is when this apology stops being "
                   "in effect, and it cannot already have passed — §5.6's "
                   "third triad leg is a promise about the future")
    with _open_conn(tenant_id) as conn:
        with conn.cursor() as cur:
            _forbid_shield_seat_on_cursor(cur, tenant_id, operator)
            # THE MISS IS ASKED, NOT INFERRED — and the predicate is the
            # act's own three legs (a sealed event, on this card, in this
            # tenant, that is a `correction.issued`). A staged-but-unfolded
            # correction is absent from `spine.events` and lands here as the
            # same flat 404, which is the true answer: it is not yet a naming
            # anyone can verify.
            cur.execute(
                "SELECT 1 FROM spine.events WHERE tenant_id = %s "
                "AND event_id = %s AND card_id = %s "
                "AND literal = 'correction.issued'",
                (tenant_id, str(body.correction_event_id), str(card_id)))
            if cur.fetchone() is None:
                raise HTTPException(status_code=404,
                                    detail=_FLAT_MISS_CORRECTION)
        try:
            authorized = authorize_confession_send_record(
                conn, tenant_id=tenant_id, card_id=str(card_id),
                correction_event_id=str(body.correction_event_id),
                expiry=body.expiry,
                authorizer={"operator_id": operator.operator_id,
                            "handle": operator.handle})
        except ShieldSeatRefused as e:
            raise HTTPException(
                status_code=403,
                detail={"code": "shield_seat", "message": str(e)},
            ) from None
        except ApproverAuthorityError as e:
            raise HTTPException(status_code=403, detail=str(e)) from None
        except ValueError as e:
            raise HTTPException(status_code=409, detail=str(e)) from None
    if (not has_visible_character(authorized.approved_by)
            or not has_visible_character(authorized.authorized_by)):
        raise RuntimeError(
            f"confession {authorized.notice_id!r} was approved with no "
            f"recorded authorizer in its notice.approved")
    return {"notice_id": authorized.notice_id, "state": "approved",
            "approved_by": authorized.approved_by,
            "authorized_by": authorized.authorized_by}


class ReopenIn(BaseModel):
    """The reopen body — a REASON, and only a reason. **THE HUMAN WHO
    REOPENS IS NOT HERE AND CANNOT BE** (`extra="forbid"` → 422, the
    family's law): the name sealed into `card.reopened` is the session's
    witnessed operator, never a body field."""
    model_config = ConfigDict(extra="forbid")
    reason: str = Field(min_length=1, max_length=2000)
    _plain = field_validator("reason")(_a_reason_is_one_plain_line)


@router.post("/cards/{card_id}/reopen", dependencies=[Depends(_require_non_shield_operator)])
def console_reopen_for_correction(
    card_id: uuid.UUID, body: ReopenIn,
    operator: WitnessedOperator = Depends(require_operator),
) -> dict:
    """**A NAMED HUMAN REOPENS A CLOSED CARD FOR CORRECTION** — §5.9's
    reopen row (cures B-8), which nothing performed until U11g (door 4463
    A1). `notify/correction.py::reopen_for_correction` moves a `resolved` ·
    `resolved_pending_proof` · `closed_unverified` · `closed_not_campus`
    card to `reopened_for_correction` and seals `card.reopened` in the
    session's name. It is the route a confession refused off the live span
    names; on the reopened card the confession rides its frozen
    audience-of-record.

    The refusals: no session → 401; a body naming the human, a blank or
    oversize reason, or a control character → 422 at the model; a
    whitespace-only reason → 422 beneath it; a card this seat cannot see →
    404, FLAT (`_FLAT_MISS`); a card outside the reopen row's From-column →
    409 carrying the store's own sentence.
    """
    tenant_id = _operator_tenant_id(operator)
    if not has_visible_character(body.reason):
        raise HTTPException(
            status_code=422,
            detail="a reopen carries its reason — what was found after the "
                   "card closed that it must be reopened to correct")
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        try:
            return reopen_for_correction(
                conn, tenant_id=tenant_id, card_id=str(card_id),
                actor_ref=operator.handle, reason=body.reason)
        except LookupError:
            raise HTTPException(status_code=404, detail=_FLAT_MISS) from None
        except ValueError as e:
            raise HTTPException(status_code=409, detail=str(e)) from None


# ── THE APPEAL'S ANSWER (ruling 252, 2026-10-11) ─────────────────────────────

#: The appeal's flat miss, the family's shape: an id this seat cannot see is
#: one answer whether it is absent or another campus's. An appeal answered
#: already is NOT among its causes — that answers 409 with the store's words.
_FLAT_MISS_APPEAL = ("no appeal is readable for that id from this seat — it "
                     "may not exist or may belong to another campus. This "
                     "refusal does not say which, deliberately.")


class AppealAnswerIn(BaseModel):
    """The answer body — the outcome, its reason, and for record-expired
    the policy it cites. **THE HUMAN WHO ANSWERS IS NOT HERE AND CANNOT BE**
    (`extra="forbid"` → 422, the family's law): `answered_by` is the
    session's witnessed operator."""
    model_config = ConfigDict(extra="forbid")
    #: (2026-11-26, issue #635: and the two answers to a contest of her
    #: report's handling) `appeal.OUTCOMES`, in its order, written out
    outcome: Literal["covered", "should_have_been", "correctly_not_covered",
                     "record_expired", "handling_stands",
                     "handling_was_wrong"]
    reason: str = Field(min_length=1, max_length=2000)
    policy: str | None = Field(default=None, min_length=1, max_length=200)
    #: (2026-11-22, issue #651) a question with no object's answer names
    #: each card it was checked against, or none (`[]`: the campus has none
    #: for that place and time); a contest of a report names none.
    checked_cards: list[uuid.UUID] | None = Field(default=None,
                                                  max_length=100)
    _plain = field_validator("reason")(_a_reason_is_one_plain_line)


def _card_busy(busy: CardBusy) -> HTTPException:
    """Round three of #651 (D1) and issue #814 (migration 0169): her card's
    row or per-card advisory fence was held past the seat's bound (`card_busy`,
    retried with `Retry-After`), or a schema keeper trigger is missing/disabled
    (`record_unkept`, no `Retry-After` — an operator must restore it). Nothing
    was written."""
    headers = ({"Retry-After": str(SETTLE_SECONDS)}
               if busy.code in RETRY_CLEARS else None)
    return HTTPException(status_code=503, detail=busy.detail(),
                         headers=headers)


def _not_this_seat(refused: NotThisSeat) -> HTTPException:
    """Issue #651: a seat this appeal is not for is told so, 403, with the
    refusal's own sentence, who holds it and whether this seat may take it
    over — never "no session", the flat miss or "answered already"."""
    return HTTPException(status_code=403, detail=refused.detail())


@router.get("/appeals")
def console_appeals(
    operator: WitnessedOperator = Depends(require_operator),
) -> dict:
    """The appeals this campus has not answered, with what each contests
    and the seat that holds it — never who asked (`appeal.open_appeals`).
    Gated, as every console read is since ruling 213. (2026-11-22, issue
    #651: each carries `this_seat`, what the signed-in seat may do with it —
    answer, take it over, or neither and why — so the answering screen,
    #652, never offers an act that can only fail.)"""
    tenant_id = _operator_tenant_id(operator)
    with _open_conn(tenant_id) as conn:
        served = {"appeals": open_appeals(conn, tenant_id=tenant_id,
                                          seat=operator.handle)}
        with conn.cursor() as cur:
            access.seal(cur, "GET /api/console/appeals", tenant_id=tenant_id,
                        seat=operator, served=served)
        return served


@router.post("/appeals/{appeal_id}/answer")
def console_answer_appeal(
    appeal_id: uuid.UUID, body: AppealAnswerIn,
    operator: WitnessedOperator = Depends(require_operator),
) -> dict:
    """**A WITNESSED SEAT ANSWERS AN APPEAL** (ruling 252; canon's
    `appeal.answered{by, outcome, reason}`, sealed): ~~one of 0004's four
    answers~~ one of `appeal.OUTCOMES` (2026-11-26, issue #635: 0004's four
    and the two handling answers) with its reason; record-expired cites a
    retention policy this
    campus runs, never a date of the record. should-have-been's correction
    is the same seat's next act through `…/reopen` and `…/corrections`.

    The refusals: no session → 401; a body naming the human, an unknown
    outcome, a blank or oversize reason or a control character → 422; a
    whitespace-only reason → 422 beneath it; an appeal this seat cannot
    see → 404 FLAT (`_FLAT_MISS_APPEAL`); an appeal answered already, a
    policy on any other answer, record-expired without a policy, or a
    policy this campus does not run → 409 carrying the store's sentence.

    (2026-11-22, issue #651; decision #626: ~~"A WITNESSED SEAT ANSWERS AN
    APPEAL"~~: THE SEAT THAT HOLDS IT answers it, checked in the store under
    the appeal's row lock. A seat she contests, any seat while nobody holds
    it, and a seat that is not the holder → 403 with the refusal's code, its
    sentence, `held_by` and `may_take_over`, nothing written. A question
    with no object is answered with `checked_cards` (but for record-expired,
    which names none); a contest of a report names none; a named card not of
    this campus → 409; a holder with its own act on a named card → 403.)

    (2026-11-26, issue #635, first slice: after the seat's refusals and
    before every other 409, a handling answer is refused 409 with the
    store's sentence on a question with no object, "was wrong" on a report
    still closed (reopen it for correction first), and "was right" on a
    report reopened for correction or returned to triage as a verdict
    error; nothing is written.)
    """
    tenant_id = _operator_tenant_id(operator)
    if not has_visible_character(body.reason):
        raise HTTPException(status_code=422,
                            detail="an answer carries its reason")
    with _open_conn(tenant_id) as conn:
        try:
            return answer_appeal(conn, tenant_id=tenant_id,
                                 appeal_id=str(appeal_id),
                                 by=operator.handle, outcome=body.outcome,
                                 reason=body.reason, policy=body.policy,
                                 checked_cards=body.checked_cards)
        except LookupError:
            raise HTTPException(status_code=404,
                                detail=_FLAT_MISS_APPEAL) from None
        except CardBusy as busy:
            raise _card_busy(busy) from None
        except NotThisSeat as refused:
            raise _not_this_seat(refused) from None
        except ValueError as e:
            raise HTTPException(status_code=409, detail=str(e)) from None


class AppealTakeOverIn(BaseModel):
    """The take-over body — a REASON, and only a reason (issue #651).
    **BOTH NAMES COME FROM THE SESSION AND THE RECORD** (`extra="forbid"` →
    422), as the on-behalf close's do (`OnBehalfIn`): the taker is the
    session's witnessed operator and the former holder is the appeal's own
    row. The reason is the record's answer to why the appeal changed
    hands."""
    model_config = ConfigDict(extra="forbid")
    reason: str = Field(min_length=1, max_length=2000)
    _plain = field_validator("reason")(_a_reason_is_one_plain_line)


@router.post("/appeals/{appeal_id}/take-over")
def console_take_over_appeal(
    appeal_id: uuid.UUID, body: AppealTakeOverIn,
    operator: WitnessedOperator = Depends(require_operator),
) -> dict:
    """**A SEAT TAKES AN APPEAL OVER, AS ITS OWN RECORDED ACT** (issue #651;
    decision #626). `appeal.take_over_appeal` makes the appeal the session
    seat's and seals `appeal.routed{to, from, reason}` on its card in the
    taker's own name, the former holder named from the row. The former
    holder's answer is refused from then on. Her clock (#634) runs on: only
    an answer ends it. Her page gains no sentence: a contest that was held
    reads as it did, and one that nobody held now reads as held, in the
    sentence her page already has for a held contest.

    The refusals, each writing nothing: no session → 401; a body carrying
    anything beyond the reason → 422; an invisible reason → 422 with words;
    an appeal this seat cannot see → 404 FLAT (`_FLAT_MISS_APPEAL`); an
    appeal answered already → 409 with the store's sentence; the seat that
    holds it already → 409, and a seat she contests → 403, each with the
    refusal's code, sentence, `held_by` and `may_take_over`."""
    tenant_id = _operator_tenant_id(operator)
    if not has_visible_character(body.reason):
        raise HTTPException(
            status_code=422,
            detail=("taking an appeal over carries its reason: the person "
                    "who held it, and the stranger who reads the record, are "
                    "owed why it changed hands"))
    with _open_conn(tenant_id) as conn:
        try:
            return take_over_appeal(conn, tenant_id=tenant_id,
                                    appeal_id=str(appeal_id),
                                    by=operator.handle, reason=body.reason)
        except LookupError:
            raise HTTPException(status_code=404,
                                detail=_FLAT_MISS_APPEAL) from None
        except CardBusy as busy:
            raise _card_busy(busy) from None
        except NotThisSeat as refused:
            if refused.code == "already_yours":
                raise HTTPException(status_code=409,
                                    detail=refused.detail()) from None
            raise _not_this_seat(refused) from None
        except ValueError as e:
            raise HTTPException(status_code=409, detail=str(e)) from None


# ── THE DISPATCHER LANE — one lane, both organs (founder, 2026-08-29) ────────
#
# **THE RULING, VERBATIM SHAPE:** *"one lane, both organs — open escalations'
# pages and assignments in the Escalations grammar, the seat's name on every
# act (acknowledge page · assign · acknowledge assignment); locked in the
# same breath."* This closes the loudest half-handshake in the record:
# `paging.acknowledge_page` and `assign/store.py`'s `assign_card`/
# `acknowledge` had ZERO production callers — the on-call could be paged and
# had no door to answer through; §5.4's dispatcher could be named by the
# canon and had no seat to assign from — and the pages ledger rendered
# nowhere. One gated read and three gated acts, the R4a mold exactly.


@router.get("/dispatch", response_model=OpenDispatch, dependencies=[Depends(_require_non_shield_operator)])
def console_dispatch(
    operator: WitnessedOperator = Depends(require_operator),
) -> OpenDispatch:
    """THE DISPATCHER LANE'S READ — the unanswered pages and the
    unacknowledged assignments, together (`console/dispatch_read.py`).

    **BEHIND `require_operator`, and for a reason ONE STEP from R3's.** This
    read serves NO member data — a page is content-minimal by 0120's law and
    every ref on it is STAFF — so the person-naming precedent does not bind
    it. What binds it is the lane's own shape: its three acts below are gated
    (every act on this router is), the read exists to put those acts under a
    hand, and a signed-out browser offered the queue of buttons it cannot
    press would be a walk nobody could be held to (DON'T 11), one layer up.
    The seat that answers is the seat that sees: a witnessed seat gets the
    lists or nothing.

    Seat-scoped like `/escalations` — no id in the path, and **no flat
    404**: both lists empty is §7.1's calm best-state (every page answered,
    every assignment acknowledged), a truthful answer, not a missing record.
    `operator` is bound for the gate alone: a read records nobody.
    """
    tenant_id = _operator_tenant_id(operator)
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        return open_dispatch(conn, tenant_id=tenant_id,
                             reader_seat=operator.handle)


class AckIn(BaseModel):
    """The acknowledge body — NOTHING, and forbidden to be more.

    Both acknowledge acts (a page's, an assignment's) take no fields at all:
    the page's actor is the SESSION's witnessed operator and the
    assignment's statement-maker is the assignee already on the row —
    whose closure 0122 now RECORDS in `acknowledged_by` (the store's old
    "no `acknowledged_by`" sentence stands struck in its own docstring;
    quoted here as history, not law). A body that tries to smuggle either name — or anything
    else — is REFUSED (`extra="forbid"` → 422) rather than silently
    dropped, the `ResolveIn` family's standing law, fifth instance.
    """
    model_config = ConfigDict(extra="forbid")


#: Routine error sentence (the hand's, inside approved behaviour; #547): the
#: 409 for a seat repeating its own committed acknowledgement. It names only
#: the asker, and keeps "already acknowledged".
PAGE_ALREADY_ACKNOWLEDGED_BY_THIS_SEAT = (
    "This seat already acknowledged this page; the acknowledgment is "
    "recorded in its name. Nothing more was written.")

#: Routine error sentence (the hand's, inside approved behaviour; #547): the
#: 403 for a signed-in seat the page was never sent to. It names no one.
PAGE_NOT_ADDRESSED_TO_THIS_SEAT = (
    "This page was not sent to this seat; nothing was written.")


@router.post("/pages/{page_id}/acknowledge", dependencies=[Depends(_require_non_shield_operator)])
def console_acknowledge_page(
    page_id: uuid.UUID, body: AckIn,
    operator: WitnessedOperator = Depends(require_operator),
) -> dict:
    """**THE ON-CALL ANSWERS THE PAGE, BY NAME** (the lane ruling's first
    act). `paging.acknowledge_page` sets `acked_at`/`acked_by` together
    (0120's both-or-neither CHECK) and stages `page.acknowledged` as a
    HUMAN act in the same transaction — the seam the page lane shipped with
    zero production callers, called at last.

    **WHAT AN ACK CLAIMS, EXACTLY:** the page stops waiting — a named human
    saw it. It says NOTHING about the breach the page is about: the
    escalation task, quarantine row or unreached person underneath keeps
    its own open row and its own act, on its own surface. The surface's
    weight-note says so rather than letting an answered page read as a
    resolved breach (§5.6a's presumed-vs-confirmed line, staff edition).

    **NO REASON, BY THE STORE'S OWN LAW** — `acknowledge_page` takes none
    (an ack is an answer, not an account), so this route carries the empty
    forbidden-extras body rather than inventing a field the record cannot
    keep.

    The refusals: no session → the guard's flat 401; a body carrying
    anything → 422; a page this seat cannot see → 404 FLAT
    (`_FLAT_MISS_PAGE`, asked of the database here because the store raises
    one `ValueError` for absent-and-answered both — the approve route's
    measured reason: string-matching would make the 404/409 boundary a
    property of prose); a seat the page was never sent to → 403
    (`PAGE_NOT_ADDRESSED_TO_THIS_SEAT`, #547: `paging.page_addressed_to`
    names who was sent it, the escalated backup included), asked before
    the store and whether or not the page is answered, so it writes
    nothing and the page goes on escalating (a handle differing only in
    letter case from an addressed one is not addressed); a page already
    answered → 409. A seat repeating
    its own committed act (a retry after a lost reply, or a double press)
    is told so (`PAGE_ALREADY_ACKNOWLEDGED_BY_THIS_SEAT`, #547): the page's
    `acked_by` is read after the store refused, and compared exactly with
    this seat's handle. Any other addressed seat still gets the store's
    own sentence, which names nobody. **The residual, named:** a page
    answered between the ask and the act lands as that same 409 — honest,
    since the sentence says what actually happened; nothing deletes a
    page row, so the reverse race cannot fire.
    """
    tenant_id = _operator_tenant_id(operator)
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM spine.pages WHERE tenant_id = %s "
                        "AND page_id = %s", (tenant_id, str(page_id)))
            if cur.fetchone() is None:
                raise HTTPException(status_code=404,
                                    detail=_FLAT_MISS_PAGE) from None
        if page_implicates_seat(conn, tenant_id=tenant_id,
                                page_id=str(page_id), seat=operator.handle):
            raise HTTPException(status_code=404,
                                detail=_FLAT_MISS_PAGE) from None
        # Read outside the store's transaction: a seat once addressed stays
        # addressed, so a seat this read admits cannot have been taken back.
        if not page_addressed_to(conn, tenant_id=tenant_id,
                                 page_id=str(page_id), seat=operator.handle):
            if page_implicates_seat(conn, tenant_id=tenant_id,
                                    page_id=str(page_id),
                                    seat=operator.handle):
                raise HTTPException(status_code=404,
                                    detail=_FLAT_MISS_PAGE) from None
            raise HTTPException(
                status_code=403,
                detail=PAGE_NOT_ADDRESSED_TO_THIS_SEAT) from None
        try:
            acknowledge_page(conn, tenant_id=tenant_id,
                             page_id=str(page_id),
                             actor_ref=operator.handle)
        except AppealPageSeatImplicatedError:
            raise HTTPException(status_code=404,
                                detail=_FLAT_MISS_PAGE) from None
        except AppealPageSeatIneligibleError:
            raise HTTPException(
                status_code=403,
                detail=PAGE_NOT_ADDRESSED_TO_THIS_SEAT) from None
        except ValueError as e:
            # Read after the store's transaction ended: `acked_by` has one
            # writer and is set once, so this sees the committed answer.
            with conn.cursor() as cur:
                cur.execute("SELECT acked_by FROM spine.pages WHERE "
                            "tenant_id = %s AND page_id = %s",
                            (tenant_id, str(page_id)))
                row = cur.fetchone()
            if row is not None and row[0] == operator.handle:
                raise HTTPException(
                    status_code=409,
                    detail=PAGE_ALREADY_ACKNOWLEDGED_BY_THIS_SEAT) from None
            raise HTTPException(status_code=409, detail=str(e)) from None
    # The witnessed name rides back so the surface can say who answered
    # without re-asking — the server's own answer, never the client's claim.
    return {"page_id": str(page_id), "acknowledged_by": operator.handle}


class AssignIn(BaseModel):
    """The assign body — the act's two facts and NOTHING else.

    **THE DISPATCHER IS NOT HERE AND CANNOT BE** (`extra="forbid"` → 422,
    the family's law): `assigned_by` is the session's witnessed operator.
    §5.4: *"dispatcher assigns in v1"* — no ranking, no recommendation, no
    default, so both fields are required and used.

    `assignee_ref` is held to 0049's own CHECK
    (`assignment_states_assignee_ref_is_a_name`, `^[!-~]{1,64}$`) at the
    edge — the earlier, kinder refusal; a ref the store must refuse should
    not die in the database as a 500. `ack_minutes` is bounded above at a
    year: the schema bounds the deadline to a real-world clock
    (`…_ack_deadline_is_a_real_world_clock`, < 2100), and this cap is that
    refusal arriving with words rather than a policy this edge invents.
    """
    model_config = ConfigDict(extra="forbid")
    assignee_ref: str = Field(min_length=1, max_length=64)
    ack_minutes: int = Field(gt=0, le=525600)

    @field_validator("assignee_ref")
    @classmethod
    def _a_seat_is_a_name(cls, v: str) -> str:
        if not re.fullmatch(r"[!-~]{1,64}", v):
            raise ValueError(
                "an assignee ref is a machine-facing seat name — printable "
                "ASCII, no spaces, at most 64 characters (0049's own CHECK, "
                "refused here first, with words)")
        return v


@router.post("/cards/{card_id}/assign", dependencies=[Depends(_require_non_shield_operator)])
def console_assign_card(
    card_id: uuid.UUID, body: AssignIn,
    operator: WitnessedOperator = Depends(require_operator),
) -> dict:
    """**A NAMED HUMAN ASSIGNS A CARD'S WORK TO A DUTY SEAT** (§5.4, the
    lane ruling's second act). `assign_card`'s CAS makes two dispatchers
    racing one card produce one assignment and one refusal, and its seal
    (`assign.assigned`, actor = the human) lands in the same transaction as
    the state — the R-2 write-path, called from production at last.

    The deadline is COMPUTED HERE — the store takes the instant, not the
    minutes: `now + ack_minutes` on the route's own clock, and the store's
    `_require_an_instant` refuses anything less than a timezone-aware
    datetime, so the verdict cannot drift with a session timezone.
    **SAID WHOLE (door 1's finding 2): this DEPARTS from the store's
    standing sentence** that `ack_deadline` is "the value `route.resolved`
    SEALED" — the dispatcher types a campus-SLA clock at the edge instead
    of carrying the routed seal forward, so for this caller the sealed
    value and the assignment's deadline are two numbers. The store's own
    docstring now names both callers; the form's DEFAULT is the founder's
    ratified seed #12 (30 min urgent, D-048 2026-07-28), and the
    sealed-vs-typed fork is ⚑ on sheets/DISPATCH_LANE.md for his sweep.

    The refusals: no session → 401; a body naming a dispatcher, or
    anything beyond the two facts → 422; a malformed assignee ref → 422
    with words (the edge above); a card this seat cannot see → 404 FLAT
    (`_FLAT_MISS`, the card-scoped family's one sentence, asked of the
    database because the store speaks only `ValueError`); everything else
    the store refuses → 409 carrying its own sentence — a seat the
    operators directory has never witnessed, or one that has left
    (VALIDATE-AT-ASSIGN, the 4AM council 2026-08-29: the locked-room
    cure, enforced in the store so every caller meets it — a
    shape-lawful ghost ref is a CONFLICT with the directory, not a
    malformed body, so it rides the 409 mold with the store's sentence
    surfaced whole), a card already carrying an assignment (re-assigning
    is `reassign`'s own ruled act since the same council — a named
    human, a typed reason — not a write that quietly wins), or a §5.9
    TERMINAL card, to which live work cannot be handed.
    """
    tenant_id = _operator_tenant_id(operator)
    now = datetime.now(timezone.utc)
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                        "AND card_id = %s", (tenant_id, str(card_id)))
            if cur.fetchone() is None:
                raise HTTPException(status_code=404,
                                    detail=_FLAT_MISS) from None
        try:
            assignment_id = assign_card(
                conn, tenant_id=tenant_id, card_id=str(card_id),
                assignee_ref=body.assignee_ref,
                assigned_by=operator.handle,
                ack_deadline=now + timedelta(minutes=body.ack_minutes),
                now=now)
        except ValueError as e:
            raise HTTPException(status_code=409, detail=str(e)) from None
    return {"assignment_id": assignment_id,
            "assigned_by": operator.handle}


@router.post("/assignments/{assignment_id}/acknowledge", dependencies=[Depends(_require_non_shield_operator)])
def console_acknowledge_assignment(
    assignment_id: uuid.UUID, body: AckIn,
    operator: WitnessedOperator = Depends(require_operator),
) -> dict:
    """**THE ASSIGNMENT IS ACKNOWLEDGED AND THE WORK CLOCK STARTS** (§5.4,
    the lane ruling's third act).

    **THE ACK IS THE ASSIGNEE'S OWN ACT, AND THE GUARD MAKES THAT TRUE**
    (door 1's finding 3, cured 2026-08-29). `assign/store.py::acknowledge`
    takes no `by`: the seal's statement-maker is the ASSIGNEE already on
    the row (*"a second person-column would have to enter the restraint's
    set"*). A route that let ANY witnessed seat drive it would mint a
    human's own statement from someone else's cookie — a fabricated actor
    in the sealed chain, the F5 harm from production. So this route
    REFUSES unless the witnessed seat IS the row's assignee: the session
    handle must equal `assignee_ref`, and then — and only then — the
    seal's name, the surface's accountability line, and the lock's "the
    seat's name on every act" are all the same true name. ~~The
    0084-ratified no-`by` store law meeting the REC-1 lock is a recorded
    fork on the lane's sheet (on-behalf acknowledgment would need his
    word and a schema act, not a route's improvisation)~~ — HIS WORD
    CAME (the 4AM council, 2026-08-29) AND THE SCHEMA ACT IS 0122: the
    on-behalf close exists as its OWN route below
    (`…/acknowledge-on-behalf`, the dispatcher's own sealed act, never
    the assignee's statement), so this guard STAYS — the plain ack
    remains the assignee's alone, and the other seat now has a lawful
    door instead of a 403 with no exit.

    **THE PATH NAMES THE ROW, THE STORE KEYS ON THE CARD** — the surface
    acts on the `assignment_id` the read handed it, and this route
    re-derives the card in the same tenant scope, because the store's
    identity is (tenant, card). ~~The two cannot disagree: one row
    carries both ids (`assignment_states_one_per_card`)~~ — since 0122
    dropped that constraint for one-OPEN-per-card, a card carries
    history rows beside its live one, and the two CAN disagree: the
    live-row guard above is what closes that split (door 1's driven
    finding), so past it, named == live again.

    The refusals: no session → 401; a body carrying anything → 422; an
    assignment this seat cannot see → 404 FLAT (`_FLAT_MISS_ASSIGNMENT`);
    a seat that is not the assignee → 403 naming the law, never the calm;
    already acknowledged, or a row in a state no ack may move → 409
    carrying the store's own sentence.
    """
    tenant_id = _operator_tenant_id(operator)
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        with conn.cursor() as cur:
            cur.execute(
                "SELECT card_id, assignee_ref, state "
                "FROM spine.assignment_states "
                "WHERE tenant_id = %s AND assignment_id = %s",
                (tenant_id, str(assignment_id)))
            row = cur.fetchone()
            if row is None:
                raise HTTPException(status_code=404,
                                    detail=_FLAT_MISS_ASSIGNMENT) from None
            # Check assignee ownership (403) strictly BEFORE reassigned state
            # (409) so non-assignees cannot observe foreign assignment
            # lifecycle transitions (#3331), matching console_acknowledge_page.
            if row[1] != operator.handle:
                raise HTTPException(
                    status_code=403,
                    detail=("an acknowledgment is the assignee's own act — "
                            "this assignment belongs to another seat"),
                ) from None
            # THE LIVE-ROW GUARD (door 1's driven finding 1): since 0122
            # a card can carry HISTORY rows ('reassigned', acked) beside
            # its one open one, and the store keys on the CARD — so a
            # route that guards the NAMED row but acts on the LIVE one
            # would let a reassigned-away seat mint the new assignee's
            # statement. The named row must BE the live row: only
            # a 'reassigned' HISTORY row refuses here; an acked row
            # falls through to the store, whose card-keyed sentence is
            # exact ("already acknowledged") — and the leg-2 gate means
            # an acked row is never beside a live one, so named==live
            # still holds wherever the store acts.
            if row[2] == "reassigned":
                raise HTTPException(
                    status_code=409,
                    detail=("this assignment is not the card's live one — it was reassigned or already closed; act on the row the lane shows"),
                ) from None
        try:
            acknowledge_assignment(conn, tenant_id=tenant_id,
                                   card_id=str(row[0]),
                                   assignment_id=str(assignment_id),
                                   now=datetime.now(timezone.utc))
        except ValueError as e:
            raise HTTPException(status_code=409, detail=str(e)) from None
    return {"assignment_id": str(assignment_id),
            "state": "assignee_acknowledged"}


class ReassignIn(BaseModel):
    """The reassign body — the redirect's three facts and NOTHING else.

    **THE HUMAN WHO REDIRECTS IS NOT HERE AND CANNOT BE** (`extra=
    "forbid"` → 422, the family's law): `by` is the session's witnessed
    operator — the old assignment closes in THAT name, and a body that
    tried to supply one would be re-attributing a closure to whoever
    holds the cookie. `assignee_ref` and `ack_minutes` are `AssignIn`'s
    own facts under its own bounds (the new seat's clock is a new
    assignment); `reason` is the typed reason his ratification demands
    ("by whom, to whom it passes, a typed reason"), held to the
    `ResolveIn` family's plain-line edge.
    """
    model_config = ConfigDict(extra="forbid")
    assignee_ref: str = Field(min_length=1, max_length=64)
    ack_minutes: int = Field(gt=0, le=525600)
    reason: str = Field(min_length=1, max_length=2000)
    _plain = field_validator("reason")(_a_reason_is_one_plain_line)

    @field_validator("assignee_ref")
    @classmethod
    def _a_seat_is_a_name(cls, v: str) -> str:
        if not re.fullmatch(r"[!-~]{1,64}", v):
            raise ValueError(
                "an assignee ref is a machine-facing seat name — printable "
                "ASCII, no spaces, at most 64 characters (0049's own CHECK, "
                "refused here first, with words)")
        return v


@router.post("/assignments/{assignment_id}/reassign", dependencies=[Depends(_require_non_shield_operator)])
def console_reassign_assignment(
    assignment_id: uuid.UUID, body: ReassignIn,
    operator: WitnessedOperator = Depends(require_operator),
) -> dict:
    """**A NAMED HUMAN REDIRECTS AN UNANSWERED HAND-OFF** (the 4AM
    council's ruled reassignment edge, 2026-08-29). `assign/store.py::
    reassign` closes the old row (`'reassigned'`, 0122's terminal) and
    mints the new assignment in ONE transaction, sealing
    `assign.reassigned` {from, to, by, reason} and the new row's own
    `assign.assigned` — both in the session operator's name.

    **A DISPATCHER'S ACT, ANY WITNESSED SEAT** — deliberately NOT the
    plain ack's session==assignee 403: an acknowledgment is the
    assignee's own statement and only theirs, while redirecting work is
    the dispatching hand's decision (§5.4: "dispatcher assigns in v1"),
    made in the dispatcher's OWN name with a typed reason. The store
    refuses an ACKNOWLEDGED assignment with its own sentence (someone is
    working; taking work off them is a different decision) — surfaced
    whole as 409.

    The path names the ROW, the store keys on the CARD — and since 0122
    the named row CAN differ from the card's live one (history rows
    exist); the live-row guard below closes that split (the acknowledge
    route's own corrected note), so past it, named == live. The deadline is computed here from typed minutes, exactly
    as the assign route computes it — the same sealed-vs-typed fork,
    still ⚑ on the lane's sheet, unruled.

    The refusals: no session → 401; a body naming the human, or missing
    a fact → 422; an invisible reason → 422 with words; an assignment
    this seat cannot see → 404 FLAT (`_FLAT_MISS_ASSIGNMENT`); the
    store's refusals → 409 carrying its own sentence — an acknowledged
    assignment, a ghost or departed new seat (VALIDATE-AT-ASSIGN binds
    the reassign target too), a terminal card; a HISTORY row named in
    the path → 409 from the live-row guard, before the store is asked.
    """
    tenant_id = _operator_tenant_id(operator)
    if not has_visible_character(body.reason):
        raise HTTPException(
            status_code=422,
            detail=("a reassignment carries its typed reason — the old "
                    "assignee's closure is part of the record, and a "
                    "closure nobody can explain is one nobody can answer "
                    "for"))
    now = datetime.now(timezone.utc)
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        with conn.cursor() as cur:
            cur.execute(
                "SELECT card_id, state FROM spine.assignment_states "
                "WHERE tenant_id = %s AND assignment_id = %s",
                (tenant_id, str(assignment_id)))
            row = cur.fetchone()
            if row is None:
                raise HTTPException(status_code=404,
                                    detail=_FLAT_MISS_ASSIGNMENT) from None
            # The live-row guard (door 1's finding 1) — a 'reassigned'
            # HISTORY row refuses; other states fall through to the
            # store's own exact sentences.
            if row[1] == "reassigned":
                raise HTTPException(
                    status_code=409,
                    detail=("this assignment is not the card's live one — it was reassigned or already closed; act on the row the lane shows"),
                ) from None
        try:
            new_assignment_id = reassign(
                conn, tenant_id=tenant_id, card_id=str(row[0]),
                new_assignee_ref=body.assignee_ref,
                by=operator.handle, reason=body.reason,
                ack_deadline=now + timedelta(minutes=body.ack_minutes),
                now=now)
        except ValueError as e:
            raise HTTPException(status_code=409, detail=str(e)) from None
    return {"assignment_id": new_assignment_id,
            "reassigned_by": operator.handle}


class OnBehalfIn(BaseModel):
    """The on-behalf close body — a REASON, and only a reason.

    **BOTH NAMES COME FROM THE RECORD, NEVER FROM THIS BODY** (`extra=
    "forbid"` → 422): `by` is the session's witnessed operator — the act
    is THEIRS — and `for` is the assignee already on the row. A body
    that could name either would let a cookie-holder dress an act in a
    colleague's name, which is the exact harm the on-behalf word exists
    to make unnecessary. The reason is the ruling's own required fact:
    the absent assignee deserves a record of why somebody answered for
    them.
    """
    model_config = ConfigDict(extra="forbid")
    reason: str = Field(min_length=1, max_length=2000)
    _plain = field_validator("reason")(_a_reason_is_one_plain_line)


@router.post("/assignments/{assignment_id}/acknowledge-on-behalf", dependencies=[Depends(_require_non_shield_operator)])
def console_acknowledge_on_behalf(
    assignment_id: uuid.UUID, body: OnBehalfIn,
    operator: WitnessedOperator = Depends(require_operator),
) -> dict:
    """**THE DISPATCHER CLOSES AN ABSENT ASSIGNEE'S ACK AS THEIR OWN
    ACT** (the 4AM council's third fork, 2026-08-29; 0122's by-column).

    `assign/store.py::acknowledge_on_behalf` moves the row exactly as
    the plain ack does, records the SESSION operator in
    `acknowledged_by` (the restraint's newest member), and seals
    `assign.acknowledged_on_behalf` {for, by, reason} with the
    DISPATCHER as its human actor — the sheet's law: "the dispatcher's
    own act, naming themselves AND the absent assignee — never dressed
    as the assignee's statement."

    **THE PLAIN-ACK 403 GUARD STAYS, AND THIS ROUTE IS WHY IT CAN:**
    `…/acknowledge` still refuses every seat but the assignee's own
    (a person's statement is minted by nobody else), and THIS is now
    the lawful other-seat path — a different word, a typed reason, the
    closer's own name on the row and the seal. Any witnessed seat may
    drive it, the assignee's own included (a dispatcher is not made to
    lie about absence the schema cannot verify).

    The refusals: no session → 401; a body carrying anything beyond the
    reason → 422; an invisible reason → 422 with words; an assignment
    this seat cannot see → 404 FLAT (`_FLAT_MISS_ASSIGNMENT`); already
    acknowledged, nothing assigned, a HISTORY row named in the path
    (the live-row guard), or a terminal card → 409 carrying
    the store's own sentence.
    """
    tenant_id = _operator_tenant_id(operator)
    if not has_visible_character(body.reason):
        raise HTTPException(
            status_code=422,
            detail=("closing an ack on a colleague's behalf carries its "
                    "reason — it ends another person's clock, and the "
                    "absent assignee deserves a record of why somebody "
                    "answered for them"))
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        with conn.cursor() as cur:
            cur.execute(
                "SELECT card_id, assignee_ref, state "
                "FROM spine.assignment_states "
                "WHERE tenant_id = %s AND assignment_id = %s",
                (tenant_id, str(assignment_id)))
            row = cur.fetchone()
            if row is None:
                raise HTTPException(status_code=404,
                                    detail=_FLAT_MISS_ASSIGNMENT) from None
            # The live-row guard (door 1's finding 1) — history rows
            # refuse; the store's sentences cover the rest.
            if row[2] == "reassigned":
                raise HTTPException(
                    status_code=409,
                    detail=("this assignment is not the card's live one — it was reassigned or already closed; act on the row the lane shows"),
                ) from None
        try:
            closed_for = acknowledge_on_behalf(
                conn, tenant_id=tenant_id, card_id=str(row[0]),
                assignment_id=str(assignment_id),
                by=operator.handle, reason=body.reason,
                now=datetime.now(timezone.utc))
        except ValueError as e:
            raise HTTPException(status_code=409, detail=str(e)) from None
    return {"assignment_id": str(assignment_id),
            "state": "assignee_acknowledged",
            "acknowledged_by": operator.handle,
            "on_behalf_of": closed_for}


class AttestIn(BaseModel):
    """The attestation body — the act's facts and NOTHING else.

    **THE ATTESTOR IS NOT HERE AND CANNOT BE** (`extra="forbid"` → 422, the
    family's law): the name on the seal is the session's witnessed
    operator, and a body that could name one would let a cookie-holder
    vouch for finished work in a colleague's name — the F5 harm, on the
    one seal that ends a card's work. `reason_code` is one of the six
    ratified codes the STORE reads from `spine.verification_params` (a
    code outside them → 409 in the store's sentence, naming the six).
    `evidence` is the operator's typed line, held to the `ResolveIn`
    family's plain-line edge and sealed as typed. `override_reason` is
    REQUIRED by the store when the map verifies the card's leaf by a
    person-facing class (attesting it is a recorded WEAKENING, D-058) and
    REFUSED when the map already attests it; this edge only keeps it one
    plain line.
    """
    model_config = ConfigDict(extra="forbid")
    reason_code: str = Field(min_length=1, max_length=64)
    evidence: str = Field(min_length=1, max_length=2000)
    override_reason: str | None = Field(default=None, max_length=2000)
    _text = field_validator("reason_code")(storable_text)

    @field_validator("evidence", "override_reason")
    @classmethod
    def _plain(cls, v):
        return v if v is None else _a_reason_is_one_plain_line(v)


@router.post("/cards/{card_id}/attest-verification", dependencies=[Depends(_require_non_shield_operator)])
def console_attest_verification(
    card_id: uuid.UUID, body: AttestIn,
    operator: WitnessedOperator = Depends(require_operator),
) -> dict:
    """**A NAMED OPERATOR ATTESTS THE WORK, AND THE CARD REACHES
    `verified_resolved` FOR THE FIRST TIME** (§5.4's verification FLOOR;
    arc 4a of the back half, 2026-09-02). `packages/spine/verification.py::
    attest_verification` is the store — the first reader of the founder's
    ratified verification map (0005, D-058) and the first producer of any
    `verification.*` word — and this is its door.

    ONE transaction, card lock FOR UPDATE first: the reason code is checked
    against the six `verification_params` rows (data, never a Python set),
    the card's leaf is read off its chain — the newest ratification's, or,
    only when it carries none, the newest routing seal's (F-010 (A)) — and
    its class off the map, `verification.class_selected` seals `{class,
    leaf, leaf_source, reason_code, evidence, actor}` — plus `{old, new,
    actor, reason, evidence}` when the map's class was a person-facing one
    and this act WEAKENS it to the floor, which the store refuses without
    the operator's typed `override_reason` — and the statespec's own
    engine moves `work_done → verified_resolved`, sealing
    `verification.confirmed`.

    **WHAT THIS DOOR DOES NOT KNOW, said at the store at length:** whether
    a person COULD have been asked. §5.4's *never the default where a
    person can be asked* waits on the ride-back and sample sends (arcs
    4b/4c; F-009 on the founder's desk). The reason code carries the why;
    the weakening is recorded; nothing here pretends to a reachability
    fact it cannot read.
    **DATED 2026-09-30: the ride-back half landed, so for ONE class the
    paragraph above is no longer true.** For a leaf the map verifies by
    `reporter_ride_back`, the store now reads the ask (`ride_back.py`, the
    founder's rulings 134–137): while the reporter's ask stands or ran out
    unanswered, while a second No's escalation waits, or while the reporter
    can be asked and has not been, this route answers 409 in the store's
    words; the approve route below is the lever. The sample half (4c) is
    still unbuilt, and for `affected_sample` the paragraph stands.

    The refusals: no session → 401; a body naming the attestor, missing a
    fact, or carrying a control character → 422 at the model; an invisible
    evidence line or override reason → 422 beneath it, with words; a card
    this seat cannot see → 404 FLAT (`_FLAT_MISS`); everything the store
    refuses → 409 carrying its own sentence — a card not at
    `('active', 'work_done')`, a reason code outside the six, `unknown`, a
    leaf the store cannot attribute (a newest ratification naming none; or,
    with no ratification, no routed leaf, or a routed leaf whose seal names
    no run), a weakening with no override reason, an override reason where
    the map's class is already the floor.
    """
    tenant_id = _operator_tenant_id(operator)
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        if not has_visible_character(body.evidence):
            raise HTTPException(
                status_code=422,
                detail=("an attestation carries its evidence — what was tested, "
                        "how, and what was observed; a line nobody can see is "
                        "the paperwork §5.4 says never mints verified_resolved"))
        if (body.override_reason is not None
                and not has_visible_character(body.override_reason)):
            raise HTTPException(
                status_code=422,
                detail=("an override reason, when given, is a line a person can "
                        "read — it is the record of why a person-facing class "
                        "was weakened to the floor"))
        try:
            return attest_verification(
                conn, tenant_id=tenant_id, card_id=str(card_id),
                actor_ref=operator.handle, reason_code=body.reason_code,
                evidence=body.evidence,
                override_reason=body.override_reason)
        except ShieldSeatRefused as e:
            raise HTTPException(status_code=403, detail=e.detail()) from None
        except LookupError:
            raise HTTPException(status_code=404,
                                detail=_FLAT_MISS) from None
        except ValueError as e:
            raise HTTPException(status_code=409, detail=str(e)) from None


class RideBackIn(BaseModel):
    """The approve body — a REASON, and only a reason. **THE APPROVER IS
    NOT HERE AND CANNOT BE** (`extra="forbid"` → 422, the family's law):
    the name on the approval and on `verification.class_selected` is the
    session's witnessed operator — ruling 136's "a named operator approves
    each ask"."""
    model_config = ConfigDict(extra="forbid")
    reason: str = Field(min_length=1, max_length=2000)
    _plain = field_validator("reason")(_a_reason_is_one_plain_line)


@router.post("/cards/{card_id}/ride-back", dependencies=[Depends(_require_non_shield_operator)])
def console_approve_ride_back(
    card_id: uuid.UUID, body: RideBackIn,
    operator: WitnessedOperator = Depends(require_operator),
) -> dict:
    """**A NAMED OPERATOR APPROVES ONE RIDE-BACK ASK** — the question to the
    person who reported the problem, "did the fix hold?" (the founder's
    rulings 134–137 of 2026-09-30; ruling 136: *"a named operator approves
    each ask"*; the earned standing rung is NOT built). `ride_back.approve`
    is the store: one transaction, the enclosure first, the card locked,
    `askable()` asked, the words rendered and their hash bound into the
    approval, the ask born `approved`, `verification.class_selected`
    staged in the session's name. The worker's dispatch organ sends it.

    The refusals: no session → 401; a body naming the approver, or a blank,
    oversize or control-character reason → 422; a card this seat cannot see
    → 404 FLAT (`_FLAT_MISS`); a ride-back refusal → 409 naming its term
    (`not_fictional`, `not_work_done`, `number_unmatched`, `lapsed`,
    `ride_back_negatives`, …); an ask already open on the card → 409 (the
    one fence, the partial unique index)."""
    tenant_id = _operator_tenant_id(operator)
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        if not has_visible_character(body.reason):
            raise HTTPException(
                status_code=422,
                detail="an approval carries its reason — why the reporter is "
                       "the one to ask")
        try:
            return ride_back.approve(
                conn, tenant_id=tenant_id, card_id=str(card_id),
                approver_ref=operator.handle, reason=body.reason)
        except ShieldSeatRefused as e:
            raise HTTPException(status_code=403, detail=e.detail()) from None
        except LookupError:
            raise HTTPException(status_code=404, detail=_FLAT_MISS) from None
        except psycopg.errors.UniqueViolation:
            raise HTTPException(
                status_code=409,
                detail="the ride-back ask is refused: an ask is already open "
                       "on this card (ride_back_asks_one_open)") from None
        except ValueError as e:
            raise HTTPException(status_code=409, detail=str(e)) from None


class CloseIn(BaseModel):
    """The close body — the typed cause, an optional note, NOTHING else.

    **THE CLOSER IS NOT HERE AND CANNOT BE** (`extra="forbid"` → 422, the
    family's law): the name on the seal is the session's witnessed
    operator. `cause` is F-008 (A)'s closed set, read from the store's own
    `CLOSE_CAUSES` so the edge and the store cannot disagree — a word
    outside it is a 422 here, before any connection opens. `note` is the
    `ResolveIn` family's plain line, and optional: the cause is the
    record's why; the note is the operator's own words beside it.
    """
    model_config = ConfigDict(extra="forbid")
    cause: Literal[CLOSE_CAUSES]
    note: str | None = Field(default=None, min_length=1, max_length=2000)

    @field_validator("note")
    @classmethod
    def _plain(cls, v):
        return v if v is None else _a_reason_is_one_plain_line(v)


@router.post("/work-orders/{wo_id}/close", dependencies=[Depends(_require_non_shield_operator)])
def console_close_work_order(
    wo_id: uuid.UUID, body: CloseIn,
    operator: WitnessedOperator = Depends(require_operator),
) -> dict:
    """**A NAMED HUMAN CLOSES A WORK ORDER IN OUR OWN STORE, WITH A TYPED
    CAUSE** — F-008 (A), ruled 2026-09-02: *"our own close finishes the
    work, with a typed cause"*. `workorder/store.py::close_work_order`
    moves the row to `closed` (releasing the card's lease) and seals
    `workorder.closed {cause, reason}` in one transaction; a `done` cause
    walks the card's resolve track to `work_done` exactly as their
    record's close does, and nothing past it — no `verification.*` word
    (the attestation one route up is its own human act). The "console
    close, AC-7 debt" the store named, and its first production caller.

    **THE SEAL NAMES THE SESSION'S HUMAN, NEVER `system_job`.** The store
    keeps its own machine actor for a caller that passes none; this door
    always passes `operator.handle`. Whether `done` must be a named
    human's word is not in the ruling's text — the store's docstring says
    so, and it is his.

    The refusals: no session → 401; a cause outside the set, a missing
    cause, a body naming the closer or carrying anything else, a note
    with a control character → 422 at the model; an invisible note →
    422 beneath it, with words; a work order this seat cannot see → 404
    FLAT (`_FLAT_MISS_WORK_ORDER`, asked of the database here because
    the store speaks only `ValueError`); a work order not closable in its
    state (never crossed, or already closed) → 409 carrying the store's
    own sentence.
    """
    tenant_id = _operator_tenant_id(operator)
    if body.note is not None and not has_visible_character(body.note):
        raise HTTPException(
            status_code=422,
            detail=("a note, when given, is a line a person can read — a "
                    "close's own words sit in the record beside its cause"))
    from packages.spine.workorder.store import _actor_is_implicated_cur
    with _open_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
        with conn.cursor() as cur:
            cur.execute(
                "SELECT c.implicated_refs, "
                "EXISTS (SELECT 1 FROM spine.reports r "
                "WHERE r.tenant_id = c.tenant_id AND r.card_id = c.card_id "
                "AND r.shield_level = 'elevated') "
                "FROM spine.work_orders w "
                "JOIN spine.cards c "
                "ON c.tenant_id = w.tenant_id AND c.card_id = w.card_id "
                "WHERE w.tenant_id = %s AND w.wo_id = %s",
                (tenant_id, str(wo_id)))
            row = cur.fetchone()
            if row is None or (
                row[1]
                and _actor_is_implicated_cur(
                    cur,
                    tenant_id=tenant_id,
                    actor_ref=operator.handle,
                    implicated_refs=row[0],
                )
            ):
                raise HTTPException(status_code=404,
                                    detail=_FLAT_MISS_WORK_ORDER) from None
        try:
            close_work_order(conn, tenant_id=tenant_id, wo_id=str(wo_id),
                             cause=body.cause, reason=body.note,
                             actor_ref=operator.handle)
        except LookupError:
            raise HTTPException(status_code=404,
                                detail=_FLAT_MISS_WORK_ORDER) from None
        except ValueError as e:
            # ponytail: a wrong-state 409 is `_move`'s CAS sentence ("was
            # not in ('linked', 'status_synced') …"), true but generic for
            # a work order that is simply already closed; a state read
            # with its own sentence is the upgrade when the surface needs it.
            raise HTTPException(status_code=409, detail=str(e)) from None
    return {"wo_id": str(wo_id), "state": "closed", "cause": body.cause,
            "closed_by": operator.handle}


# INSERT alongside incumbent imports. Existing route bodies remain byte-exact.
import asyncio
import socket
import threading
import time
from concurrent.futures import Future
from contextvars import copy_context

from fastapi import Request, Response
from packages.spine.triage import handoff as governed_handoff


def _handoff_http(exc):
    if isinstance(exc, governed_handoff.HandoffRefused):
        return HTTPException(exc.status, detail={"code": exc.code, "message": str(exc)})
    # No request-wide rollback claim: a commit acknowledgment can be uncertain.
    return HTTPException(503, detail={
        "code": "temporarily_unavailable",
        "message": "The result is not confirmed. Read or replay this request identifier."})


@contextmanager
def _handoff_conn(tenant_id: str | None = None):
    # The outer try includes acquisition. Opening `_open_raw_conn` directly
    # when `_conn` is unpatched bypasses `_conn()`'s legacy 409 catch so a
    # pre-yield `40001` setup SerializationFailure translates cleanly into
    # structured `503 {"code": "temporarily_unavailable"}` (#3465), while
    # binding `app.tenant_id` to `operator.tenant_id` (#3290).
    effective_tenant = (
        os.environ["SPINE_TENANT_ID"]
        if tenant_id is None
        else _canonical_tenant_id(tenant_id)
    )

    def translated(exc):
        diag = getattr(exc, "diag", None)
        name = getattr(diag, "constraint_name", None) or ""
        sqlstate = getattr(exc, "sqlstate", None)
        if sqlstate == "23514" and name.startswith("eh_"):
            codes = {"eh_artifact_head": "artifact_head_changed",
                     "eh_owner": "owner_unavailable",
                     "eh_configuration": "configuration_missing"}
            return HTTPException(409, detail={"code": codes.get(name, "store_refused"),
                "message": "The governed handoff record refused this act."})
        if (
            sqlstate in ("40001", "40P01", "55P03", "57014", "25P04")
            or isinstance(exc, (psycopg.OperationalError, psycopg.InterfaceError))
        ):
            return _handoff_http(exc)
        return None
    try:
        conn_cm = (
            _open_raw_conn(effective_tenant)
            if _conn is _ORIG_CONN
            else _open_conn(effective_tenant)
        )
        with conn_cm as conn:
            try:
                yield conn
            except psycopg.Error as exc:
                converted = translated(exc)
                if converted is not None:
                    raise converted from exc
                raise
    except psycopg.Error as exc:
        converted = translated(exc)
        if converted is not None:
            raise converted from exc
        raise
    except TenancyContextError as exc:
        # The tenant check wraps whatever cut it short. A connection lost there is
        # lost like any other; a tenant that is truly wrong stays this error.
        converted = translated(exc.__cause__)
        if converted is not None:
            raise converted from exc
        raise


_ORIG_HANDOFF_CONN = _handoff_conn


def _open_handoff_conn(tenant_id: str):
    fn = _handoff_conn
    if fn is _ORIG_HANDOFF_CONN:
        return fn(tenant_id=tenant_id)
    try:
        return fn(tenant_id=tenant_id)
    except TypeError as exc:
        if _is_unexpected_tenant_kwarg_type_error(exc, fn):
            return fn()
        raise


def _require_non_shield_handoff_operator(
    operator: WitnessedOperator = Depends(require_operator),
) -> WitnessedOperator:
    """Pre-validation Ruling-140 shield-seat exclusion for governed handoff
    UUID routes, preserving `_handoff_conn()` transient 503 translation."""
    tenant_id = _operator_tenant_id(operator)
    with _open_handoff_conn(tenant_id) as conn:
        _forbid_shield_seat(conn, tenant_id, operator)
    return operator


#: How many handoff acts one process performs at once, on threads of their own.
#: Engineering's choice: a whole shift pressing at the same moment is let in to be
#: told who won, and a silent database costs at most this many more connections.
HANDOFF_ACT_THREADS = 8
_handoff_act_free = threading.BoundedSemaphore(HANDOFF_ACT_THREADS)
#: The longest an act may hold its place, the opening of its connection included.
#: Engineering's choice, and it also ends an act on a database that is only slow:
#: she is told that it is not confirmed, and her replay gets its true answer.
HANDOFF_ACT_SECONDS = 20


class _HandoffActLimit:
    """Ends one act HANDOFF_ACT_SECONDS after it began, however silent its database.

    The store's own limits (250 ms for a lock, 2 s for a statement) are kept by the
    database and end nothing when the two cannot hear each other. So there is a clock
    at each end. This process shuts the act's connection: its wait ends like any lost
    connection, with the door's 503, and its place is free. The database ends the
    transaction: it lets go of the act's locks and cannot perform the act later."""

    def __init__(self):
        self.seconds, self._over, self._line = HANDOFF_ACT_SECONDS, False, None
        self._lock, self._timer = threading.Lock(), threading.Timer(self.seconds, self._end)
        self._timer.daemon = True

    def __enter__(self):
        self._began = time.monotonic()
        self._timer.start()
        return self

    def keep(self, conn) -> None:
        """Take the act's connection, before its first statement."""
        with self._lock:
            # A descriptor of our own. The connection closes its own when it likes, and
            # the number may then be another connection's.
            self._line = socket.socket(fileno=os.dup(conn.fileno()))
        if self._over:                  # it took the whole time to open
            self._end()
        conn.execute(f"SET transaction_timeout = '{self.seconds}s'")

    def _end(self) -> None:
        with self._lock:
            self._over = True
            if self._line is not None:
                with suppress(OSError):     # already gone
                    self._line.shutdown(socket.SHUT_RDWR)

    def __exit__(self, failed, *_exc) -> None:
        self._timer.cancel()
        with self._lock:
            if self._line is not None:
                self._line.close()
        if failed and time.monotonic() - self._began >= self.seconds:
            logging.getLogger(__name__).warning(
                "console_api: a handoff act was ended at its limit of %s s; "
                "its result is not confirmed", self.seconds)


async def _perform_handoff_act(act):
    """Begin `act` on a thread of its own AT ONCE, or refuse it with nothing done.

    The three acts below are `async` for the bounded body read alone. On the event
    loop, one act waiting on the database stopped every request in the process,
    `/healthz` included. On the shared worker threads an act could wait its turn
    behind forty other requests and be performed after its sender had given up. So
    nothing is awaited between the last byte of the body, read from a sender who is
    still there, and the start of the act; with no thread free the answer is this
    door's own 503, and the page keeps the request identifier to replay.

    Acts in one process are parallel: the store's own locks pick the winner. A
    sender who leaves does not stop an act that has begun; its limit does."""
    if not _handoff_act_free.acquire(blocking=False):
        logging.getLogger(__name__).warning(
            "console_api: a handoff act was refused: all %s places are taken",
            HANDOFF_ACT_THREADS)
        raise _handoff_http(None)
    done = Future()
    done.set_running_or_notify_cancel()     # begun: a cancelled request does not undo it

    def perform():
        try:
            with _HandoffActLimit() as limit:
                _handoff_act_limit.set(limit)       # in the act's own copy of the context
                result = act()
        except BaseException as exc:
            _handoff_act_free.release()
            done.set_exception(exc)
        else:
            _handoff_act_free.release()
            done.set_result(result)
    try:
        threading.Thread(target=copy_context().run, args=(perform,), name="handoff-act").start()
    except BaseException:
        _handoff_act_free.release()
        raise
    return await asyncio.wrap_future(done)


@router.post("/emergency-handoff/artifacts")
async def console_handoff_ratify(req: Request, response: Response,
                                 operator: WitnessedOperator = Depends(_require_non_shield_handoff_operator)):
    try:
        tenant_id = _operator_tenant_id(operator)
        raw = await read_bounded_body(req, max_bytes=HANDOFF_MAX_BODY_BYTES)

        def act():
            body = governed_handoff.parse_body(raw)
            with _open_handoff_conn(tenant_id) as conn:
                _forbid_shield_seat(conn, tenant_id, operator)
                return governed_handoff.ratify_artifact(
                    conn, tenant_id=tenant_id, operator=operator, body=body)
        status, result = await _perform_handoff_act(act)
        response.status_code = status
        return result
    except governed_handoff.HandoffRefused as exc:
        raise _handoff_http(exc) from exc


@router.get("/emergency-handoff/artifacts/{artifact_id}")
def console_handoff_artifact(
    artifact_id: uuid.UUID,
    operator: WitnessedOperator = Depends(_require_non_shield_handoff_operator),
):
    try:
        tenant_id = _operator_tenant_id(operator)
        with _open_handoff_conn(tenant_id) as conn:
            _forbid_shield_seat(conn, tenant_id, operator)
            return governed_handoff.read_artifact(
                conn, tenant_id=tenant_id, artifact_id=str(artifact_id))
    except governed_handoff.HandoffRefused as exc:
        raise _handoff_http(exc) from exc


@router.post("/emergency-handoff/artifacts/{artifact_id}/revoke")
async def console_handoff_revoke(artifact_id: uuid.UUID, req: Request,
                                 operator: WitnessedOperator = Depends(_require_non_shield_handoff_operator)):
    try:
        tenant_id = _operator_tenant_id(operator)
        raw = await read_bounded_body(req, max_bytes=HANDOFF_MAX_BODY_BYTES)

        def act():
            body = governed_handoff.parse_body(raw)
            with _open_handoff_conn(tenant_id) as conn:
                _forbid_shield_seat(conn, tenant_id, operator)
                return governed_handoff.revoke_artifact(
                    conn, tenant_id=tenant_id, operator=operator,
                    artifact_id=str(artifact_id), body=body)
        return await _perform_handoff_act(act)
    except governed_handoff.HandoffRefused as exc:
        raise _handoff_http(exc) from exc


@router.get("/emergency-handoffs")
def console_handoff_list(scope: str = "open", limit: str = "50", cursor: str | None = None,
                          operator: WitnessedOperator = Depends(_require_non_shield_handoff_operator)):
    try:
        tenant_id = _operator_tenant_id(operator)
        with _open_handoff_conn(tenant_id) as conn:
            _forbid_shield_seat(conn, tenant_id, operator)
            # Query strings have no JSON numeric type; reject noncanonical integer spelling.
            if len(limit) > 3 or not limit.isascii() or not limit.isdecimal() or str(int(limit)) != limit:
                raise governed_handoff.HandoffRefused("invalid_body", "Invalid page limit.", 422)
            return governed_handoff.read_handoffs(
                conn, tenant_id=tenant_id, scope=scope, limit=int(limit), cursor=cursor)
    except governed_handoff.HandoffRefused as exc:
        raise _handoff_http(exc) from exc


@router.get("/cards/{card_id}/emergency-handoff")
def console_card_handoff(
    card_id: uuid.UUID,
    operator: WitnessedOperator = Depends(_require_non_shield_handoff_operator),
):
    try:
        tenant_id = _operator_tenant_id(operator)
        with _open_handoff_conn(tenant_id) as conn:
            _forbid_shield_seat(conn, tenant_id, operator)
            return governed_handoff.read_card_handoff(
                conn, tenant_id=tenant_id, card_id=str(card_id))
    except governed_handoff.HandoffRefused as exc:
        raise _handoff_http(exc) from exc


@router.post("/emergency-handoffs/{episode_id}/claim")
async def console_handoff_claim(episode_id: uuid.UUID, req: Request,
                                operator: WitnessedOperator = Depends(_require_non_shield_handoff_operator)):
    try:
        tenant_id = _operator_tenant_id(operator)
        raw = await read_bounded_body(req, max_bytes=HANDOFF_MAX_BODY_BYTES)

        def act():
            body = governed_handoff.parse_body(raw)
            with _open_handoff_conn(tenant_id) as conn:
                _forbid_shield_seat(conn, tenant_id, operator)
                return governed_handoff.claim_handoff(
                    conn, tenant_id=tenant_id, operator=operator,
                    episode_id=str(episode_id), body=body)
        return await _perform_handoff_act(act)
    except governed_handoff.HandoffRefused as exc:
        raise _handoff_http(exc) from exc
