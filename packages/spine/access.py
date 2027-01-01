"""The one writer of access seals: E10.2's "who looked, and why".

E10.2 asks that person-data access be logged and
reviewable. Every response that hands a served person's data to a human
stages exactly one row through `seal` (or `seal_page`), and `ROUTES` below
classifies every route the app serves so `tests/test_access_logging.py` can
walk the resolved route table and refuse a person-data route that does not
seal.

**THE LITERALS ARE THE REGISTERED ONES, AND NO WORD IS MINTED HERE (the
lead's D2).** `db/migrations/0002_sealed_store.sql:99-104` registers them and
`statespec/model.py` mirrors them. The reading taken, from the
design: `access.member_view` is E10.2's who/what/when seal
(`ARCHITECTURE.md`), card-free by card_scope's second arm
(`db/migrations/0127_governed_emergency_handoff.sql:1878-1894`); the export
is itself an event, `access.export_generated` (`ARCHITECTURE.md`),
card-tied because card_scope refuses it card-free
(`db/apply_harness.py`); `access.audience_viewed` is the
full-recipient-list render seal (`ARCHITECTURE.md:729-736`) and no route
renders such a list today, so nothing seals it yet. The literal for a route
lives in `ROUTES` alone: a later ratified operator word is a one-line change
there plus its schema act.

**CARD-FREE UNLESS THE SCHEMA REQUIRES A CARD (D3).** An `access.member_view`
row carries no card (the served cards ride in `subjects`), so it never enters
a card's Merkle leaves and moves no per-card clock, hold or verdict. The
export's seal is card-tied to the requested card because the schema demands
it; its inertness is witnessed in the test module.

**FAIL CLOSED AT THE CONSOLE, OPEN AT A MEMBER'S PAGE (D4).** A console route
stages on its own autocommit connection before it returns, so the row is
committed before the body leaves; a staging failure raises, the route answers
the framework's 500 (the same answer a database outage gives those routes) and
serves nothing. A member page is never withheld for its seal: `seal_page`
logs the failure by exception class and route template only, the receipt
door's posture (`api/app.py`). A refusal that serves no person's data seals
nothing. Redisplaying the holder's existing status still records that read.

**REFS ONLY (D8).** The payload is `scope`, `route`, `purpose`, `seat`,
`subjects`, `count`, `at` (the export adds `tenant`, `events`, `as_of`), and
the actor rides in `_actor` for the fold to lift out. Subjects are internal
record ids by kind (never a raw `member_ref` — restore-reach reads record
their served `task_id` and `notice_id` UUIDs instead, so no member-shaped
identifier or contact-like token is ever sealed). Never a person's words,
media or contact, never an `actor_ref` copied from a served row, never a
header, address or user agent. `stage` refuses a subject that is not
id-shaped, a seat that is not a valid operator handle (`0092`'s
`^[!-~]{1,64}$`), and any non-seat field (or email-shaped seat)
`pii.non_fictional_pii` flags, before anything is written.

**ACTORS (D7).** A witnessed operator's read seals `{human, handle}` from
`require_operator` (including `/queue` and `/evidence` since #534/#920); an
unwitnessed reader (a receipt link's holder, an `/ask/{token}` holder) seals
`{system_job, <scope>}` with `seat` null, because no person is proven. That is
MD-4's reasoning for its own `access.member_view` (the member-record access
convention), whose `scope` convention this keeps.
"""
import contextlib
import contextvars
import hashlib
import json
import logging
import math
import os
import re
import time
from datetime import datetime, timezone
from types import MappingProxyType
from uuid import UUID

import psycopg
from psycopg import Connection, Error as PgError, OperationalError
from psycopg.pq import TransactionStatus
from pydantic import BaseModel

from packages.spine.pii import non_fictional_pii
from packages.spine.reasons import require_canonical_uuid
from packages.spine.tenancy import assert_session_tenant

MEMBER_VIEW = "access.member_view"
EXPORT = "access.export_generated"
AUDIENCE = "access.audience_viewed"
#: The keys each literal adds to the common payload (D8).
_EXTRA = MappingProxyType({MEMBER_VIEW: frozenset(), EXPORT: frozenset({"tenant", "events",
                                                       "as_of"}),
          AUDIENCE: frozenset({"by", "approval_context"})})
_COMMON = frozenset({"scope", "route", "purpose", "seat", "subjects",
                     "count", "at"})
#: Response keys that name a subject, and the kind each one is filed under.
#: `member_ref` is deliberately excluded: restore-reach reads carry internal
#: `task_id` and `notice_id` UUIDs instead so schema-valid member refs
#: (`^[!-~]{1,64}$`, including 10-digit IDs, slashes, leading underscores, or
#: `555-01xx` tokens) are never sealed verbatim, omitted, or tripped by PII.
_KINDS = MappingProxyType({"card_id": "card", "report_id": "report", "task_id": "task",
          "appeal_id": "appeal", "notice_id": "notice", "page_id": "page",
          "assignment_id": "assignment", "episode_id": "episode",
          "artifact_id": "artifact", "quarantine_id": "quarantine",
          "seal_ref": "record_request"})
_KNOWN_KINDS = frozenset(_KINDS.values())
#: An id: no space, no `@`, no `+`, so words and contacts are refused.
_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,127}")
#: A directory operator handle (`0092`'s `operators_handle_is_a_name` CHECK).
_HANDLE = re.compile(r"[!-~]{1,64}")

PERSON_DATA = "person_data"
OWN_RATIFIED_SEAL = "own_ratified_seal"
NO_PERSON_DATA = "no_person_data"
_RESOLVE_ROUTE = "POST /api/console/escalations/{task_id}/resolve"

#: **EVERY ROUTE THE APP SERVES, CLASSIFIED (D5).** person_data:
#: (literal, scope, purpose). own_ratified_seal and no_person_data: the
#: reason, with the path:line of the evidence (the response model's fields or
#: the return expression). The census test derives the served set from the
#: resolved route table and refuses undeclared routes or stale entries.
#: The console build adds the two optional static registrations below.
_SEAL = MappingProxyType({
    "GET /api/console/escalations": (
        MEMBER_VIEW, "console.escalations",
        "work the unreached people's restore-reach tasks"),
    "GET /api/console/cards/{card_id}/ledger": (
        MEMBER_VIEW, "console.card_ledger",
        "read one card's sealed record"),
    "GET /api/console/cards/{card_id}/ledger/as-recorded": (
        MEMBER_VIEW, "console.card_ledger_as_recorded",
        "read one card's sealed record as it stood at a time"),
    "GET /api/console/cards/{card_id}/late-disposition": (
        MEMBER_VIEW, "console.late_disposition",
        "read one card's disposition facts"),
    "GET /api/console/cards/{card_id}/export": (
        EXPORT, "console.card_export",
        "export the sealed proof for offline verification"),
    "GET /api/console/appeals": (
        MEMBER_VIEW, "console.appeals", "answer open appeals"),
    _RESOLVE_ROUTE: (
        MEMBER_VIEW, "console.resolve_escalation",
        "resolve a restore-reach task"),
    "GET /api/console/queue": (
        MEMBER_VIEW, "console.queue", "triage the report queue"),
    "GET /api/console/cards/{card_id}/evidence": (
        MEMBER_VIEW, "console.card_evidence",
        "read why the system concluded what it did"),
    "GET /api/console/record-requests": (
        MEMBER_VIEW, "console.record_requests",
        "read and answer people's record requests"),
    "GET /api/console/retention": (
        MEMBER_VIEW, "console.retention",
        "inspect institutional retention schedules, legal holds, and report retention clocks"),
    "GET /r/{receipt}": (
        MEMBER_VIEW, "receipt_door", "the reporter reads her own status"),
    "POST /r/{receipt}": (
        MEMBER_VIEW, "receipt_door", "serve the reporter's status after a contest form submission"),
    "GET /ask/{token}": (
        MEMBER_VIEW, "ask_door", "the asker reads her record request's status"),
})
_OWN = MappingProxyType({
    "GET /n/{token}": (
        "its first counted fetch seals the ratified `delivery.page_fetched` "
        "(api/app.py:1424-1470; Q-27/Q-28, fix_plan.md:18916-18922); a "
        "per-fetch seal on a shareable link would override that band"),
})
_C = "packages/spine/api/console_api.py"
_A = "packages/spine/api/app.py"
_S = "packages/spine/api/session.py"
_NONE = MappingProxyType({
    "GET /openapi.json": "framework schema page; no store read",
    "GET /docs": "framework schema page; no store read",
    "GET /docs/oauth2-redirect": "framework schema page; no store read",
    "GET /redoc": "framework schema page; no store read",
    "GET /api/console/send-posture":
        f"SendPosture: switch state; thrown_by is a staff seat ({_C}:403)",
    "GET /api/console/health":
        f"ConsoleHealth: beat, breaker and spend facts ({_C}:558)",
    "GET /api/console/beat-alarm":
        f"BeatAlarm: stopped-beat page id, delivery state, observer timestamp, "
        f"and staff seat/acknowledger refs ({_C}:670; console/posture.py)",
    "GET /api/console/quarantine":
        f"QuarantinedRow: ids, reason code, claimed channel/tier/lane "
        f"({_C}:706; console/quarantine.py)",
    "POST /api/console/quarantine/{quarantine_id}/readmit":
        "ids and the readmitting seat (intake/damper.py:1435)",
    "GET /api/console/cards/{card_id}/notices":
        f"CardNotice: campus notice words, staff refs, recipient COUNT and "
        f"delivery counts; no recipient ({_C}:977)",
    "POST /api/console/cards/{card_id}/handoff-confirmed":
        f"card id and the seat ({_C}:1123)",
    "POST /api/console/cards/{card_id}/contact-attempted":
        f"card id, overlay and the seat ({_C}:1240)",
    "GET /api/console/oncall/roster":
        "a revision and staff seat refs, each with its endpoint's last two "
        "characters (api/oncall_roster.py:110-126)",
    "PUT /api/console/oncall/roster":
        "the roster, as the read (api/oncall_roster.py:110-126)",
    "POST /api/console/cards/{card_id}/ratify": f"card id ({_C}:1214)",
    "POST /api/console/cards/{card_id}/route":
        f"card id and a staff owner ref ({_C}:1260)",
    "POST /api/console/cards/{card_id}/not-campus": f"card id ({_C}:1316)",
    "GET /api/console/stale":
        "task id, card id, kind, age (escalation.py:435)",
    "POST /api/console/stale/{task_id}/resolve": f"task id ({_C}:1365)",
    "GET /api/console/cards/{card_id}/holds":
        "CardHolds: ids, machine words, a people COUNT, ride-back row codes "
        "(console/holds.py:165-222)",
    "POST /api/console/cards/{card_id}/audiences/{audience_idx}/discharge":
        "card id, index, status, seat (protect.py:259)",
    "POST /api/console/notices/{notice_id}/withdraw":
        "notice id, state, a count (notify/lifecycle.py:404-409)",
    "POST /api/console/notices/{notice_id}/resolve":
        "notice id, state, a count (notify/lifecycle.py:404-409)",
    "GET /api/console/commands/{command_id}":
        "command id, card id, operation and outcome class only; no person, "
        "report text, claims or reasons (api/operator_commands.py:known_outcome)",
    "POST /api/console/notices/{notice_id}/approve":
        f"approval id, state, seat ({_C}:1855)",
    "POST /api/console/notices/{notice_id}/reject":
        f"notice id, state, a count, seat ({_C}:1954)",
    "POST /api/console/notices/{notice_id}/instruction":
        f"echoes the instruction the seat just typed ({_C}:2109)",
    "POST /api/console/send-posture/freeze":
        f"SendPosture, as the read ({_C}:2412)",
    "POST /api/console/send-posture/freeze/lift":
        f"SendPosture, as the read ({_C}:2412)",
    "POST /api/console/send-posture/freeze/reason":
        f"SendPosture, as the read ({_C}:2937)",
    "GET /api/console/send-posture/serious-event":
        f"SeriousEventPosture: campus/zone serious-event episodes; staff seats and operational reasons only ({_C})",
    "POST /api/console/send-posture/serious-event/activate":
        f"SeriousEventEpisode: staff seat, scope, TTL and operational reason only ({_C})",
    "POST /api/console/send-posture/serious-event/{mode_id}/renew":
        f"SeriousEventEpisode: staff seat, scope, TTL and operational reason only ({_C})",
    "POST /api/console/send-posture/serious-event/{mode_id}/stand-down":
        f"SeriousEventEpisode: staff seat, scope and operational reason only ({_C})",
    "POST /api/console/cards/{card_id}/corrections":
        f"a flag and the seat ({_C}:2639)",
    "POST /api/console/cards/{card_id}/confessions":
        f"notice id, state, seats ({_C}:2758)",
    "POST /api/console/cards/{card_id}/reopen":
        "card id, bases, seat (notify/correction.py:164)",
    "POST /api/console/appeals/{appeal_id}/answer":
        "appeal id, outcome, seat (appeal.py:537)",
    "POST /api/console/appeals/{appeal_id}/take-over":
        "appeal id and staff seats (appeal.py:1742)",
    "POST /api/console/record-requests/{request_id}/answer":
        "request id, submitted answer class, and answering seat "
        "(api/record_requests_api.py:109)",
    "POST /api/console/record-requests/{request_id}/pass":
        "request id, backup role, passing seat, and submitted reason "
        "(api/record_requests_api.py:128)",
    "POST /api/console/record-requests/floods/{flood_id}/end":
        "flood id, answered count, and closing seat "
        "(api/record_requests_api.py:147)",
    "POST /api/console/retention/policies/proposals":
        "policy proposal id, commitment, schedule parameters, and proposing staff seat "
        "(api/retention_api.py:create_policy_proposal)",
    "POST /api/console/retention/policies/proposals/{proposal_id}/co-sign":
        "co-signed proposal and established policy parameters with staff seats "
        "(api/retention_api.py:co_sign_policy_proposal)",
    "POST /api/console/retention/policies/proposals/{proposal_id}/refuse":
        "refused policy proposal id and refusing staff seat "
        "(api/retention_api.py:refuse_policy_proposal)",
    "POST /api/console/retention/policies/proposals/{proposal_id}/revoke":
        "revoked policy proposal id and revoking staff seat "
        "(api/retention_api.py:revoke_policy_proposal)",
    "POST /api/console/retention/legal-holds":
        "legal hold id, redacted scope summary, affected card ids, and placing staff seat "
        "(api/retention_api.py:create_legal_hold)",
    "POST /api/console/retention/legal-holds/{hold_id}/lift":
        "lifted legal hold id, affected card ids, and lifting staff seat "
        "(api/retention_api.py:lift_legal_hold_route)",
    "POST /api/console/retention/clocks/{clock_id}/pause":
        "pause id, clock id, cause, state, and timestamp "
        "(api/retention_api.py:pause_clock_route)",
    "POST /api/console/retention/clocks/{clock_id}/resume":
        "clock id, resumed pause ids, state, and effective expiry "
        "(api/retention_api.py:resume_clock_route)",
    "GET /api/console/dispatch":
        f"pages and assignments: ids and staff contact/assignee refs "
        f"({_C}:2892)",
    "POST /api/console/pages/{page_id}/acknowledge":
        f"page id, seat ({_C}:2984)",
    "GET /api/console/pages/manual-required":
        "page id, task kind, deadline and cascade; no actor, subject reference "
        "or endpoint (api/oncall_roster.py:manual_required)",
    "POST /api/console/pages/{page_id}/manual-fallback":
        "staff action receipt: page id, witnessed operator and the operator's "
        "submitted outcome and optional seat reference "
        "(api/oncall_roster.py:record_manual_fallback)",
    "POST /api/console/cards/{card_id}/assign":
        f"assignment id, seat ({_C}:3076)",
    "POST /api/console/assignments/{assignment_id}/acknowledge":
        f"assignment id, state ({_C}:3165)",
    "POST /api/console/assignments/{assignment_id}/reassign":
        f"assignment id, seat ({_C}:3271)",
    "POST /api/console/assignments/{assignment_id}/acknowledge-on-behalf":
        f"assignment id, state, staff seats ({_C}:3356)",
    "POST /api/console/cards/{card_id}/attest-verification":
        "card id, class, seat (verification.py:456)",
    "POST /api/console/cards/{card_id}/ride-back":
        "ids, state, seat (ride_back.py:565)",
    "POST /api/console/work-orders/{wo_id}/close":
        f"work order id, cause, seat ({_C}:3596)",
    "POST /api/console/emergency-handoff/artifacts":
        "the campus artifact: responder contacts (staff), ids "
        "(triage/handoff.py:253-256)",
    "GET /api/console/emergency-handoff/artifacts/{artifact_id}":
        "the campus artifact: responder contacts (staff), template, ids "
        "(triage/handoff.py:357)",
    "POST /api/console/emergency-handoff/artifacts/{artifact_id}/revoke":
        "revocation reply: ids, time, seat (triage/handoff.py:323-335)",
    "GET /api/console/emergency-handoffs":
        "episodes: ids, phases, responder attempts, staff owner "
        "(triage/handoff.py:541-555, :601)",
    "GET /api/console/cards/{card_id}/emergency-handoff":
        "card id, overlay, episode as above (triage/handoff.py:739)",
    "POST /api/console/emergency-handoffs/{episode_id}/claim":
        "episode as above (triage/handoff.py:775-789)",
    "POST /api/console/session/login": f"WhoAmI: the staff seat ({_S}:629)",
    "GET /api/console/session/whoami": f"WhoAmI: the staff seat ({_S}:697)",
    "GET /api/console/session/oidc/start": "a redirect; no store read",
    "GET /api/console/session/oidc/callback":
        "signs a staff seat in; no served person",
    "POST /api/console/session/logout": "clears the cookie; no store read",
    "POST /api/reports/{report_id}/deflection-rendered":
        f"DeflectionSealOut: two booleans ({_A}:561-563)",
    "POST /api/reports":
        f"ReportOut: ids and an echo of what this request submitted "
        f"({_A}:773-815)",
    "POST /webhooks/sms/inbound":
        f"SmsInboundOut: a fixed reply and a disposition ({_A}:983-1057)",
    "POST /webhooks/email/events":
        f"EmailEventOut: a disposition ({_A}:1145)",
    "POST /n/{token}/{word}": f"a fixed thanks page ({_A}:1610)",
    "GET /stop-email/{token}": f"fixed confirmation words ({_A}:1687)",
    "POST /stop-email/{token}": f"fixed confirmation words ({_A}:1705)",
    "GET /api/intake/safety-posture":
        f"SafetyPostureOut: one boolean ({_A}:1726)",
    "GET /ask":
        "static question form; reads only tenants.synthetic (api/ask_door.py:319)",
    "POST /ask":
        "new request link, short reference, and echo of what this request "
        "submitted (api/ask_door.py:401-410)",
    "POST /ask/report":
        "fixed confirmation words and new report receipt link "
        "(api/ask_door.py:489-507)",
    "GET /healthz": f"LivenessOut: a fixed word ({_A}:1788)",
})
# These registrations exist only when the application ships web/dist.
# The shell and its bundled assets are files from that build.
_CONSOLE_STATIC = MappingProxyType({
    "MOUNT /assets": f"StaticFiles serves the built assets directory ({_A}:mount_console)",
    "GET /{spa_path:path}": f"FileResponse serves the built index.html ({_A}:mount_console)",
})

ROUTES = MappingProxyType({**{k: PERSON_DATA for k in _SEAL},
          **{k: OWN_RATIFIED_SEAL for k in _OWN},
          **{k: NO_PERSON_DATA for k in _NONE},
          **{k: NO_PERSON_DATA for k in _CONSOLE_STATIC}})

#: Public-door routes whose unwitnessed `access.member_view` seals are
#: restrained per `(tenant_id, route, canonical_subjects)` in a rolling
#: PostgreSQL window (#1433) so a fetch loop on one public link cannot turn
#: a public door into an unbounded chain-append primitive, while ordinary
#: member lifecycle reads stay audited and console/operator reads remain
#: completely untouched.
_PUBLIC_DOOR_SEAL_ROUTES = frozenset({
    "GET /r/{receipt}",
    "POST /r/{receipt}",
    "GET /ask/{token}",
})
PUBLIC_DOOR_SEAL_CAP = 10
PUBLIC_DOOR_SEAL_WINDOW_SECONDS = 3600

_log = logging.getLogger(__name__)
#: Internal per-call-frame handoff so `seal_page()` and `seal()` can enforce
#: `assert_session_tenant(cur, tenant_id)` before route/seat/payload checks
#: and still delegate to `seal()`/`stage()` without executing duplicate tenancy
#: queries.
_VERIFIED_TENANT_CHECK: contextvars.ContextVar[tuple[object, str] | None] = (
    contextvars.ContextVar("_VERIFIED_TENANT_CHECK", default=None)
)
#: Internal per-call-frame handoff so `seal_page()` stamps `created_at` with
#: post-lock `clock_timestamp()` (preventing pre-lock `now()` backdating and
#: `store/fold.py` causal inversion after advisory-lock waits) and supplies the
#: PostgreSQL-computed `0168` `public_door_seal_key` (plain CHECK-constrained
#: column preserving `0131` `BEFORE UPDATE` fold parity). Console seals keep a
#: NULL key and use transaction start except for the response to a Close.
_STAGE_PUBLIC_DOOR_SEAL: contextvars.ContextVar[tuple[object, str, str] | None] = (
    contextvars.ContextVar("_STAGE_PUBLIC_DOOR_SEAL", default=None)
)


class Refused(Exception):
    """A seal that would break D8 or the schema's card rule. Raised before
    anything is written; the message names the rule, never a value. Not a
    `ValueError`, so the export's flat-404 handler cannot swallow it."""


def _canonical_uuid_value(value: object, *, field: str) -> str:
    t = type(value)
    if t is UUID:
        try:
            return _canonical_exact_uuid_obj(value)
        except Refused:
            raise ValueError(f"{field} must be a valid UUID") from None
    if t is not str:
        raise ValueError(f"{field} must be a valid UUID")
    return require_canonical_uuid(value, field=field)


def _canonical_tenant_id(tenant_id: object) -> str:
    try:
        return _canonical_uuid_value(tenant_id, field="tenant_id")
    except ValueError:
        raise Refused("the access record requires its bound tenant") from None


def _canonical_card_id(card_id: object) -> str:
    try:
        return _canonical_uuid_value(card_id, field="card_id")
    except ValueError:
        raise Refused("an access seal card_id must be a valid UUID") from None


def _db_outage_cause(exc: BaseException) -> psycopg.Error | None:
    """Return the underlying `psycopg.Error` when `assert_session_tenant()`
    wrapped a DB outage / connection / transaction error (anything other than
    a malformed `app.tenant_id` UUID `InvalidTextRepresentation`), else None."""
    seen: set[int] = set()
    cur_exc = exc.__cause__
    while cur_exc is not None and id(cur_exc) not in seen:
        seen.add(id(cur_exc))
        if isinstance(cur_exc, psycopg.Error):
            if isinstance(cur_exc, psycopg.errors.InvalidTextRepresentation):
                return None
            return cur_exc
        cur_exc = cur_exc.__cause__
    return None


def _assert_bound_tenant(cur, tenant_id: str) -> None:
    try:
        assert_session_tenant(cur, tenant_id)
    except ValueError as exc:
        db_err = _db_outage_cause(exc)
        if db_err is not None:
            raise db_err from None
        raise Refused("the access record requires its bound tenant") from None


def _canonical_exact_uuid_obj(value: UUID) -> str:
    # Caller enforces `type(value) is UUID`; stdlib `uuid.UUID` uses C
    # `__slots__` with `object.__getattribute__`, so `value.int` reads the slot
    # directly with no subclass hook and no reflective dunder call.
    try:
        v_int = value.int
    except AttributeError:
        raise Refused("a subject UUID is malformed") from None
    if type(v_int) is not int or not (0 <= v_int < (1 << 128)):
        raise Refused("a subject UUID is malformed")
    return str(UUID(int=v_int))


def subjects_of(served) -> dict[str, list[str]]:
    """The served objects' ids by kind, read from a response (a model, a
    dict or a list of them)."""
    found: dict[str, set[str]] = {}
    active: set[int] = set()
    visited: set[int] = set()
    # Keep dumped BaseModel dicts alive for the walk so CPython cannot reuse
    # their memory addresses while `visited` tracks completed container ids.
    dumped_keepalive: list[object] = []
    stack: list[tuple[bool, object]] = [(False, served)]
    while stack:
        is_exit, node = stack.pop()
        if is_exit:
            active.remove(node)  # type: ignore[arg-type]
            visited.add(node)  # type: ignore[arg-type]
            continue
        t_node = type(node)
        if issubclass(t_node, BaseModel):
            if issubclass(t_node, (dict, list, tuple)):
                raise Refused("subjects must be read from exact response containers")
            nid = id(node)
            if nid in visited:
                continue
            if nid in active:
                raise Refused("subjects response contains a circular reference")
            try:
                dumped = BaseModel.model_dump(node, mode="json")
            except Exception:
                raise Refused("subjects could not be read from response model") from None
            dumped_keepalive.append(dumped)
            active.add(nid)
            stack.append((True, nid))
            node = dumped
            t_node = type(node)
        if t_node is dict:
            nid = id(node)
            if nid in visited:
                continue
            if nid in active:
                raise Refused("subjects response contains a circular reference")
            active.add(nid)
            stack.append((True, nid))
            for key, value in dict.items(node):
                t_key = type(key)
                if t_key is not str and issubclass(t_key, str):
                    raise Refused("subjects response keys must be exact strings")
                t_val = type(value)
                if t_key is str and key in _KINDS:
                    if t_val is str:
                        if _ID.fullmatch(value):
                            found.setdefault(_KINDS[key], set()).add(value)
                        continue
                    if t_val is UUID:
                        ref = _canonical_exact_uuid_obj(value)
                        if _ID.fullmatch(ref):
                            found.setdefault(_KINDS[key], set()).add(ref)
                        continue
                    if issubclass(t_val, (str, UUID)):
                        raise Refused("a subject is not id-shaped")
                if issubclass(t_val, (BaseModel, dict, list, tuple)):
                    stack.append((False, value))
        elif t_node is list or t_node is tuple:
            nid = id(node)
            if nid in visited:
                continue
            if nid in active:
                raise Refused("subjects response contains a circular reference")
            active.add(nid)
            stack.append((True, nid))
            items = list.__iter__(node) if t_node is list else tuple.__iter__(node)
            for item in items:
                stack.append((False, item))
        elif issubclass(t_node, (dict, list, tuple)):
            raise Refused("subjects must be read from exact response containers")
    return {k: sorted(v) for k, v in sorted(found.items())}


_MAX_JSON_DEPTH = 16
_MAX_JSON_NODES = 4096


def _require_valid_utf8_text(value: str) -> str:
    if "\x00" in value:
        raise Refused("the seal payload carries invalid UTF-8 text")
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        raise Refused("the seal payload carries invalid UTF-8 text") from None
    return value


def _materialize_json(value: object) -> object:
    """Recursively validate and copy ``value`` into fresh exact built-in JSON
    types (``dict`` with exact ``str`` keys, ``list``, exact ``str``, exact
    ``int``, exact finite ``float``, ``bool``, ``None``), refusing subclasses,
    NUL bytes, lone UTF-16 surrogates, non-finite floats (``NaN``/``Inf``),
    circular references, and excessive depth or node count with ``Refused``."""
    nodes = 0
    active: set[int] = set()

    def _walk(node: object, depth: int) -> object:
        nonlocal nodes
        nodes += 1
        if nodes > _MAX_JSON_NODES or depth > _MAX_JSON_DEPTH:
            raise Refused("the seal payload exceeds structural bounds")
        t = type(node)
        if node is None or t is bool or t is int:
            return node
        if t is str:
            return _require_valid_utf8_text(node)
        if t is float:
            if not math.isfinite(node):
                raise Refused("the seal payload carries a non-finite number")
            return node
        if t is list or t is tuple:
            nid = id(node)
            if nid in active:
                raise Refused("the seal payload contains a circular reference")
            active.add(nid)
            try:
                items = list.__iter__(node) if t is list else tuple.__iter__(node)
                return [_walk(item, depth + 1) for item in items]
            finally:
                active.remove(nid)
        if t is dict:
            nid = id(node)
            if nid in active:
                raise Refused("the seal payload contains a circular reference")
            active.add(nid)
            try:
                out: dict[str, object] = {}
                for k, v in dict.items(node):
                    if type(k) is not str:
                        raise Refused("the seal payload keys must be exact strings")
                    _require_valid_utf8_text(k)
                    out[k] = _walk(v, depth + 1)
                return out
            finally:
                active.remove(nid)
        raise Refused("the seal payload is not JSON-serializable")

    return _walk(value, 0)


def _has_pii_in_materialized(node: object) -> bool:
    """Scan every exact ``str`` key and leaf in an already-materialized JSON
    tree with ``non_fictional_pii`` (preserving raw Unicode for #2738 folding)."""
    stack = [node]
    while stack:
        cur_node = stack.pop()
        t = type(cur_node)
        if t is str:
            if non_fictional_pii(cur_node):
                return True
        elif t is list:
            stack.extend(cur_node)
        elif t is dict:
            for k, v in cur_node.items():
                if non_fictional_pii(k):
                    return True
                stack.append(v)
    return False


def stage(cur, *, tenant_id: str, literal: str, card_id: str | None,
          payload: dict, actor: dict) -> datetime | None:
    """Validate, then stage exactly one access row on `cur` (the house form,
    `appeal.py::_stage`)."""
    tenant_id = _canonical_tenant_id(tenant_id)
    verified = _VERIFIED_TENANT_CHECK.get()
    if verified is not None and verified[0] is cur and verified[1] == tenant_id:
        _VERIFIED_TENANT_CHECK.set(None)
    else:
        _assert_bound_tenant(cur, tenant_id)
    if type(literal) is not str or literal not in _EXTRA:
        raise Refused("not a registered access literal this writer seals")
    if (card_id is None) != (literal == MEMBER_VIEW):
        raise Refused("only access.member_view is card-free, and it always is")
    if card_id is not None:
        card_id = _canonical_card_id(card_id)
    if type(payload) is not dict:
        raise Refused("the payload keys are not the access seal's keys")
    if type(actor) is not dict:
        raise Refused("an access seal actor must be a dict")
    payload = _materialize_json(payload)
    actor = _materialize_json(actor)
    if not (type(payload.get("scope")) is str and payload["scope"]):
        raise Refused("an access seal names its scope")
    if set(payload) != _COMMON | _EXTRA[literal]:
        raise Refused("the payload keys are not the access seal's keys")
    seat = payload["seat"]
    if seat is not None and not (type(seat) is str
                                 and _HANDLE.fullmatch(seat)):
        raise Refused("an access seal seat must be a valid operator handle")
    subjects = payload["subjects"]
    if (type(subjects) is not dict
            or not set(subjects) <= _KNOWN_KINDS):
        raise Refused("subjects are ids filed by a known kind")
    for ids in subjects.values():
        if type(ids) is not list:
            raise Refused("a subject is not id-shaped")
        for value in ids:
            if not (type(value) is str and _ID.fullmatch(value)):
                raise Refused("a subject is not id-shaped")
    # 0092 admits any ^[!-~]{1,64}$ operator handle (including numeric campus
    # seat IDs such as 10-digit runs starting 2-9 that false-positive against
    # pii.PHONE). Scan all non-seat fields and any mismatched actor ref in
    # full (both raw materialized leaves and ensure_ascii=False JSON so
    # Unicode confusables never hide behind \uXXXX escapes), while still
    # refusing real emails in the seat handle itself.
    non_seat_payload = {k: v for k, v in payload.items() if k != "seat"}
    non_seat_actor = (
        {k: v for k, v in actor.items() if k != "ref"}
        if (type(seat) is str
            and actor.get("type") == "human"
            and actor.get("ref") == seat)
        else actor)
    if (_has_pii_in_materialized(non_seat_payload)
            or _has_pii_in_materialized(non_seat_actor)):
        raise Refused("the seal carries non-fictional person-data")
    try:
        non_seat_json = json.dumps(
            {**non_seat_payload, "_actor": non_seat_actor},
            ensure_ascii=False,
            allow_nan=False,
        )
        body = json.dumps(
            {**payload, "_actor": actor},
            ensure_ascii=False,
            allow_nan=False,
        )
    except (TypeError, ValueError):
        raise Refused("the seal payload is not JSON-serializable") from None
    if non_fictional_pii(non_seat_json):
        raise Refused("the seal carries non-fictional person-data")
    if type(seat) is str and "email" in non_fictional_pii(seat):
        raise Refused("the seal carries non-fictional person-data")
    public_seal = _STAGE_PUBLIC_DOOR_SEAL.get()
    if (
        public_seal is not None
        and public_seal[0] is cur
        and public_seal[1] == tenant_id
    ):
        _STAGE_PUBLIC_DOOR_SEAL.set(None)
        cur.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload, created_at, public_door_seal_key) "
            "VALUES (%s, %s, %s, %s, clock_timestamp(), %s)",
            (tenant_id, card_id, literal, body, public_seal[2]))
    elif literal == MEMBER_VIEW and payload["route"] == _RESOLVE_ROUTE:
        # Only this answer follows a Close timed after lock waits. Return
        # the stored instant so the same transaction can check both rows.
        cur.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload, created_at) VALUES (%s, %s, %s, %s, clock_timestamp()) "
            "RETURNING created_at",
            (tenant_id, card_id, literal, body))
        return cur.fetchone()[0]
    else:
        cur.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) VALUES (%s, %s, %s, %s)",
            (tenant_id, card_id, literal, body))
    return None


def _normalize_subjects(
    subjects: dict | None,
    *,
    base: dict[str, list[str]] | None = None,
) -> dict[str, list[str]]:
    found: dict[str, list[str]] = (
        {k: list(v) for k, v in base.items()} if base else {}
    )
    if subjects is not None:
        if type(subjects) is not dict:
            raise Refused("subjects are ids filed by a known kind")
        for kind, ids in dict.items(subjects):
            if type(kind) is not str or kind not in _KNOWN_KINDS:
                raise Refused("subjects are ids filed by a known kind")
            t_ids = type(ids)
            if t_ids is list:
                iter_fn = list.__iter__
            elif t_ids is tuple:
                iter_fn = tuple.__iter__
            elif t_ids is set:
                iter_fn = set.__iter__
            elif t_ids is frozenset:
                iter_fn = frozenset.__iter__
            else:
                raise Refused("a subject is not id-shaped")
            clean_ids: list[str] = []
            for item in iter_fn(ids):
                if type(item) is not str or not _ID.fullmatch(item):
                    raise Refused("a subject is not id-shaped")
                clean_ids.append(item)
            found[kind] = sorted(set(found.get(kind, ())) | set(clean_ids))
    return {k: v for k, v in sorted(found.items())}


def _public_door_seal_allowed(
    cur,
    *,
    tenant_id: str,
    route: str,
    subjects_json: str,
) -> str | None:
    """Enforce the per-link rolling-window restraint for public-door reads
    (#1433) inside the caller's open transaction.

    Serializes concurrent workers per `(tenant_id, route, subjects_json)` with
    a transaction-scoped `pg_advisory_xact_lock` on an opaque SHA-256 key,
    pre-computes a leakproof post-lock cutoff (`clock_timestamp() - interval`)
    and `0168`'s canonical `md5` key in one statement, then runs an O(1) bounded
    index lookup over `spine.event_staging` (`event_staging_public_door_window`,
    folded and unfolded rows alike — `0131` guarantees staged rows are never
    deleted). Returns the PostgreSQL-computed `seal_key` when staging is
    permitted (so `stage()` writes the byte-exact key enforced by `0168`'s
    `CHECK` constraint), or `None` when the window cap is reached.

    Post-scrub `GET /ask/{token}` reads (`subjects={}`, after
    `record_requests.sweep` clears `seal_salt`) intentionally share one
    per-tenant `PUBLIC_DOOR_SEAL_CAP` / `PUBLIC_DOOR_SEAL_WINDOW_SECONDS`
    bucket across scrubbed links: under `#528`, no scrubbed link identifier or
    salt may be retained, so a per-scrubbed-link key would re-introduce the
    linkability that the scrub removes.
    """
    cap = PUBLIC_DOOR_SEAL_CAP
    window_seconds = PUBLIC_DOOR_SEAL_WINDOW_SECONDS
    if type(cap) is not int or cap < 1:
        raise Refused("public door seal cap must be a positive integer")
    if type(window_seconds) is not int or window_seconds < 1:
        raise Refused("public door seal window must be a positive integer")
    digest = hashlib.sha256(
        f"{tenant_id}\x00{route}\x00{subjects_json}".encode("utf-8")
    ).hexdigest()
    cur.execute(
        "SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
        (f"access.seal_page:{digest}",),
    )
    cur.execute(
        "SELECT clock_timestamp() - make_interval(secs => %s), "
        "md5(%s || '|' || (%s::jsonb)::text)",
        (window_seconds, route, subjects_json),
    )
    window_row = cur.fetchone()
    if window_row is None or len(window_row) != 2 or window_row[0] is None:
        raise Refused("public door seal window cutoff could not be read")
    cutoff_ts, seal_key = window_row
    if type(seal_key) is not str or not seal_key:
        raise Refused("public door seal key could not be derived")
    cur.execute(
        "SELECT 1 FROM spine.event_staging "
        "WHERE tenant_id = %s "
        "AND public_door_seal_key IS NOT NULL "
        "AND public_door_seal_key = %s "
        "AND created_at > %s "
        "ORDER BY created_at DESC "
        "LIMIT %s",
        (tenant_id, seal_key, cutoff_ts, cap),
    )
    return seal_key if len(cur.fetchall()) < cap else None


def seal(cur, route: str, *, tenant_id: str, seat, served=None,
         subjects: dict | None = None, card_id: str | None = None,
         extra: dict | None = None) -> datetime | None:
    """Stage `route`'s one access row. `seat` is the `WitnessedOperator`
    from `require_operator`, or None where no person is proven (D7).
    `subjects` adds ids the response does not itself carry.
    Only the resolve POST returns the access row's database timestamp."""
    tenant_id = _canonical_tenant_id(tenant_id)
    verified = _VERIFIED_TENANT_CHECK.get()
    if verified is not None and verified[0] is cur and verified[1] == tenant_id:
        _VERIFIED_TENANT_CHECK.set(None)
    else:
        _assert_bound_tenant(cur, tenant_id)
    if type(route) is not str or ROUTES.get(route) != PERSON_DATA:
        raise Refused("that route is not classified as a person-data read")
    literal, scope, purpose = _SEAL[route]
    found = _normalize_subjects(subjects, base=subjects_of(served))
    extra_clean: dict[str, object] = {}
    if extra is not None:
        if type(extra) is not dict:
            raise Refused("the payload keys are not the access seal's keys")
        extra_keys: set[str] = set()
        for k, v in dict.items(extra):
            if type(k) is not str:
                raise Refused("the payload keys are not the access seal's keys")
            extra_keys.add(k)
            extra_clean[k] = v
        if not (extra_keys <= _EXTRA[literal]):
            raise Refused("the payload keys are not the access seal's keys")
    if seat is None:
        handle = None
    else:
        try:
            handle = seat.handle
        except Exception:
            raise Refused("an access seal seat must be a witnessed operator") from None
        if type(handle) is not str or not _HANDLE.fullmatch(handle):
            raise Refused("an access seal seat must be a valid operator handle")
    if literal == EXPORT and handle is None:
        raise Refused("an export seal requires the witnessed seat")
    actor = ({"type": "human", "ref": handle} if handle is not None
             else {"type": "system_job", "ref": scope})
    tok = _VERIFIED_TENANT_CHECK.set((cur, tenant_id))
    try:
        return stage(cur, tenant_id=tenant_id, literal=literal, card_id=card_id,
                     actor=actor, payload={
                         "scope": scope, "route": route, "purpose": purpose,
                         "seat": handle, "subjects": found,
                         "count": sum(len(ids) for ids in found.values()),
                         "at": datetime.now(timezone.utc).isoformat(),
                         **extra_clean})
    finally:
        _VERIFIED_TENANT_CHECK.reset(tok)


def _stage_page(cur, route: str, *, tenant_id: str, subjects: dict) -> None:
    """What `seal_page` writes, inside the transaction it opened."""
    if (type(route) is str
            and route in _PUBLIC_DOOR_SEAL_ROUTES):
        _assert_bound_tenant(cur, tenant_id)
        norm_subjects = _normalize_subjects(subjects)
        subjects_json = json.dumps(
            norm_subjects,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
            allow_nan=False,
        )
        if (_has_pii_in_materialized(norm_subjects)
                or non_fictional_pii(subjects_json)):
            raise Refused(
                "the seal carries non-fictional person-data"
            )
        seal_key = _public_door_seal_allowed(
            cur,
            tenant_id=tenant_id,
            route=route,
            subjects_json=subjects_json,
        )
        if seal_key is None:
            return
        tenant_tok = _VERIFIED_TENANT_CHECK.set((cur, tenant_id))
        seal_tok = _STAGE_PUBLIC_DOOR_SEAL.set(
            (cur, tenant_id, seal_key)
        )
        try:
            seal(cur, route, tenant_id=tenant_id, seat=None,
                 subjects=norm_subjects)
        finally:
            _STAGE_PUBLIC_DOOR_SEAL.reset(seal_tok)
            _VERIFIED_TENANT_CHECK.reset(tenant_tok)
    else:
        seal(cur, route, tenant_id=tenant_id, seat=None,
             subjects=subjects)


#: Seconds a connection that has done its first work has to answer the next
#: question. A line can fall silent without closing, and then the operating
#: system waits for many minutes. Far above a healthy server's answer; under a
#: slower one it costs this wait, once, and the connect that was to be saved.
LENT_ANSWER_SECONDS = 1.0


@contextlib.contextmanager
def answers_in_time(conn):
    """In this block `conn` has `LENT_ANSWER_SECONDS` in all to answer; after
    that it is closed and the wait raises, as for a connection that has ended.
    Counted on our side: a limit in the database ends nothing when its answer
    never arrives. Only for what may be asked again on another connection."""
    end = time.monotonic() + LENT_ANSWER_SECONDS

    def wait(answer, **kw):
        def until_the_end():
            try:
                ready = next(answer)
                while time.monotonic() < end:
                    ready = answer.send((yield ready))
            except StopIteration as done:
                return done.value
            conn.close()
            raise OperationalError("a lent connection did not answer in time")
        return type(conn).wait(conn, until_the_end(), **kw)
    conn.wait = wait
    try:
        yield
    finally:
        del conn.wait


def _at_rest(conn) -> bool:
    """Whether `conn` can carry a page's seal: a real autocommit connection,
    alive as far as it knows, with no transaction open. In a caller's open
    transaction the seal would live and die with it."""
    return (isinstance(conn, Connection) and not conn.closed
            and conn.autocommit
            and conn.info.transaction_status is TransactionStatus.IDLE)


def seal_page(route: str, *, tenant_id: str, subjects: dict,
              conn=None) -> None:
    """A member page's seal, in its own transaction, FAIL-OPEN (D4): the page
    renders whatever happens here, and a failure is logged by exception
    class and route template only. Public-door routes are restrained per
    `(tenant_id, route, canonical_subjects)` in PostgreSQL (#1433).

    `conn` is the page's own connection, lent once the page is made and its
    read is over, with this campus already named on it. The seal opens a
    connection of its own when none is lent, when the lent one is not at rest
    (`_at_rest`), and when the lent one has ended or fallen silent and does
    not begin the seal's transaction (`answers_in_time`). Once that
    transaction has begun it may take its time, and a lost connection loses
    the seal, as it always did, and it is logged: a second try could write it
    twice, or make the page wait for the first one's lock."""
    try:
        try:
            tenant_id = _canonical_tenant_id(tenant_id)
        except Refused:
            raise ValueError("the access record requires its bound tenant") from None
        if _at_rest(conn):
            begun = False
            try:
                with contextlib.ExitStack() as seals:
                    with answers_in_time(conn):
                        seals.enter_context(conn.transaction())
                    begun = True
                    with conn.cursor() as cur:
                        _stage_page(cur, route, tenant_id=tenant_id,
                                    subjects=subjects)
                return
            except PgError:
                if begun:
                    raise
        with psycopg.connect(os.environ["SPINE_DATABASE_URL"],
                             autocommit=True) as own:
            with own.transaction():
                with own.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                                (tenant_id,))
                    _stage_page(cur, route, tenant_id=tenant_id,
                                subjects=subjects)
    except Exception as exc:  # noqa: BLE001 — the page is never withheld
        safe_route = (
            route if type(route) is str and route in ROUTES
            else "<unregistered-route>"
        )
        _log.warning("access seal failed (%s) on %s", type(exc).__name__,
                     safe_route)
