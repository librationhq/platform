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
import json
import logging
import math
import os
import re
from datetime import datetime, timezone
from uuid import UUID

import psycopg
from pydantic import BaseModel

from packages.spine.pii import non_fictional_pii
from packages.spine.tenancy import assert_session_tenant

MEMBER_VIEW = "access.member_view"
EXPORT = "access.export_generated"
AUDIENCE = "access.audience_viewed"
#: The keys each literal adds to the common payload (D8).
_EXTRA = {MEMBER_VIEW: frozenset(), EXPORT: frozenset({"tenant", "events",
                                                       "as_of"}),
          AUDIENCE: frozenset({"by", "approval_context"})}
_COMMON = frozenset({"scope", "route", "purpose", "seat", "subjects",
                     "count", "at"})
#: Response keys that name a subject, and the kind each one is filed under.
#: `member_ref` is deliberately excluded: restore-reach reads carry internal
#: `task_id` and `notice_id` UUIDs instead so schema-valid member refs
#: (`^[!-~]{1,64}$`, including 10-digit IDs, slashes, leading underscores, or
#: `555-01xx` tokens) are never sealed verbatim, omitted, or tripped by PII.
_KINDS = {"card_id": "card", "report_id": "report", "task_id": "task",
          "appeal_id": "appeal", "notice_id": "notice", "page_id": "page",
          "assignment_id": "assignment", "episode_id": "episode",
          "artifact_id": "artifact", "quarantine_id": "quarantine",
          "seal_ref": "record_request"}
#: An id: no space, no `@`, no `+`, so words and contacts are refused.
_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,127}")
#: A directory operator handle (`0092`'s `operators_handle_is_a_name` CHECK).
_HANDLE = re.compile(r"[!-~]{1,64}")

PERSON_DATA = "person_data"
OWN_RATIFIED_SEAL = "own_ratified_seal"
NO_PERSON_DATA = "no_person_data"

#: **EVERY ROUTE THE APP SERVES, CLASSIFIED (D5).** person_data:
#: (literal, scope, purpose). own_ratified_seal and no_person_data: the
#: reason, with the path:line of the evidence (the response model's fields or
#: the return expression). The census test derives the served set from the
#: resolved route table and refuses undeclared routes or stale entries.
#: The console build adds the two optional static registrations below.
_SEAL = {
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
    "POST /api/console/escalations/{task_id}/resolve": (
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
    "GET /r/{receipt}": (
        MEMBER_VIEW, "receipt_door", "the reporter reads her own status"),
    "POST /r/{receipt}": (
        MEMBER_VIEW, "receipt_door", "serve the reporter's status after a contest form submission"),
    "GET /ask/{token}": (
        MEMBER_VIEW, "ask_door", "the asker reads her record request's status"),
}
_OWN = {
    "GET /n/{token}": (
        "its first counted fetch seals the ratified `delivery.page_fetched` "
        "(api/app.py:1424-1470; Q-27/Q-28, fix_plan.md:18916-18922); a "
        "per-fetch seal on a shareable link would override that band"),
}
_C = "packages/spine/api/console_api.py"
_A = "packages/spine/api/app.py"
_S = "packages/spine/api/session.py"
_NONE = {
    "GET /openapi.json": "framework schema page; no store read",
    "GET /docs": "framework schema page; no store read",
    "GET /docs/oauth2-redirect": "framework schema page; no store read",
    "GET /redoc": "framework schema page; no store read",
    "GET /api/console/send-posture":
        f"SendPosture: switch state; thrown_by is a staff seat ({_C}:403)",
    "GET /api/console/health":
        f"ConsoleHealth: beat, breaker and spend facts ({_C}:558)",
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
}
# These registrations exist only when the application ships web/dist.
# The shell and its bundled assets are files from that build.
_CONSOLE_STATIC = {
    "MOUNT /assets": f"StaticFiles serves the built assets directory ({_A}:mount_console)",
    "GET /{spa_path:path}": f"FileResponse serves the built index.html ({_A}:mount_console)",
}

ROUTES = {**{k: PERSON_DATA for k in _SEAL},
          **{k: OWN_RATIFIED_SEAL for k in _OWN},
          **{k: NO_PERSON_DATA for k in _NONE},
          **{k: NO_PERSON_DATA for k in _CONSOLE_STATIC}}

_log = logging.getLogger(__name__)


class Refused(Exception):
    """A seal that would break D8 or the schema's card rule. Raised before
    anything is written; the message names the rule, never a value. Not a
    `ValueError`, so the export's flat-404 handler cannot swallow it."""


def subjects_of(served) -> dict[str, list[str]]:
    """The served objects' ids by kind, read from a response (a model, a
    dict or a list of them)."""
    found: dict[str, set[str]] = {}
    stack = [served]
    while stack:
        node = stack.pop()
        if isinstance(node, BaseModel):
            node = node.model_dump(mode="json")
        if isinstance(node, dict):
            for key, value in node.items():
                if key in _KINDS and isinstance(value, (str, UUID)):
                    ref = str(value)
                    if _ID.fullmatch(ref):
                        found.setdefault(_KINDS[key], set()).add(ref)
                elif isinstance(value, (BaseModel, dict, list, tuple)):
                    stack.append(value)
        elif isinstance(node, (list, tuple)):
            stack.extend(node)
    return {k: sorted(v) for k, v in sorted(found.items())}


_MAX_SCAN_DEPTH = 32
_MAX_SCAN_NODES = 50_000
_MAX_INT_BITS = 1024
_EXIT = object()
_UUID = re.compile(
    r"\A[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-"
    r"[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}\Z")


def _scan_for_pii(*roots) -> None:
    """Walk every decoded key and value in `roots` directly (never through
    `json.dumps`, whose default `ensure_ascii=True` turns non-ASCII
    punctuation and `\\x08`/`\\x0c` into hex-ending escapes that defeat
    `pii.PHONE`'s hex lookbehind). Uses exact built-in type checks and a
    push-time node budget so subclasses, cycles, wide/deep structures,
    non-finite floats, and oversized ints all fail closed with `Refused`."""
    queued = len(roots)
    if queued > _MAX_SCAN_NODES:
        raise Refused("the seal payload exceeds the scan node budget")
    stack: list[tuple[object, int]] = [(root, 0) for root in roots]
    active: set[int] = set()
    while stack:
        node, depth = stack.pop()
        if node is _EXIT:
            active.remove(depth)
            continue
        if node is None or type(node) is bool:
            continue
        if type(node) is str:
            if non_fictional_pii(node):
                raise Refused("the seal carries non-fictional person-data")
            continue
        if type(node) is int:
            if node.bit_length() > _MAX_INT_BITS:
                raise Refused("the seal payload carries an oversized integer")
            try:
                text = str(node)
            except ValueError:
                raise Refused(
                    "the seal payload carries an oversized integer") from None
            if non_fictional_pii(text):
                raise Refused("the seal carries non-fictional person-data")
            continue
        if type(node) is float:
            if not math.isfinite(node):
                raise Refused("the seal payload carries a non-finite float")
            if non_fictional_pii(str(node)):
                raise Refused("the seal carries non-fictional person-data")
            continue
        if type(node) is dict:
            if depth >= _MAX_SCAN_DEPTH:
                raise Refused(
                    "the seal payload exceeds the maximum nesting depth")
            oid = id(node)
            if oid in active:
                raise Refused("the seal payload contains a cycle")
            queued += 2 * len(node)
            if queued > _MAX_SCAN_NODES:
                raise Refused("the seal payload exceeds the scan node budget")
            active.add(oid)
            stack.append((_EXIT, oid))
            next_depth = depth + 1
            for key, value in node.items():
                if not (key is None or type(key) in (str, int, float, bool)):
                    raise Refused(
                        "the seal payload carries an unsupported key type")
                stack.append((value, next_depth))
                stack.append((key, next_depth))
            continue
        if type(node) is list or type(node) is tuple:
            if depth >= _MAX_SCAN_DEPTH:
                raise Refused(
                    "the seal payload exceeds the maximum nesting depth")
            oid = id(node)
            if oid in active:
                raise Refused("the seal payload contains a cycle")
            queued += len(node)
            if queued > _MAX_SCAN_NODES:
                raise Refused("the seal payload exceeds the scan node budget")
            active.add(oid)
            stack.append((_EXIT, oid))
            next_depth = depth + 1
            for item in node:
                stack.append((item, next_depth))
            continue
        raise Refused("the seal payload carries an unsupported value type")


def _canonical_uuid(
    value,
    message: str = "witnessed seat belongs to another tenant",
) -> str:
    """Validate `value` as an exact built-in `str` in strict 8-4-4-4-12
    ASCII hex UUID form and return its canonical lowercase spelling."""
    if type(value) is not str or _UUID.fullmatch(value) is None:
        raise Refused(message)
    return value.lower()


def stage(cur, *, tenant_id: str, literal: str, card_id: str | None,
          payload: dict, actor: dict) -> None:
    """Validate, then stage exactly one access row on `cur` (the house form,
    `appeal.py::_stage`)."""
    if type(literal) is not str or literal not in _EXTRA:
        raise Refused("not a registered access literal this writer seals")
    if (card_id is None) != (literal == MEMBER_VIEW):
        raise Refused("only access.member_view is card-free, and it always is")
    if card_id is not None and type(card_id) is not str:
        raise Refused("only access.member_view is card-free, and it always is")
    if type(tenant_id) is not str:
        raise Refused("the access record requires its bound tenant")
    if type(payload) is not dict or type(actor) is not dict:
        raise Refused("an access seal requires dict payload and actor")
    if (any(type(k) is not str for k in payload)
            or any(type(k) is not str for k in actor)):
        raise Refused("the seal payload carries an unsupported key type")
    if type(payload.get("scope")) is not str or not payload["scope"]:
        raise Refused("an access seal names its scope")
    if set(payload) != _COMMON | _EXTRA[literal]:
        raise Refused("the payload keys are not the access seal's keys")
    seat = payload["seat"]
    if seat is not None and not (type(seat) is str
                                 and _HANDLE.fullmatch(seat)):
        raise Refused("an access seal seat must be a valid operator handle")
    subjects = payload["subjects"]
    if (type(subjects) is not dict
            or any(type(k) is not str for k in subjects)
            or not set(subjects) <= set(_KINDS.values())):
        raise Refused("subjects are ids filed by a known kind")
    for ids in subjects.values():
        if type(ids) is not list and type(ids) is not tuple:
            raise Refused("subjects are ids filed by a known kind")
        for value in ids:
            if not (type(value) is str and _ID.fullmatch(value)):
                raise Refused("a subject is not id-shaped")
    # 0092 admits any ^[!-~]{1,64}$ operator handle (including numeric campus
    # seat IDs such as 10-digit runs starting 2-9 that false-positive against
    # pii.PHONE). Scan all non-seat fields and any mismatched actor ref in
    # full, while still refusing real emails in the seat handle itself.
    non_seat_payload = {k: v for k, v in payload.items() if k != "seat"}
    non_seat_actor = (
        {k: v for k, v in actor.items() if k != "ref"}
        if (type(seat) is str
            and type(actor.get("type")) is str
            and actor.get("type") == "human"
            and type(actor.get("ref")) is str
            and actor.get("ref") == seat)
        else actor)
    _scan_for_pii(non_seat_payload, non_seat_actor)
    if type(seat) is str and "email" in non_fictional_pii(seat):
        raise Refused("the seal carries non-fictional person-data")
    body = json.dumps({**payload, "_actor": actor}, allow_nan=False)
    try:
        assert_session_tenant(cur, tenant_id)
    except ValueError:
        raise Refused("the access record requires its bound tenant") from None
    cur.execute(
        "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
        "payload) VALUES (%s, %s, %s, %s)",
        (tenant_id, card_id, literal, body))


def seal(cur, route: str, *, tenant_id: str, seat, served=None,
         subjects: dict | None = None, card_id: str | None = None,
         extra: dict | None = None) -> None:
    """Stage `route`'s one access row. `seat` is the `WitnessedOperator`
    from `require_operator`, or None where no person is proven (D7).
    `subjects` adds ids the response does not itself carry."""
    if type(route) is not str or ROUTES.get(route) != PERSON_DATA:
        raise Refused("that route is not classified as a person-data read")
    literal, scope, purpose = _SEAL[route]
    canonical_tenant = _canonical_uuid(
        tenant_id, "the access record requires its bound tenant")
    if seat is not None:
        seat_tenant = getattr(seat, "tenant_id", None)
        if _canonical_uuid(seat_tenant) != canonical_tenant:
            raise Refused("witnessed seat belongs to another tenant")
        handle = getattr(seat, "handle", None)
        if literal == EXPORT and (type(handle) is not str or not handle):
            raise Refused("an export seal requires the witnessed seat")
        if type(handle) is not str:
            raise Refused(
                "an access seal seat must be a valid operator handle")
    else:
        handle = None
        if literal == EXPORT:
            raise Refused("an export seal requires the witnessed seat")
    if extra is not None:
        if (type(extra) is not dict
                or any(type(k) is not str for k in extra)
                or (set(extra) & _COMMON)):
            raise Refused("extra keys may not override common seal fields")
        extra_copy = dict(extra)
        if "tenant" in extra_copy:
            if _canonical_uuid(
                    extra_copy["tenant"],
                    "export seal tenant does not match bound tenant"
            ) != canonical_tenant:
                raise Refused(
                    "export seal tenant does not match bound tenant")
            extra_copy["tenant"] = canonical_tenant
    else:
        extra_copy = {}
    found = subjects_of(served)
    if subjects is not None:
        if (type(subjects) is not dict
                or any(type(k) is not str for k in subjects)):
            raise Refused("subjects are ids filed by a known kind")
        for kind, ids in subjects.items():
            if type(ids) not in (list, tuple, set):
                raise Refused("subjects are ids filed by a known kind")
            if any(type(v) is not str for v in ids):
                raise Refused("a subject is not id-shaped")
            found[kind] = sorted(set(found.get(kind, ())) | set(ids))
    actor = ({"type": "human", "ref": handle} if handle is not None
             else {"type": "system_job", "ref": scope})
    stage(cur, tenant_id=canonical_tenant, literal=literal, card_id=card_id,
          actor=actor, payload={
              "scope": scope, "route": route, "purpose": purpose,
              "seat": handle, "subjects": found,
              "count": sum(len(ids) for ids in found.values()),
              "at": datetime.now(timezone.utc).isoformat(),
              **extra_copy})


def seal_page(route: str, *, tenant_id: str, subjects: dict) -> None:
    """A member page's seal, on its own connection, FAIL-OPEN (D4): the page
    renders whatever happens here, and a failure is logged by exception
    class and route template only."""
    try:
        with psycopg.connect(os.environ["SPINE_DATABASE_URL"],
                             autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (tenant_id,))
                seal(cur, route, tenant_id=tenant_id, seat=None,
                     subjects=subjects)
    except Exception as exc:  # noqa: BLE001 — the page is never withheld
        _log.warning("access seal failed (%s) on %s", type(exc).__name__,
                     route)
