# The typed API edge (D-081.1: FastAPI — the pydantic models ARE the
# boundary; OpenAPI/JSON-Schema emission feeds the D-003 generated-TS seam).
# ONE runtime: this app will also serve the Vite surface's static assets
# (D-008) when the surface pass lands its build output.
#
# §5.0's laws at this edge, pass-2 scope: the typed Report enters whole;
# the tripwire verdict RETURNS to the surface so the deflection can render
# (redirect is a state, not an exit — understanding continues);
# `redirect.deflection_sealed` is staged only when the surface CONFIRMS the
# deflection rendered (a seal for an unshown surface would be a false
# event). Auth is Phase-1 local (no SSO — §6 non-goals); the member
# identity ref arrives from the local session layer when it lands — until
# then the API accepts a SELF-ASSERTED reporter_ref and records the tier
# it can actually witness — `unverified` — because §5.0's "a tier is
# provenance, never a verdict" requires that provenance to be TRUE.
import json
import logging
import os
import pathlib
import re
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Literal
from urllib.parse import parse_qs

import psycopg
from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import (BaseModel, ConfigDict, Field, ValidationError,
                      field_validator, model_validator)
from starlette.concurrency import run_in_threadpool

from packages.spine import appeal, ride_back
from packages.spine.api import receipt_door, report_surface, session
from packages.spine.console.queue import (
    DEFAULT_QUEUE_LIMIT, MAX_QUEUE_CURSOR_LENGTH, MAX_QUEUE_LIMIT,
    EvidenceRow, QueueCard, QueuePage, decode_queue_cursor,
    read_evidence, read_queue, read_queue_card, validate_queue_card_id,
    validate_queue_limit)
from packages.spine.intake.damper import submit_report
from packages.spine.intake.tripwire import tripwire_hit
from packages.spine.intake import queue_receipts
from packages.spine.notify.dispatch import EpochStale
from packages.spine.notify.send import (read_email_stop_token, record_dlr,
                                        record_endpoint_suppression,
                                        stop_email_by_link)
from packages.spine.reasons import has_visible_character
from packages.spine.tenancy import assert_session_tenant
from packages.spine.understand.health_store import (
    DbProviderHealth, health_provider)

from packages.spine.triage.command_runtime import api_lifespan

app = FastAPI(title="Libration spine", version="0.1.0", lifespan=api_lifespan)


class Refusal(BaseModel):
    """A fixed refusal's whole body: one sentence, no piece of the input."""
    detail: str


@app.exception_handler(RequestValidationError)
async def validation_refused(request: Request, exc: RequestValidationError):
    """Every validation refusal, on every route, gives back nothing the caller
    sent (U2f). FastAPI's default echoed `input` and `ctx` on every route
    (door 4449 A4), and an input UTF-8 cannot encode made that echo a 500
    (door 4455 A5).

    U2b's and U2e's routes keep their fixed sentences. They are matched by
    the routed endpoint, not the raw path, which a root_path or a mount
    prefixes (doors 4447 A6, 4455 A1).

    Every other route keeps FastAPI's list, because readers need its shape:
    the console's `post()` helpers read a list `detail` as "no sentence",
    the OpenAPI document declares the list, and `test_console_dispatch`
    reads one of our validators' sentences out of it. Every field is still
    ours: `type` is a constant error name, `loc` keeps only its source
    (the rest can be a key the caller chose), and `msg` is our own
    validator's sentence or a fixed one (a pydantic message can quote the
    input; `uuid_parsing` names the character it failed on).
    """
    endpoint = request.scope.get("endpoint")
    if endpoint in command_endpoints:
        return JSONResponse(status_code=422, content={"detail":"Invalid command input."},
                            headers={"Cache-Control":"no-store","Referrer-Policy":"no-referrer"})
    if endpoint in (create_report, fictional_report):
        return JSONResponse(status_code=422, content={"detail": "Invalid report input."},
                            headers={"Cache-Control": "no-store"} if endpoint is fictional_report else None)
    if endpoint is sms_inbound:
        # U2e (door 4447 advisory 7): a 400 — the fault is in the caller's
        # input, and a 5xx would say it was ours.
        return JSONResponse(status_code=400, content={"detail": "Invalid inbound message."})
    return JSONResponse(status_code=422, content={"detail": [
        {"type": e["type"], "loc": e["loc"][:1],
         "msg": e["msg"] if e["type"] == "value_error" else "Invalid input."}
        for e in exc.errors()]})


def _openapi() -> dict:
    """The SMS webhook declares its 400 on its decorator, but FastAPI still
    generates a 422 for a route with a body unless the route declares one,
    and this route never answers 422 (doors 4447 A5, 4455 A4)."""
    doc = FastAPI.openapi(app)
    doc["paths"]["/webhooks/sms/inbound"]["post"]["responses"].pop("422", None)
    return doc


app.openapi = _openapi

# PILOT ARC A — the operator console's read edge lives in its OWN module, so
# every console route from here on costs this shared file nothing. Imported
# late (after `app`) purely for readability; `console_api` does not import
# this module, so there is no cycle either way.
from packages.spine.api.console_api import router as console_router  # noqa: E402

app.include_router(console_router)
from packages.spine.api.console_commands import (  # noqa: E402
    router as command_router, ENDPOINTS as command_endpoints,
    PATHS as command_paths)
app.include_router(command_router)
from packages.spine.api.holds_commands import router as holds_command_router, PATHS as holds_command_paths, error as holds_command_error
app.include_router(holds_command_router)


@app.middleware("http")
async def command_response_headers(request, call_next):
    if request.url.path in command_paths or request.url.path in holds_command_paths:
        try:
            response = await call_next(request)
        except Exception:
            if request.url.path in holds_command_paths:return holds_command_error(503)
            return JSONResponse(status_code=503,content={"detail":"Command outcome unavailable. Recover before deciding again."},
                                headers={"Cache-Control":"no-store","Referrer-Policy":"no-referrer"})
    else:
        response = await call_next(request)
    if request.url.path in command_paths or request.url.path in holds_command_paths:
        if request.url.path in holds_command_paths and response.status_code in (401,422):
            return holds_command_error(response.status_code)
        response.headers["Cache-Control"] = "no-store"
        response.headers["Referrer-Policy"] = "no-referrer"
    return response


# THE HUMAN'S SEAT — the operator session seam + the acting-plane guard, in its
# OWN module for the same reason the console read edge is: this shared file
# stays one include line per arc, not one hunk per route. `session` does not
# import this module, so no cycle. It gates the ACTING plane only (its guard,
# `require_operator`); every READ above stays the declared T0 posture.
from packages.spine.api.session import router as session_router  # noqa: E402

app.include_router(session_router)

# This route IS the member web channel — the channel is the server's own
# fact, never the client's claim.
MEMBER_WEB_CHANNEL = "member_web"


def _server_provenance() -> dict[str, str]:
    """§5.0's provenance{source, chain, time} — the server's own facts.

    `source` is this route, `chain` is direct (the member typed it here;
    a relay channel's adapter records its own chain server-side), and
    `time` is the received moment. None of it is the client's to assert.
    """
    return {"source": MEMBER_WEB_CHANNEL, "chain": "direct",
            "time": datetime.now(timezone.utc).isoformat()}


def _witnessed_tier() -> str:
    """The tier the SERVER can witness for this reporter.

    Phase-1 local: no session layer exists yet (§6's non-goals put SSO
    in Phase 2), so the honest answer is `unverified` — the reporter_ref
    is a self-asserted contact and the tier says exactly that. §5.0:
    "unverified reports still enter, as low-reliability signals." When
    the local session layer lands, an authenticated session raises this
    to `authenticated_member` and the caller≡reporter binding docket
    closes with it.
    """
    return "unverified"


def _dsn() -> str:
    return os.environ["SPINE_DATABASE_URL"]


@contextmanager
def _conn():
    conn = psycopg.connect(_dsn(), autocommit=True)
    try:
        yield conn
    finally:
        conn.close()


def _safety_line_elevated() -> bool:
    """§5.1a(iv): whether the standing 911 line is to be ELEVATED — true
    under an OPEN provider breaker, because a degraded understanding
    pipeline cannot be trusted to triage, so every reporter should see the
    crisis line prominently even if the tripwire missed their phrasing.
    The SMS webhook acts on it: when it is true, the reply text
    `sms_inbound` returns leads with the emergency redirect (returned, not
    sent: nothing in this repo can reach a phone yet, `notify/sms.py`).
    Current-state correction, 2026-09-28 (G-A14-f): ReportPage now reads
    the posture route on mount and keeps guidance prominent unless that
    read explicitly returns false. The earlier "not built" description
    applied before this change. It does not consume the report response's
    `safety_line_elevated` field. Read from the DURABLE breaker
    (piece 1) — a GLOBAL table this owner connection may read directly, no
    tenant scope.

    **FAIL TOWARD OPEN (the piece-1 door's rule):** ANY error reading the
    breaker ELEVATES. A person in crisis must never miss the crisis line on
    OUR uncertainty; a spurious interstitial costs a moment, a missed one can
    cost a life. `is_open` itself fails loud (piece 1), so this catches that
    and turns it into the safe answer, never a silent "closed".
    """
    try:
        # The key is stated, not defaulted: reader and writer share the ONE
        # symbol (the piece-2 door's P1 — drift kills the signal silently),
        # and since D-094 the symbol is a CALL — `health_provider(conn)`,
        # the ROUTED provider, the same key `worker.durable_health` writes
        # under. The route read rides this one short connection; the breaker
        # keeps its own factory (each op wants its own transaction).
        with _conn() as conn:
            return DbProviderHealth(
                lambda: psycopg.connect(_dsn(), autocommit=True),
                provider=health_provider(conn)).is_open
    except Exception:  # noqa: BLE001 — uncertainty elevates, never hides
        return True


class AppealIn(BaseModel):
    """An appeal through the report door (ruling 252): ANCHORED by ~~the
    `report_id` her receipt gave her~~ her receipt — MB-1's, the one
    capability her report has, which names the report and proves it (round
    5b; the founder's batch, the addendum to item 38) — or UN-ANCHORED —
    canon's standing question, `uncovered_claim{description, where, when}`
    — naming nothing, the description being the report body's
    `content_text`."""

    model_config = ConfigDict(extra="forbid")
    # door 5011's B1: the anchor is PROVED, never a self-asserted ref. Any
    # string here: one this campus's key did not sign is refused with the
    # receipt door's own bytes, never by its shape (`receipt_door.read`).
    receipt: str | None = Field(default=None, max_length=512)
    where: str | None = Field(default=None, min_length=1, max_length=500)
    when: str | None = Field(default=None, min_length=1, max_length=200)

    @field_validator('receipt', 'where', 'when')
    @classmethod
    def storable_text(cls, value: str | None) -> str | None:
        return session.storable_text(value)

    @model_validator(mode="after")
    def one_kind(self):
        if self.receipt is not None and (self.where or self.when):
            raise ValueError("an anchored appeal names its report only")
        return self


class ReportIn(BaseModel):
    """The member web channel's body — the TRUST BOUNDARY.

    `source_channel` and `verification_tier` are NOT accepted from the
    client and a body that asserts either is refused outright: the route
    IS the channel, and the tier is only what the server can witness.
    The slice-close redundancy pass proved the old shape let an
    anonymous caller seal `tier: operator` into the INSERT-only chain —
    §5.0's "a tier is provenance, never a verdict" requires the
    provenance to be TRUE.
    """

    model_config = ConfigDict(extra="forbid")
    # A self-asserted contact so a named human can reach back. Its
    # trustworthiness is stated by the tier, never assumed. Bounded
    # (door F3): an unbounded ref sealed 200KB straight past the
    # content cap.
    reporter_ref: str | None = Field(default=None, max_length=320)
    content_text: str = Field(min_length=1, max_length=20_000)
    occurred_at: datetime | None = None
    # NOTE: `provenance` is deliberately ABSENT — door F2. Cure 1 stopped
    # the client asserting tier and channel; provenance{source, chain}
    # was the same class one field over, and it was being SEALED. What
    # this channel's provenance is, the server knows and the client does
    # not get to claim.

    # ruling 252: the same door says "this is wrong" (`appeal.py`).
    appeal: AppealIn | None = None

    @field_validator('content_text', 'reporter_ref')
    @classmethod
    def storable_text(cls, value: str | None) -> str | None:
        # The rule itself moved to `session.storable_text` (U2g), where the
        # sign-in and console models can reach it too.
        return session.storable_text(value)

    @model_validator(mode="after")
    def an_appeal_carries_who_asks(self):
        # canon: an appeal carries identity, which a report need not.
        # ANCHORED, the identity is the receipt's holder, proved by ~~its
        # token~~ the receipt itself, so a body that also names someone is
        # refused by its shape before any read (door 5011's B1); UN-ANCHORED,
        # it is the one this door has (`appeal.py`'s first ceiling).
        if self.appeal is None:
            return self
        if self.appeal.receipt is not None:
            if self.reporter_ref is not None:
                raise ValueError("an anchored appeal names nobody")
        elif not has_visible_character(self.reporter_ref):
            raise ValueError("an appeal carries the identity that asks it")
        return self


SMS_CHANNEL = "member_sms"

#: §5.1a(i): every intake surface renders a standing 911/campus-safety
#: line, ALWAYS, before any classification. The SMS reply IS this
#: surface's screen, so the line rides every reply this webhook returns.
SMS_SAFETY_LINE = ("If this is an emergency, call 911 or campus safety "
                   "now.")

#: §5.1a(ii)'s redirect, leading the reply when the tripwire fires — the
#: SMS cannot render an interstitial, so the reply's FIRST words are it.
SMS_EMERGENCY_REDIRECT = (
    "If this is an emergency, call 911 or campus safety now — do not "
    "wait for this channel. Your report was still received.")

#: The anti-oracle STOP confirmation: ONE text whether the number matched
#: a member or not. A confirmation that varies is a member-directory
#: lookup for anyone holding a phone.
#: The safety line LEADS every reply — a person who texts HELP in
#: distress must not read the crisis line after a consent menu. And the
#: consent replies are CONDITIONAL: "if this number is registered" is
#: true whether or not the number matched a member, so it neither lies
#: about a state change that did not happen (an unnormalized number
#: writes nothing) nor becomes a directory oracle. The emergency carve-out
#: is disclosed, because a person who opts out of texts should know the
#: evacuation alert can still reach them.
SMS_STOP_REPLY = (SMS_SAFETY_LINE + " If this number is registered for "
                  "campus notices, it is now opted out of routine texts; "
                  "reply START to opt back in. Emergency alerts may still "
                  "be sent.")
SMS_START_REPLY = (SMS_SAFETY_LINE + " If this number is registered for "
                   "campus notices, it is now opted in; reply STOP to opt "
                   "out of routine texts.")
SMS_HELP_REPLY = (SMS_SAFETY_LINE + " Campus notices: reply STOP to opt "
                  "out, START to opt in. To report a campus issue, "
                  "describe it in a message.")
#: §5.1a's affirmative control, SMS-native: canon requires every intake
#: surface carry an always-present route to the safety-desk handoff
#: "regardless of keywords or model state" (SEC-4: keyword lists are
#: evadable). An SMS cannot render a persistent button, so a reserved
#: word is its equivalent — and it ALSO enters intake (below), because a
#: person naming an emergency is a report, not only a redirect.
SMS_EMERGENCY_KEYWORDS = ("EMERGENCY", "911", "URGENT", "SOS")


class SmsInboundIn(BaseModel):
    """The inbound webhook's body — fake-Twilio shape (From/Body), typed.

    **UNAUTHENTICATED IN THE SANDBOX, AND SAID PLAINLY:** the real
    endpoint validates Twilio's request signature at the wire gate (the
    founder's creds); until then anything that can reach this port can
    claim any From number. That is why the STOP reply is an anti-oracle,
    why a match never raises the TIER, and why nothing here sends — the
    reply is RETURNED text the outbound seam carries later.
    """

    model_config = ConfigDict(extra="forbid")
    from_number: str = Field(min_length=5, max_length=32)
    body: str = Field(min_length=1, max_length=20_000)

    @field_validator('from_number', 'body')
    @classmethod
    def storable_text(cls, value: str) -> str:
        # U2b's text rule, one source: a NUL or a lone surrogate is refused
        # here, before `_conn()` opens, whatever bounds the fields carry.
        return ReportIn.storable_text(value)


class SmsInboundOut(BaseModel):
    reply: str
    disposition: Literal["admitted", "queued", "consent", "help"]
    emergency_redirect: bool = False


#: The ESP's OWN event vocabulary → the ratified word `record_dlr` takes.
#: SES names these in `eventType`; the translation lives HERE for the same
#: reason `SmsInboundIn` carries Twilio's `From`/`Body` — the PROVIDER's
#: shape is the route's business, and the library speaks the record's
#: vocabulary only. `Complaint` is carried through as its OWN word and is
#: never folded into `bounce`: since founder ruling 7 (2026-08-11) it
#: suppresses the endpoint and fails the row, and the two facts are
#: different things about a person — mapping one onto the other here
#: would erase which one happened before the record ever saw it.
ESP_EVENTS = {"delivery": "delivered", "bounce": "failed",
              "complaint": "complaint"}


class EmailEventIn(BaseModel):
    """An ESP delivery-event callback — SES-shaped, typed, minimal.

    **UNAUTHENTICATED IN THE SANDBOX, AND SAID PLAINLY** (the sibling
    SMS webhook's own honesty): anything that can reach this port can
    claim any provider ref. SES signs its SNS envelopes and the real
    endpoint verifies that signature — deferred to WIRE_GATE_CHECKLIST
    **2c** (the SES domain + sending identity, whose "MY MOVE" line
    already names this webhook), on the same footing as **2b**'s Twilio
    signature validation for the inbound SMS door. That is why the
    response below is an anti-oracle, why a repeat changes nothing, and
    why the worst a spoofer can do is move a row it already knows the
    ref of ALONG A LAWFUL EDGE — never invent one, never delete one,
    never learn one it did not already have.

    **THE FULL SNS ENVELOPE IS NOT PARSED HERE, AND THAT IS NOT
    PRETENDING.** SES posts a nested JSON document (a Message string
    inside an SNS wrapper); unpacking it belongs with the real adapter at
    the gate. This is the two facts the record needs — WHICH send, and
    WHAT the provider said — with `extra="forbid"` so a bigger body is
    refused rather than half-read.
    """

    model_config = ConfigDict(extra="forbid")
    provider_ref: str = Field(min_length=1, max_length=256)
    event: str = Field(min_length=1, max_length=64)

    @field_validator('provider_ref', 'event')
    @classmethod
    def storable_text(cls, value: str) -> str:
        # U2b's text rule, one source (U2f): a NUL in `provider_ref` opened a
        # connection and answered 500 (psycopg refuses a NUL), and one in
        # `event` came back quoted in the unknown-word refusal below.
        return ReportIn.storable_text(value)


class EmailEventOut(BaseModel):
    #: ONE value, and the type says so: this endpoint's answer may not
    #: vary with whether the ref was known, because a varying answer is a
    #: directory of every send we have ever made, readable by anyone who
    #: can POST. The record's own refusals are LOUD — in the log and in
    #: `record_dlr`'s raised sentence — just never to the caller.
    disposition: Literal["accepted"]


class ReportOut(BaseModel):
    # "queued" is the honest word when §5.0's damper defers intake under
    # flood: the submission is ON THE RECORD and will land, but it is
    # NOT yet a card — and the surface must not tell the member it is.
    disposition: Literal["admitted", "queued", "appealed"]
    card_id: str | None = None
    report_id: str | None = None
    # ruling 252: an appeal's own id (the receipt of an un-anchored one) and
    # the words her receipt now shows, under the DRAFT mark.
    appeal_id: str | None = None
    words: str | None = None
    # the DRAFT mark rides the appeal's words on the reply too (door 5011's
    # A2), as it does on the read
    mark: str | None = None
    # The surface renders the §5.8 deflection on true; the seal is staged
    # at that render, not here.
    emergency_redirect: bool
    # §5.1a(iii): the provider breaker was open (or unreadable) at submit,
    # re-stated so a surface could keep the 911 line ELEVATED even if the
    # form loaded before the outage. The web surface does not read it:
    # `web/src/ReportPage.tsx`'s `Result` type omits the field (G-A14-f
    # owes the elevation, through the posture route).
    safety_line_elevated: bool = False
    # Her key to that one report's status (ruling 144; `receipt_door`),
    # minted only on a fictional campus; queued submissions use a separate
    # queue domain under R160. None when no receipt could be minted.
    # On an opened un-anchored appeal's reply: that appeal's own receipt
    # (ruling 252; the appeals' round 5b).
    receipt: str | None = None


class DeflectionSealOut(BaseModel):
    sealed: bool
    already_sealed: bool = False


class SafetyPostureOut(BaseModel):
    # True → a surface reading this is to elevate the standing 911 line to
    # a prominent interstitial (§5.1a(iii)); none reads it yet (the route's
    # own docstring; G-A14-f). Independent of a report's own emergency
    # phrasing: this is the whole understanding pipeline degraded, not one
    # message.
    elevate_safety_line: bool


@app.post("/api/reports/{report_id}/deflection-rendered",
          response_model=DeflectionSealOut)
def deflection_rendered(report_id: uuid.UUID) -> DeflectionSealOut:
    """The surface confirms the §5.8 deflection RENDERED to the reporter —
    only then does `redirect.deflection_sealed` stage (a seal for an
    unshown surface would be a false event). One seal per card, held
    UNDER CONTENTION: the card row is locked FOR UPDATE for the
    check-then-insert (the leg-3 door reproduced the unlocked race and
    its duplicate landing in the INSERT-only chain). Refused 409 when
    the card carries no live deflection. Only reports created by member_web
    intake are compatible with this incumbent callback. Source compatibility
    does not authenticate its caller or prove that a person viewed guidance."""
    from fastapi import HTTPException
    tenant_id = os.environ["SPINE_TENANT_ID"]
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant_id,))
        return _record_web_deflection(conn, tenant_id, report_id)


def _record_web_deflection(conn, tenant_id, report_id, *, preserve_human_attempt=False):
    """Shared incumbent transaction; caller has established the tenant.

    Receipt continuation additionally refuses a machine predecessor after a
    human attempt. Existing report-id and server-contest semantics are kept.
    """
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute(
                "SELECT r.card_id, c.overlay, r.source_channel "
                "FROM spine.reports r "
                "JOIN spine.cards c ON c.tenant_id = r.tenant_id "
                "AND c.card_id = r.card_id "
                "WHERE r.tenant_id = %s AND r.report_id = %s "
                "FOR UPDATE OF c",
                (tenant_id, report_id))
            row = cur.fetchone()
            if row is None:
                raise HTTPException(404, "unknown report")
            card_id, overlay, source_channel = row
            if source_channel != MEMBER_WEB_CHANNEL:
                raise HTTPException(
                    409, "This endpoint cannot confirm a web deflection "
                         "for this report.")
            # `contact_attempted` is STILL the live §5.8 hold (M5a,
            # ruling ④): a re-confirmed render after the advance
            # below must answer already_sealed, never a false 409 —
            # the deflection genuinely rendered, twice.
            if overlay not in ("engaged", "contact_attempted"):
                raise HTTPException(
                    409, "no live deflection on this card — sealing "
                         "it would be a false event")
            import json
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s "
                "AND literal = 'redirect.deflection_sealed'",
                (tenant_id, card_id))
            already = cur.fetchone()[0] > 0
            if preserve_human_attempt and overlay == "contact_attempted" and not already:
                # A human/other-source attempt owns this state. A late
                # browser must not manufacture its machine predecessor.
                raise HTTPException(409, "no compatible web render")
            if not already:
                cur.execute(
                    "INSERT INTO spine.event_staging (tenant_id, "
                    "card_id, literal, payload) VALUES "
                    "(%s, %s, 'redirect.deflection_sealed', %s)",
                    (tenant_id, card_id, json.dumps({
                        "surface": "member_web",
                        "report_ref": str(report_id),
                        "_actor": {"type": "system_job",
                                   "ref": "member_web_surface"}})))
            # ── RULING ④'s MACHINE HALF (M5a): the confirmed render
            # IS the contact attempt — the surface genuinely showed
            # the person the 911 guidance, and the machine records
            # exactly what it did, nothing more. The CAS is the
            # dedup (engaged → contact_attempted fires exactly once
            # per engagement; seal and advance commit in ONE
            # transaction, so no crash can split them — the window
            # the already-sealed path actually heals is the DEPLOY
            # boundary: a card sealed before M5a sits at `engaged`
            # and advances the next time the surface re-confirms;
            # there is no backfill, said plainly). The card stays
            # under a LIVE hold either way — only a named human's
            # handoff-confirmed (triage/release.py) releases it.
            #
            # NARROWED FROM §5.8's OWN SRC, disclosed (the M5a
            # door's #5): the statespec's contact_attempted text
            # says "retrying on the seeded cadence/ladder — the
            # wait is a named floor-4 clock member." M5a ships ONE
            # attempt (ruling ④'s "Auto-attempt" re-scopes the
            # count) and NO floor-4 clock for a card parked at
            # contact_attempted — the retry cadence and the clock
            # member are OWED, docketed in the M5a banner. And the
            # per-card deflection_sealed dedup above would deny a
            # SECOND engagement its own seal if a reengage performer
            # ever lands (REFINEMENT maps overlay_reengage →
            # redirect.deflection_sealed; "each engagement seals its
            # own deflection") — no such performer exists today;
            # that day, this dedup must become per-engagement.
            cur.execute(
                "UPDATE spine.cards SET overlay = 'contact_attempted' "
                "WHERE tenant_id = %s AND card_id = %s "
                "AND overlay = 'engaged'",
                (tenant_id, card_id))
            if cur.rowcount == 1:
                cur.execute(
                    "INSERT INTO spine.event_staging (tenant_id, "
                    "card_id, literal, payload) VALUES "
                    "(%s, %s, 'redirect.contact_attempted', %s)",
                    (tenant_id, card_id, json.dumps({
                        "surface": "member_web",
                        "report_ref": str(report_id),
                        "_actor": {"type": "system_job",
                                   "ref": "member_web_surface"}})))
            if already:
                return DeflectionSealOut(sealed=True,
                                         already_sealed=True)
    return DeflectionSealOut(sealed=True)


def _queue_receipt(conn, tenant_id: str, overflow_id: str) -> str | None:
    # Called only after the producer returned its committed queued outcome.
    # Scope proof and minting are optional; failure of either withholds the
    # capability without changing that known outcome into a failed submission.
    try:
        fictional = conn.execute('SELECT synthetic FROM spine.tenants WHERE tenant_id=%s',
                                 (tenant_id,)).fetchone()
        if fictional is None or not fictional[0]:
            return None
        return receipt_door.token(tenant_id, overflow_id, receipt_door.QUEUE_DOMAIN)
    except Exception:  # No producer, admission or COMMIT operation is inside this catch.
        logging.getLogger(__name__).warning('queue receipt unavailable')
        return None


def _queue_read(tenant_id: str, overflow_id: str) -> HTMLResponse:
    try:
        with _conn() as conn:
            conn.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant_id,))
            state = queue_receipts.lookup(conn, tenant_id=tenant_id, overflow_id=overflow_id)
            said = None
            if state is not None and not state.queued and state.report_id is None:
                said = receipt_door.appeal_said(conn, tenant_id, state.appeal_id)
    except psycopg.Error as exc:
        logging.getLogger(__name__).warning('queue receipt: read failed (%s)', type(exc).__name__)
        return HTMLResponse(receipt_door.unavailable_page(), status_code=503, headers=dict(_PAGE_HEADERS))
    if state is None:
        return HTMLResponse(receipt_door.refused_page(), status_code=404, headers=dict(_PAGE_HEADERS))
    if state.queued:
        return HTMLResponse(receipt_door.render_queued(state.emergency), headers=dict(_PAGE_HEADERS))
    if state.report_id is None:
        if said is None:
            return HTMLResponse(receipt_door.refused_page(), status_code=404, headers=dict(_PAGE_HEADERS))
        # Keep the queue capability's continuation on a new unanchored appeal.
        # Its incumbent appeal-only page has no guidance acknowledgement path.
        return HTMLResponse(receipt_door.render_queued(state.emergency, said=said),
                            headers=dict(_PAGE_HEADERS))
    # The saved queue URL continues to work. The destination grants only the
    # report originally submitted/proved, or this newly opened appeal.
    try:
        target = receipt_door.token(tenant_id, state.report_id)
    except Exception:
        logging.getLogger(__name__).warning('queue receipt: transfer link unavailable')
        return HTMLResponse(receipt_door.unavailable_page(), status_code=503, headers=dict(_PAGE_HEADERS))
    return RedirectResponse('/r/' + target, status_code=303, headers=dict(_PAGE_HEADERS))


def _queue_guidance(tenant_id: str, overflow_id: str, *, record=False) -> JSONResponse:
    try:
        with _conn() as conn:
            conn.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant_id,))
            if record:
                result = queue_receipts.acknowledge(conn, tenant_id=tenant_id, overflow_id=overflow_id)
            else:
                state = queue_receipts.lookup(conn, tenant_id=tenant_id, overflow_id=overflow_id)
                if state is None:
                    raise queue_receipts.Unavailable()
                result = {'available': True, 'emergency_guidance': state.emergency,
                          'watch': state.watch,
                          'words': dict(receipt_door.GUIDANCE_WORDS) if state.emergency else None}
    except queue_receipts.Unavailable:
        return JSONResponse({'available': False}, status_code=404, headers=dict(_PAGE_HEADERS))
    except queue_receipts.NoGuidance:
        return JSONResponse({'available': False}, status_code=409, headers=dict(_PAGE_HEADERS))
    except psycopg.Error as exc:
        logging.getLogger(__name__).warning('queue receipt: guidance failed (%s)', type(exc).__name__)
        return JSONResponse({'available': False}, status_code=503, headers=dict(_PAGE_HEADERS))
    return JSONResponse(result, headers=dict(_PAGE_HEADERS))


@app.get("/r/{receipt}", response_class=HTMLResponse, include_in_schema=False)
def report_read(receipt: str) -> HTMLResponse:
    """THE RECEIPT'S DOOR — the reporter's read (ruling 144): her receipt
    opens that one report's status and nothing else, on any device, any day,
    to whoever holds the link. It replaces the read keyed by her report id
    (J-1.outsider, ruling 117), which the open queue served to anyone; that
    read's one telling — back in triage — is now the `returned` row of her
    status (`worker.py::_verdict_errors` seals it).

    A receipt THIS campus's key did not sign is refused before any
    connection opens; a signed one over no report here, or on a campus that
    is not fictional, gets the same bytes after asking. A database that
    cannot answer gets the outage page, and its log line names neither the
    receipt nor the report. It writes nothing. Out of the OpenAPI document:
    a person's page, not the typed API, and its parameter can never 422.
    The words and what the page never shows: `api/receipt_door.py`."""
    tenant_id = os.environ["SPINE_TENANT_ID"]
    refused = HTMLResponse(receipt_door.refused_page(), status_code=404,
                           headers=dict(_PAGE_HEADERS))
    report_id = receipt_door.read(receipt, tenant_id)
    # ruling 252 (the appeals' round 5b): an un-anchored appeal's own
    # receipt opens that appeal's page here too — no new surface
    appeal_id = None if report_id else receipt_door.read(
        receipt, tenant_id, receipt_door.APPEAL_DOMAIN)
    if report_id is None and appeal_id is None:
        overflow_id = receipt_door.read(receipt, tenant_id, receipt_door.QUEUE_DOMAIN)
        if overflow_id is not None:
            return _queue_read(tenant_id, overflow_id)
        return refused
    try:
        with _conn() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (tenant_id,))
            if report_id is not None:
                st = receipt_door.status(conn, tenant_id, report_id)
            else:
                said = receipt_door.appeal_said(conn, tenant_id, appeal_id)
    except psycopg.Error as exc:
        logging.getLogger(__name__).warning(
            "receipt door: the status read failed (%s)", type(exc).__name__)
        return HTMLResponse(receipt_door.unavailable_page(), status_code=503,
                            headers=dict(_PAGE_HEADERS))
    if report_id is None:
        if said is None:
            return refused
        return HTMLResponse(receipt_door.render_appeal(said),
                            headers=dict(_PAGE_HEADERS))
    if st is None:
        return refused
    return HTMLResponse(receipt_door.render(st), headers=dict(_PAGE_HEADERS))


@app.get("/r/{receipt}/guidance", include_in_schema=False)
def report_guidance(receipt: str) -> JSONResponse:
    """Minimal continuation of the same fictional one-report capability.

    This route does not accept an appeal-domain receipt or a bare report id.
    Reads never imply rendering, delivery, contact or confirmed handoff.
    R160 additionally resolves a queue-domain receipt through its exact transfer.
    """
    tenant_id = os.environ["SPINE_TENANT_ID"]
    report_id = receipt_door.read(receipt, tenant_id)
    if report_id is None:
        overflow_id = receipt_door.read(receipt, tenant_id, receipt_door.QUEUE_DOMAIN)
        if overflow_id is not None:
            return _queue_guidance(tenant_id, overflow_id)
        return JSONResponse({"available": False}, status_code=404,
                            headers=dict(_PAGE_HEADERS))
    try:
        with _conn() as conn:
            conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (tenant_id,))
            st = receipt_door.status(conn, tenant_id, report_id)
    except psycopg.Error as exc:
        logging.getLogger(__name__).warning(
            "receipt guidance: read failed (%s)", type(exc).__name__)
        return JSONResponse({"available": False}, status_code=503,
                            headers=dict(_PAGE_HEADERS))
    result = receipt_door.guidance_status(st) if st else {"available": False}
    return JSONResponse(result, status_code=200 if result["available"] else 404,
                        headers=dict(_PAGE_HEADERS))


@app.post("/r/{receipt}/deflection-rendered", include_in_schema=False)
def receipt_deflection_rendered(receipt: str) -> JSONResponse:
    """A holder acknowledges this report's displayed guidance, nothing else.

    Capability and fictional scope are checked before the incumbent locked
    seal transaction. This remains a surface acknowledgement, never proof
    of human perception or contact. No caller-supplied source payload exists.
    """
    tenant_id = os.environ["SPINE_TENANT_ID"]
    report_id = receipt_door.read(receipt, tenant_id)
    if report_id is None:
        overflow_id = receipt_door.read(receipt, tenant_id, receipt_door.QUEUE_DOMAIN)
        if overflow_id is not None:
            return _queue_guidance(tenant_id, overflow_id, record=True)
        return JSONResponse({"available": False}, status_code=404,
                            headers=dict(_PAGE_HEADERS))
    try:
        with _conn() as conn:
            conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (tenant_id,))
            with conn.transaction():
                # Hold the same card through both scope check and sealing.
                row = conn.execute(
                    "SELECT c.card_id FROM spine.reports r "
                    "JOIN spine.cards c ON c.tenant_id=r.tenant_id AND c.card_id=r.card_id "
                    "JOIN spine.tenants t ON t.tenant_id=r.tenant_id AND t.synthetic "
                    "WHERE r.tenant_id=%s AND r.report_id=%s AND c.base <> 'merged' "
                    "FOR UPDATE OF c", (tenant_id, report_id)).fetchone()
                if row is None:
                    return JSONResponse({"available": False}, status_code=404,
                                        headers=dict(_PAGE_HEADERS))
                result = _record_web_deflection(
                    conn, tenant_id, report_id, preserve_human_attempt=True)
    except HTTPException:
        return JSONResponse({"available": False}, status_code=409,
                            headers=dict(_PAGE_HEADERS))
    except psycopg.Error as exc:
        logging.getLogger(__name__).warning(
            "receipt guidance: acknowledgement failed (%s)", type(exc).__name__)
        return JSONResponse({"available": False}, status_code=503,
                            headers=dict(_PAGE_HEADERS))
    return JSONResponse(result.model_dump(), headers=dict(_PAGE_HEADERS))


@app.post("/r/{receipt}", response_class=HTMLResponse, include_in_schema=False)
async def report_contest(receipt: str, request: Request) -> HTMLResponse:
    """HER LINK MAY FILE ONE — the founder's ruling 261 of 2026-10-13
    (exchange/RULINGS_2026-10-13.md:11, "Yes to both"): the receipt proves
    the contest, and her link may file one. Her
    receipt page's form posts here, url-encoded (`why`); the receipt proves
    the contest exactly as the report door's JSON contest does
    (`appeal.submit_appeal`), so it is in her name. The answer is MB-1's page
    shapes only: her page again, the contest leading; the receipt door's
    refusal byte for byte (a receipt no key signed is refused before any
    connection opens; one over no report here, or on a campus that is not
    fictional, after asking); or the outage page. Words the report door
    would refuse (`ReportIn`) leave her page unchanged with status 422,
    nothing written. Out of the OpenAPI document, as the read is.

    **An emergency** (round 8; doors 5063 and 5064, B1): when the contest's
    words trip the wire, the answer is the §5.8 deflection page
    (`receipt_door.deflection_page`), never her status page. When the
    contest engaged her card, the route seals that render exactly as the
    member page's callback does (`deflection_rendered`: one
    `redirect.deflection_sealed`, the card to `contact_attempted`, then pass
    1). When it is queued, the page says it waits in line and nothing is
    sealed. "Redirect is a state, not an exit" (ARCHITECTURE.md:258).
    A database fault on the seal's own connection still answers the
    deflection page: the appeal stays filed, nothing is sealed, and the
    card stays `engaged`, unsealed. That is the state of a member page
    whose render never confirmed (ruling 246's lane), which J6's unlanded
    pass 1c closes (door 5063's round-7 A1). For a nonqueued contest, a
    fault during `status` after the contest committed still answers MB-1's
    outage page, whose safety line leads, and leaves the card the same way.
    A confirmed queued contest instead returns its queue link, or the
    existing static queued deflection if that optional link is unavailable;
    it does not depend on another read of the earlier report's status."""
    # `req`, not `request`: test_notice_templates.OnlyReader matches source text
    req = request
    fields = parse_qs((await req.body()).decode("utf-8", "replace"))
    return await run_in_threadpool(_contest_from_page, receipt,
                                   (fields.get("why") or [""])[0])


def _contest_from_page(receipt: str, why: str) -> HTMLResponse:
    tenant_id = os.environ["SPINE_TENANT_ID"]
    refused = HTMLResponse(receipt_door.refused_page(), status_code=404,
                           headers=dict(_PAGE_HEADERS))
    report_id = receipt_door.read(receipt, tenant_id)
    if report_id is None:
        return refused
    try:
        body = ReportIn(content_text=why, appeal=AppealIn(receipt=receipt))
    except (ValidationError, ValueError):
        body = None
    try:
        with _conn() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (tenant_id,))
            out = None
            if body is not None:
                try:
                    out = appeal.submit_appeal(
                        conn, tenant_id=tenant_id, by=None,
                        words=body.content_text,
                        provenance=_server_provenance(), receipt=receipt)
                except appeal.NotYours:
                    return refused
                except ValueError:   # the damper's `_validate`
                    body = None
            if out is not None and out["disposition"] == "queued":
                queued_receipt = _queue_receipt(conn, tenant_id, out["overflow_id"])
                if queued_receipt is not None:
                    return RedirectResponse("/r/" + queued_receipt, status_code=303,
                                            headers=dict(_PAGE_HEADERS))
                # The real producer queues an anchored contest only after
                # proving its fictional report and finding emergency words.
                # Keep that saved acknowledgement even if the optional scope
                # read/mint failed. This static page neither polls nor seals
                # the earlier report using the URL the form was posted to.
                return HTMLResponse(receipt_door.deflection_page(queued=True),
                                    headers=dict(_PAGE_HEADERS))
            st = receipt_door.status(conn, tenant_id, report_id)
    except psycopg.Error as exc:
        logging.getLogger(__name__).warning(
            "receipt door: the contest failed (%s)", type(exc).__name__)
        return HTMLResponse(receipt_door.unavailable_page(), status_code=503,
                            headers=dict(_PAGE_HEADERS))
    if st is None:
        return refused
    if out is not None and tripwire_hit(body.content_text):
        queued = out["disposition"] == "queued"
        page = receipt_door.deflection_page(queued=queued)
        if not queued:
            # the member page's own seal, at this render (§5.8). It records
            # that the deflection was SENT, not that she saw it (doors 5063
            # and 5064, round-7 A2; door 5063's round-8 A1)
            try:
                deflection_rendered(uuid.UUID(report_id))
            except HTTPException:
                pass   # nothing live to seal (a closed card): never false
            except psycopg.Error as exc:
                # the seal's own database failed (door 5063's round-7 A1): a
                # dropped seal never costs her the guidance; logged, by class
                # and card only, as the contest's catch above is (door
                # 5064's round-8 A1) — never her words or her receipt
                logging.getLogger(__name__).warning(
                    "receipt door: the seal failed (%s) on card %s",
                    type(exc).__name__, st.card_id)
        return HTMLResponse(page, headers=dict(_PAGE_HEADERS))
    return HTMLResponse(receipt_door.render(st),
                        status_code=200 if body is not None else 422,
                        headers=dict(_PAGE_HEADERS))


@app.get("/api/console/queue", response_model=QueuePage, openapi_extra={
    "parameters": [
        {"name": "limit", "in": "query", "required": False,
         "schema": {"type": "integer", "minimum": 1, "maximum": MAX_QUEUE_LIMIT,
                    "default": DEFAULT_QUEUE_LIMIT},
         "description": "Maximum rows in this live page; one value only."},
        {"name": "cursor", "in": "query", "required": False,
         "schema": {"type": "string", "minLength": 1, "maxLength": MAX_QUEUE_CURSOR_LENGTH},
         "description": "Opaque next_cursor from a prior live page; not a snapshot."},
    ]
})
def console_queue(request: Request, response: Response) -> QueuePage:
    """The operator's queue — this system's FIRST read path.

    Optional limit is 1..200 (default 200); cursor is a bounded versioned
    key, not a historical snapshot. Each read returns suffix total and
    whole visible queue_total, banner and backlog from one snapshot.

    Every endpoint before this one was a write. Reading is where the
    reporter shield stops being an invariant of the store and becomes an
    invariant of a projection, so the shield lives one layer below this
    function: `read_queue` runs under `spine_console_reader`, and that role
    can reach EXACTLY THREE VIEWS — `console.queue`,
    `console.intake_backlog`, `console.card_evidence` — and no base table
    at all. A hand that widens this endpoint does not leak a reporter — it
    gets a permission error.

    **RETIRED WORDING, NAMED** (corrected 2026-08-21, the re-door's R-2):
    this said the role *"holds column-level SELECT that does not include
    `reporter_ref` … (migration 0015)"*. 0015 did grant that; **0017
    revoked it** (`REVOKE ALL ON spine.reports FROM spine_console_reader`,
    0017:70-71) and gave the named-column grants to the view's DEFINER,
    `spine_console_owner`, instead — so the true law is wider than the
    retired sentence and cites a different migration. `console/queue.py`'s
    header carries the measurement.
    """
    # Flat refusals and all parsing BEFORE opening a connection. Do not let
    # framework coercion turn booleans/floats into integers or reflect input.
    try:
        limits = request.query_params.getlist("limit")
        cursors = request.query_params.getlist("cursor")
        if len(limits) > 1 or len(cursors) > 1:
            raise ValueError("Invalid queue page input.")
        limit = DEFAULT_QUEUE_LIMIT
        if limits:
            if re.fullmatch(r"[0-9]{1,3}", limits[0], re.ASCII) is None:
                raise ValueError("Invalid queue page input.")
            limit = validate_queue_limit(int(limits[0]))
        after = decode_queue_cursor(cursors[0]) if cursors else None
    except ValueError:
        raise HTTPException(status_code=422, detail="Invalid queue page input.") from None
    tenant_id = os.environ["SPINE_TENANT_ID"]
    scope_context = None
    if request.headers.get(report_surface.HEADER) is not None or cursors:
        # The incumbent first-page read remains reduced and identity-free.
        try:
            operator = session.require_operator(session=request.cookies.get(session.SESSION_COOKIE))
        except HTTPException as exc:
            if exc.status_code != 401:
                raise
            operator = None
        if operator is not None:
            tenant_id = operator.tenant_id
        scope_context = report_surface.ScopeContext(
            request.headers.get(report_surface.HEADER), request.cookies.get(session.SESSION_COOKIE),
            None if operator is None else operator.operator_id)
    try:
        with _conn() as conn:
            page = read_queue(conn, tenant_id=tenant_id, limit=limit, after=after,
                              scope_context=scope_context)
    except report_surface.ScopeUnavailable:
        return Response(status_code=409, headers={"Cache-Control": "no-store", "Referrer-Policy": "no-referrer"})
    response.headers["Cache-Control"] = "no-store"
    return page


@app.get("/api/console/queue/{card_id}", response_model=QueueCard)
def console_queue_card(
    card_id: str, request: Request, response: Response,
    operator: session.WitnessedOperator = Depends(session.require_operator),
) -> QueueCard:
    """A fresh exact-card read of the existing visible queue projection.

    Missing/foreign/no-longer-active all refuse alike. The UI must clear stale
    raw/acts on absence, never infer an earlier action succeeded from it.
    R213 requires a witnessed operator for this new console read.
    No authority for later acts is granted by this historical read.
    """
    headers = {"Cache-Control": "no-store"}
    try:
        card_id = validate_queue_card_id(card_id)
    except ValueError:
        raise HTTPException(status_code=422, detail="Invalid queue card input.",
                            headers=headers) from None
    tenant_id = operator.tenant_id
    scope_context = report_surface.ScopeContext(
        request.headers.get(report_surface.HEADER), request.cookies.get(session.SESSION_COOKIE), operator.operator_id)
    try:
        with _conn() as conn:
            selected = read_queue_card(conn, tenant_id=tenant_id, card_id=card_id,
                                       scope_context=scope_context)
    except report_surface.ScopeUnavailable:
        return Response(status_code=409, headers=headers)
    if selected is None:
        raise HTTPException(status_code=404, detail="Queue card unavailable.",
                            headers=headers)
    response.headers.update(headers)
    return selected


@app.get("/api/console/cards/{card_id}/evidence",
         response_model=list[EvidenceRow])
def console_card_evidence(card_id: uuid.UUID) -> list[EvidenceRow]:
    """WHY the system concluded what it did, for one card.

    **The evidence existed for a whole piece with nothing able to read
    it.** `console.card_evidence` landed with no caller but its own
    tests and the apply harness — so the goal's "evidence-bearing" was
    true of the database and not of the console. A door's leaky-qual
    finding on that view was therefore latent rather than reachable;
    this endpoint is what makes the cure load-bearing instead of
    pre-emptive, and it lands only now that the belt is barriered.

    A SEPARATE read from the queue, deliberately: opening one card is a
    different act from scanning a page, and `QueueRow` gains nothing.

    This endpoint decides NOTHING about what may be seen. The shield
    resolves inside the view at read time (X-2) — including for content
    the member has since erased — and `read_evidence` only carries the
    tenant context and the reduced role. **Like its sibling, it is
    UNAUTHENTICATED (Q-13):** §6 declares Phase-1-local auth a non-goal,
    and that is a declared posture, not an oversight.
    """
    tenant_id = os.environ["SPINE_TENANT_ID"]
    with _conn() as conn:
        return read_evidence(conn, tenant_id=tenant_id,
                             card_id=str(card_id))


@app.post("/api/intake/fictional-reports", response_model=ReportOut, responses={
    422: {"model": Refusal, "description": "Invalid report input."}})
def fictional_report(body: ReportIn, request: Request, response: Response) -> ReportOut:
    """The DRAFT UI's dedicated capability. No unscoped machine-API fallback.

    Missing scope refuses before the shared implementation; supplied scope
    must prove the current synthetic tenant/context there before producer entry.
    Incumbent machine intake is not a rendering attestation or member identity.
    """
    response.headers["Cache-Control"] = "no-store"
    response.headers["Referrer-Policy"] = "no-referrer"
    if request.headers.get(report_surface.HEADER) is None:
        return Response(status_code=409, headers={"Cache-Control": "no-store"})
    out = create_report(body, request)
    if isinstance(out, Response):
        out.headers["Cache-Control"] = "no-store"
        out.headers["Referrer-Policy"] = "no-referrer"
    return out


@app.post("/api/reports", response_model=ReportOut, responses={
    422: {"model": Refusal, "description": "Invalid report input."}})
def create_report(body: ReportIn, request: Request) -> ReportOut:
    # Only the new fictional UI path carries this header. Incumbent unscoped
    # API contracts remain distinct; missing scope never becomes a UI fallback.
    tenant_id = os.environ["SPINE_TENANT_ID"]
    supplied_scope = request.headers.get(report_surface.HEADER)
    if supplied_scope is not None:
        if not report_surface.matches(supplied_scope, _fictional_report_scope(request, tenant_id)):
            return Response(status_code=409, headers={"Cache-Control": "no-store"})
    if body.appeal is not None:
        return _appeal(body, tenant_id=tenant_id)
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant_id,))
        out = submit_report(
            conn, tenant_id=tenant_id,
            source_channel=MEMBER_WEB_CHANNEL,
            reporter_ref=body.reporter_ref,
            verification_tier=_witnessed_tier(),
            content_text=body.content_text,
            occurred_at=body.occurred_at,
            provenance=_server_provenance())
        # §5.1a(iii): does the surface elevate the 911 line? Read once — the
        # breaker may have opened while the form was up. Fail-toward-open.
        elevated = _safety_line_elevated()
        if out["disposition"] == "overflowed":
            # The §5.1a floor does NOT wait on the queue: an emergency
            # phrasing still gets the deflection immediately, because the
            # deflection is guidance to a person, not a record of work.
            return ReportOut(disposition="queued",
                             emergency_redirect=tripwire_hit(
                                 body.content_text),
                             safety_line_elevated=elevated,
                             receipt=_queue_receipt(conn, tenant_id, out["overflow_id"]))
        with conn.cursor() as cur:
            # census R7: the overlay drives the member-facing
            # emergency_redirect — scoped to the campus that took the report.
            # The campus's flag rides the same statement: only a fictional
            # campus is handed a receipt (ruling 144; SR-5).
            cur.execute("SELECT c.overlay, t.synthetic FROM spine.cards c "
                        "JOIN spine.tenants t ON t.tenant_id = c.tenant_id "
                        "WHERE c.tenant_id = %s AND c.card_id = %s",
                        (tenant_id, out["card_id"]))
            overlay, synthetic = cur.fetchone()
    receipt = None
    if synthetic:
        try:
            receipt = receipt_door.token(tenant_id, out["report_id"])
        except Exception:  # noqa: BLE001 — the report is saved; never a 500
            logging.getLogger(__name__).warning(
                "receipt door: a receipt could not be minted")
    return ReportOut(disposition="admitted", card_id=out["card_id"],
                     report_id=out["report_id"],
                     emergency_redirect=(overlay == "engaged"),
                     safety_line_elevated=elevated, receipt=receipt)


def _appeal(body: ReportIn, *, tenant_id: str | None = None) -> ReportOut:
    """Ruling 252: "this is wrong", through this door (`appeal.py`). An
    anchor not proved by ~~its receipt's token — none, a wrong one, or a
    report that does not exist — is the receipt's own 404~~ her receipt —
    none this campus's key signed, or one over no report on a fictional
    campus — is the receipt's own door's refusal (`GET /r/{receipt}`'s
    page, status and headers), one byte-for-byte answer (door 5011's B1;
    round 5b). The 911 guidance rides an emergency phrasing
    (§5.1a: guidance never waits) ~~; an appeal engages no overlay, so
    nothing is held and no deflection is sealed~~ — door 5011's B4: the
    appeal's card is held as a report's is, and the hit is sealed
    (`appeal.py`)."""
    tenant_id = tenant_id or os.environ["SPINE_TENANT_ID"]
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant_id,))
        try:
            out = appeal.submit_appeal(
                conn, tenant_id=tenant_id, by=body.reporter_ref,
                words=body.content_text, provenance=_server_provenance(),
                receipt=body.appeal.receipt,
                where=body.appeal.where, when=body.appeal.when)
        except appeal.NotYours:
            return HTMLResponse(receipt_door.refused_page(), status_code=404,
                                headers=dict(_PAGE_HEADERS))
        except ValueError:
            # the damper's `_validate` (door 5050's B1): the route's one
            # fixed refusal, nothing written and nothing echoed. (The REPORT
            # branch maps the same `ValueError` to a 500, nothing written —
            # on main and here alike, measured by door 5064's A12; not this
            # unit's regression, and not changed by it.)
            return JSONResponse(status_code=422,
                                content={"detail": "Invalid report input."})
        # ruling 252 (round 5b): an UN-ANCHORED appeal's own receipt, on a
        # fictional campus as MB-1's are (SR-5), only when it OPENED — a
        # collapse into an open appeal hands out none, so no one who names
        # the same self-asserted ref ever holds another's receipt ("We
        # cannot give it to you again", MB-1's words). Anchored: her
        # report's receipt already opens her contest.
        # Round 6 (door 5063's A2; the hand's reading of SR-5): no drafted
        # member words leave the system for a campus that is not fictional,
        # so there the reply carries the disposition, its ids and the 911
        # flags, and no `words`, `mark` or receipt. (Anchored, the campus is
        # fictional already: `_proved` refuses any other.)
        receipt, fictional = None, True
        if out["disposition"] == "queued":
            receipt = _queue_receipt(conn, tenant_id, out["overflow_id"])
        if out["disposition"] == "appealed" and out["report_id"] is None:
            with conn.cursor() as cur:
                cur.execute("SELECT synthetic FROM spine.tenants "
                            "WHERE tenant_id = %s", (tenant_id,))
                fictional = cur.fetchone()[0]
            if fictional and not out["collapsed"]:
                receipt = receipt_door.token(
                    tenant_id, out["appeal_id"], receipt_door.APPEAL_DOMAIN)
    if out["disposition"] == "queued":
        # past the web door's cap, as a report: received, not yet a card —
        # and, as a queued report has no report id, no appeal id: the
        # overflow row is not a receipt (door 5063's A4; `submit_appeal`)
        # R160 now gives that row a separately authenticated queue capability.
        return ReportOut(disposition="queued",
                         emergency_redirect=tripwire_hit(body.content_text),
                         safety_line_elevated=_safety_line_elevated(), receipt=receipt)
    held = out["held_by"]
    return ReportOut(
        disposition="appealed", card_id=out["card_id"],
        report_id=out["report_id"], appeal_id=out["appeal_id"],
        words=(appeal.HELD if held else appeal.UNHELD) if fictional else None,
        mark=ride_back.DRAFT_MARK if fictional else None, receipt=receipt,
        emergency_redirect=tripwire_hit(body.content_text),
        safety_line_elevated=_safety_line_elevated())


# §5.6/§5.9's notice lifecycle (the CHECK in `0003_cards_and_tuple.sql`),
# split the way a READER OF THIS PAGE needs it rather than the way the
# schema lists it. `test_the_page_map_COVERS_the_whole_ratified_lifecycle`
# holds these two sets to exactly 0003's list, so "a state we forgot" is a
# build failure and not a person's problem.
#
# **NEITHER DEFAULT IS SAFE, WHICH IS WHY THERE ARE THREE OUTCOMES.**
# Treating an unknown state as LIVE shows a closed notice as in effect —
# the defect this page was cured of. Treating it as OVER tells someone a
# live gas-leak notice has been resolved, which is worse. So an unmapped
# state claims NEITHER: the page says the status could not be determined,
# makes no validity claim, and counts nothing.
LIVE_STATES = frozenset({"draft", "pending_approval", "approved",
                         "dispatching", "notice_active"})

# The POST-DISPATCH endings — per `statespec/model.py` both are reachable
# only from `notice_active`, so these are the two a page-holder can
# lawfully meet. Each ends the notice for a DIFFERENT reason and the reader
# is owed the real one; "expired" is not a polite synonym for "resolved".
#
# The DRAFT-SIDE terminals are here too, and they say something different
# ON PURPOSE. §5.9 (B-4) makes `withdrawn` and `rejected` alike reachable
# only from draft/pending_approval (D-081 widened reject to match the
# signature; both were always B-4's DRAFT-side terminals) — both
# strictly BEFORE approval — while a `page_token` exists only on a
# delivery row, which `run_send` creates only AFTER approval. So a reader
# cannot lawfully be on this page for either one. The first version of this
# map told that reader "nothing was sent on its authority", which is
# FALSE IN THE ONLY CIRCUMSTANCE WHERE THE SENTENCE CAN EVER RENDER: they
# are holding the message. An anomaly is told to the person it happened to.
OVER_STATES = {
    "notice_resolved": "This notice has been resolved.",
    "expired": "This notice has expired.",
    "withdrawn": "This notice was withdrawn before it was ever approved, "
                 "and a message should not have gone out for it.",
    "rejected": "This notice was not approved, and a message should not "
                "have gone out for it.",
}
UNKNOWN_STATE = ("The status of this notice could not be determined, so "
                 "this page does not say whether it is still in effect.")


@app.post("/webhooks/sms/inbound", response_model=SmsInboundOut, responses={
    400: {"model": Refusal, "description": "Invalid inbound message."}})
def sms_inbound(body: SmsInboundIn) -> SmsInboundOut:
    """D4 — the inbound half of the founder's channel pivot. A member
    texts the campus number; the message walks THE SAME damped intake
    path as the web form — same tripwire, same damper, same sealed
    literals — with the §5.1a safety line on every reply.

    **THE TIER IS `unverified`, DELIBERATELY.** The ratified vocabulary
    (canon + 0004's CHECK) has no `phone_matched`, and inventing one is
    the D6-P0 class on the intake side. The phone-match is recorded as
    PROVENANCE (`endpoint_matched`) — "a tier is provenance, never a
    verdict" — and Q-36 asks the founder whether a ratified word should
    exist. A spoofable From header could not honestly claim more.

    **STOP/START run FIRST (TCPA; canon: "opt-out honored ≤10
    business days by automation" — this automation honors it in
    seconds).** STOP supersedes the live contact row THEN inserts the
    opted-out row — the one-live index refuses the other order. The
    consent replies are anti-oracles: one text, matched or not.

    INFO remains reply-only. HELP takes the damped intake path and
    retains its keyword in provenance for human intake; the HELP reply
    follows durable admission or queueing (ruling 19).

    Nothing here SENDS: the reply is returned text; the outbound seam
    carries it at the wire gate.

    **A BODY THAT FAILS VALIDATION NEVER REACHES THIS FUNCTION (U2e; U2f).**
    The handler at the top of this file answers the fixed 400
    `{"detail": "Invalid inbound message."}` for every validation refusal
    on this route: a NUL or a lone surrogate in `from_number` or `body`, a
    missing or extra field, malformed JSON, or a missing or non-JSON content
    type. A body that does not decode as UTF-8 at all (a bare 0xFF byte)
    is refused earlier, by FastAPI's own constant 400, `{"detail": "There
    was an error parsing the body"}`. (Door 4455 A2/A8: this paragraph first
    named only the NUL and the surrogate.) Either way the input is neither
    echoed nor logged, no connection is opened, no row is written and no
    reply is returned. So a malformed message that carried a STOP is NOT recorded —
    and this route is the only place a texted STOP is recorded. Nothing in
    this repository witnesses the provider's own opt-out handling either:
    there is no provider adapter yet (`notify/sms.py`: the real Twilio
    adapter lands at the wire gate). That is a gap, named, not closed.
    """
    tenant_id = os.environ["SPINE_TENANT_ID"]
    keyword = body.body.strip().upper()
    if keyword in ("STOP", "STOPALL", "UNSUBSCRIBE", "CANCEL", "END",
                   "QUIT"):
        _sms_consent(tenant_id, body.from_number, opted_out=True)
        return SmsInboundOut(reply=SMS_STOP_REPLY, disposition="consent")
    if keyword in ("START", "UNSTOP", "YES"):
        _sms_consent(tenant_id, body.from_number, opted_out=False)
        return SmsInboundOut(reply=SMS_START_REPLY, disposition="consent")
    if keyword == "INFO":
        return SmsInboundOut(reply=SMS_HELP_REPLY, disposition="help")
    # Ruling 19: HELP replies AND files a card for human intake. Its raw
    # body remains visible in the normal queue; provenance marks the
    # keyword explicitly, including while the damper holds it in overflow.
    # A reserved emergency word does NOT short-circuit — it falls through
    # to intake so the report is recorded (a bare "911" is a person, not
    # only a redirect; "no report is ever silently lost"), and the reply
    # leads with the redirect below via `forced_redirect`.
    forced_redirect = keyword in SMS_EMERGENCY_KEYWORDS

    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant_id,))
            # the structural lint's own law, and it caught this line's
            # first version: a set computed from a tenant-scoped table
            # without asserting the session tenant reads EMPTY under an
            # unset GUC, and "no match" would be silently false.
            assert_session_tenant(cur, tenant_id)
            # the phone-match FACT — provenance, never a tier. EXISTS
            # only: the report carries no member_ref, because the match
            # is a claim about the ENDPOINT and minimization says the
            # minimum that makes it true.
            cur.execute(
                "SELECT EXISTS(SELECT 1 FROM spine.member_contacts "
                "WHERE tenant_id = %s AND channel = 'sms' AND "
                "endpoint = %s AND superseded_at IS NULL)",
                (tenant_id, body.from_number))
            matched = cur.fetchone()[0]
        out = submit_report(
            conn, tenant_id=tenant_id,
            source_channel=SMS_CHANNEL,
            reporter_ref=body.from_number,
            verification_tier=_witnessed_tier(),
            content_text=body.body,
            occurred_at=None,
            provenance={**_server_provenance(),
                        "source": SMS_CHANNEL,
                        # a relay channel records its OWN chain: this
                        # message came carrier→Twilio→webhook, and sealing
                        # it 'direct' (the typed-web-form word) on the one
                        # channel where sender identity is unverified would
                        # be a false provenance.
                        "chain": "relay",
                        "endpoint_matched": bool(matched),
                        **({"sms_keyword": "HELP"}
                           if keyword == "HELP" else {})})
    disposition = ("admitted" if out["disposition"] == "admitted"
                   else "queued")
    if keyword == "HELP":
        # Only return after durable intake, and never call queued intent
        # an admitted card. Storage failures propagate as for any report.
        return SmsInboundOut(reply=SMS_HELP_REPLY, disposition=disposition)
    hit = tripwire_hit(body.body)
    elevated = _safety_line_elevated()
    received = ("Your report was received."
                if disposition == "admitted" else
                "Your report was received and is queued — not yet "
                "processed.")
    # The REDIRECT (a tripwire hit or a reserved word — a fact about the
    # message) is distinct from the BREAKER being open (a fact about the
    # system). Either puts the safety line first; only the message-level
    # facts set `emergency_redirect`, which the surface reads as "this
    # message named an emergency", never "our breaker tripped".
    redirect = hit or forced_redirect
    if redirect or elevated:
        reply = SMS_EMERGENCY_REDIRECT + " " + received
    else:
        reply = received + " " + SMS_SAFETY_LINE
    return SmsInboundOut(reply=reply, disposition=disposition,
                         emergency_redirect=bool(redirect))


@app.post("/webhooks/email/events", response_model=EmailEventOut)
def email_events(body: EmailEventIn) -> EmailEventOut:
    """THE ESP's HALF OF THE EMAIL LADDER — where an email row earns the
    rung its own recipient's mail server grants it.

    §5.6a (ARCHITECTURE.md:799) splits two facts that vendor dashboards
    blur: our ESP ACCEPTING a message (`dispatched`) and the RECIPIENT's
    MX answering SMTP 250 (`gateway_accepted`, and *"bounces demote"*).
    The first happens in the adapter call `run_send` makes; the second —
    and every bounce — arrives here, minutes or hours later, and until
    this door existed the second fact could not be recorded at all. The
    mapping itself is `record_dlr`'s (`notify/send.py`), which reads the
    CHANNEL off the row; this route only translates the provider's own
    event names into the record's ratified words.

    **UNAUTHENTICATED IN THE SANDBOX** — see `EmailEventIn`; the SES/SNS
    signature check is WIRE_GATE_CHECKLIST **2c**, beside **2b**'s Twilio
    signature validation for the SMS door. Three consequences, all
    deliberate:

      * **NO ENUMERATION ORACLE.** An event about a ref this record has
        never seen answers byte-for-byte like one it knows. The refusal
        is real — it is raised, and logged — but it is never spoken to
        the caller, because a differing answer would let anyone with a
        socket walk the id space and learn which sends exist. Same law as
        the notice page's flat 404.
      * **A RETRY CHANGES NOTHING.** ESPs redeliver; `record_dlr` returns
        without a write when the row is already where the answer would
        put it, so no retry storm can grow the row's history or the
        chain.
      * **AN UNREADABLE EVENT IS LOUD, AND WORD-KEYED.** The refusal
        below happens BEFORE any lookup, so refusing cannot leak a ref's
        existence either — the caller already knows the word it sent.

    The status code is what an ESP acts on: 200 stops its retries, 422
    does not. So a refusal retrying can never resolve (a word this record
    does not know) says 422 and shows up in the operator's own ESP
    console as a failed delivery — a VISIBLE gap. A ref we cannot match
    says 200: retrying will not make it matchable, and the anti-oracle
    forbids saying more.

    **THE COMPLAINT USED TO BE THE SECOND 422, AND SINCE FOUNDER RULING 7
    (2026-08-11) IT IS AN ORDINARY 200.** It was refused by name while
    there was no ruling for it — the honest posture then, a silent drop
    the day it was answered. Now it lands where the ruling puts it: the
    endpoint suppressed in `channel_suppressions` and the row `failed`.
    """
    tenant_id = os.environ["SPINE_TENANT_ID"]
    status = ESP_EVENTS.get(body.event.strip().lower())
    if status is None:
        raise HTTPException(
            422, "unknown ESP event — this record knows only "
                 f"{', '.join(ESP_EVENTS)}, and refuses to guess what a "
                 "provider meant about a person's message")
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant_id,))
        try:
            record_dlr(conn, tenant_id=tenant_id,
                       provider_ref=body.provider_ref, status=status)
        except (ValueError, EpochStale) as exc:
            # EpochStale rides here since the email-ladder door's F1:
            # two CONCURRENT retries both read the row, one loses the
            # CAS inside record_dlr, and a 500 for that would be an
            # enumeration oracle — only a REAL ref can lose a race.
            # **BUT A LOST RACE IS NOT AUTOMATICALLY THE SAME FACT AS
            # THE IDENTITY-RETURN, AND THIS COMMENT USED TO SAY IT WAS
            # (the re-door's F1-half).** Two DIFFERENT provider events —
            # a Delivery and a Bounce — race too, and answering the
            # losing bounce 200 stops the ESP's retries and destroys it.
            # The resolution belongs to the RECORD, so `record_dlr` now
            # re-decides a lost CAS against what the winner wrote; what
            # reaches here is the bounded-retry EXHAUSTION backstop
            # (pathological contention), and its sentence says plainly
            # that the answer did not land.
            # THE ANTI-ORACLE'S PRICE, PAID HERE AND NOWHERE ELSE: an
            # unmatched ref, or a row whose state has no lawful move for
            # this answer, is refused in the record and INVISIBLE to the
            # caller. It is not invisible to us — the reason is logged in
            # full, which is the only place an operator can learn that a
            # provider is answering about sends we do not have.
            logging.getLogger(__name__).warning(
                "email webhook: %s event refused — %s", status, exc)
    return EmailEventOut(disposition="accepted")


def _sms_consent(tenant_id: str, endpoint: str, *, opted_out: bool) -> None:
    """The member's own consent act, recorded on the contact mirror.

    SUPERSEDE-THEN-INSERT, per matched member row: the one-live index
    (`contacts_one_live_per_member_channel`) refuses the reversed order,
    which is witnessed both ways. The new row's `source` says the belief
    came from the member's own SMS — the mirror records who told us, and
    here the source is the person themself.

    **Q-37 CHANGED WHAT AN UNMATCHED NUMBER DOES.** It still writes nothing
    to the member MIRROR (there is no member row to supersede) — but it
    DOES now record the endpoint's own opt-out in `channel_suppressions`
    (below), matched or not. That is the fix: the STOP a later roster sync
    must still see, on the one table that can hold it before we know whose
    number it is. The caller's reply is identical either way — the
    anti-oracle.
    """
    with _conn() as conn:
        with conn.transaction(), conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant_id,))
            assert_session_tenant(cur, tenant_id)
            # IDEMPOTENT: supersede-then-insert ONLY the live rows
            # whose consent actually changes. member_contacts is
            # append-only and undeletable (0069/0070), so a repeated STOP
            # that re-superseded and re-inserted an identical row would
            # grow an unbounded, unremovable churn from an unauthenticated
            # port. `opted_out IS DISTINCT FROM %s` writes the member's
            # act exactly once until it changes.
            cur.execute(
                "UPDATE spine.member_contacts SET superseded_at = now() "
                "WHERE tenant_id = %s AND channel = 'sms' AND "
                "endpoint = %s AND superseded_at IS NULL "
                "AND opted_out IS DISTINCT FROM %s "
                "RETURNING member_ref, endpoint",
                (tenant_id, endpoint, opted_out))
            live = cur.fetchall()
            # the source names the member's OWN act — stop or start, told
            # apart, because a row reading opted_out=false with source
            # 'member_sms_stop' would say a stop produced a consent.
            src = "member_sms_stop" if opted_out else "member_sms_start"
            for member_ref, ep in live:
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, "
                    "member_ref, channel, endpoint, source, as_of, "
                    "mirrored_at, opted_out) VALUES (%s,%s,'sms',%s,"
                    "%s,now(),now(),%s)",
                    (tenant_id, member_ref, ep, src, opted_out))
            # THE ENDPOINT'S OWN OPT-OUT (Q-37) — recorded whether or not a
            # member matched, in the SAME transaction as the member belief.
            # This is the number an UNMATCHED STOP had nowhere to go: a
            # later roster sync must still find that this endpoint said
            # STOP. The write idiom — supersede-then-insert, ONLY on a
            # change, so a repeated STOP from an unauthenticated port
            # cannot grow unbounded undeletable churn (the lesson
            # member_contacts learned above) — now lives in
            # `notify/send.py`, because founder ruling 7 gave the ESP
            # complaint the same store and two hands spelling one law is
            # how the two drift apart.
            record_endpoint_suppression(
                cur, tenant_id=tenant_id, channel="sms", endpoint=endpoint,
                suppressed=opted_out,
                # the source names the ENDPOINT's own act, stop from
                # start, for the same reason the member row above does.
                source="sms_stop" if opted_out else "sms_start")


@app.get("/n/{token}", response_class=HTMLResponse)
def notice_page(token: uuid.UUID) -> HTMLResponse:
    """THE NOTICE PAGE — the honest end of an SMS, and the ONLY place a
    recipient meets what a named human approved.

    **WHAT THE FETCH IS, AND IS NOT — canon ruled this, not me.** §5.6a's
    per-channel evidence table says of SMS: confirmed-read is *"never —
    link-tap proxy only, bot-filtered, branded short domain"* (email:
    "never claimed"). So this endpoint records the fetch as a FIRST-PARTY
    PROXY FACT on the delivery row (`first_fetched_at`, `fetch_count`) and
    performs NO state move: nothing here can make a row say
    `confirmed_read`, and the schema would refuse it anyway. A tap is not
    a read — a handset or carrier PREFETCH fetches links with no human
    present, and a forwarded link is fetched by someone who is not the
    recipient. The record says only what it knows, in the columns' own
    names: this token was fetched, N times, first at T.

    **THESE COLUMNS ARE STILL NOT REACH, AND THE PREFETCH FILTER IS NOW
    BUILT.** Canon's phrase has three parts; this endpoint now lands two.
    iOS Messages and Google Messages fetch link previews ON RECEIPT,
    before a human touches the screen, so the founder RULED a suppression
    window (Q-28, 2026-08-07: 10 seconds) and `_record_fetch` below
    implements it — a fetch inside the window of the accept is not
    counted. **THIS PARAGRAPH SAID "BOT-FILTERING IS NOT BUILT" LONG
    AFTER IT WAS**, which is the more dangerous direction for stale prose
    to point: a reader who trusts it discounts a number that is now
    partly filtered, and the next hand builds the filter twice. What the
    window does NOT do is make `fetch_count` reach — a forwarded link is
    fetched by someone who is not the recipient, and a prefetcher slower
    than the window still counts. The ANCHOR the window measures from
    was itself docketed as defective (it read a state that MOVES) and
    0089 cured it: the window now measures from `accepted_at`, the
    accept moment itself, on every channel. The branded
    short domain remains a founder/config act at the wire gate.
    Docketed, not implied.

    **NOT SEALED INTO THE PROOF CHAIN, AND THE REASON IS NAMED:** 0002's
    ratified `delivery.*` vocabulary has no literal for a page-fetch
    (`state_changed` would be a lie — nothing moved; `suppressed_shadow`
    is zero-send mode). Inventing one would be fabricating vocabulary, so
    the fact lives on the row and Q-27 asks the founder to ratify a word.
    The day he does, the fetch joins the chain.

    **THE TOKEN IS A CAPABILITY** — unguessable (122 bits), minted once per
    delivery row, frozen by the schema. An unknown token is a flat 404: no
    enumeration oracle, no "this notice exists but is not yours". **IT DOES
    NOT EXPIRE, AND IT CANNOT BE ROTATED** — a leaked token has no cure
    today short of a migration (Q-29). That is stated here rather than
    implied, because 0073's own header claimed a lifetime this token has
    never had; 0074 records the correction.

    **AN EXPIRED NOTICE STILL RENDERS**, saying so with its date — a notice
    that silently vanishes is a rewrite of what the institution told
    someone, and §5.6's expiry is a fact to state, not a trapdoor. What
    DOES stop at expiry is the COUNTING: a notice that is over cannot
    accrue more evidence about a person, and an unthrottled counter on a
    shareable URL is otherwise a permanent surface for driving a named
    person's number anywhere at all.

    The page carries the §5.6 TRIAD (owner · approval · expiry) and NOT
    ONE THING ABOUT ANY OTHER PERSON — the shield extends here: an SMS
    URL is inherently shareable, so the page must be safe in a stranger's
    hands.
    """
    tenant_id = os.environ["SPINE_TENANT_ID"]
    # ONE connection for the read and the record. This is the only endpoint
    # in this file that is mass-concurrent by construction — every
    # recipient of a fan-out, plus every handset's preview fetcher, within
    # seconds of dispatch. Two connect/close pairs per view would double
    # the burst against max_connections at exactly the moment the page
    # exists for.
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant_id,))
            cur.execute(
                "SELECT d.delivery_id, n.owner_ref, n.expiry, n.state, "
                "       a.approver_ref, a.approved_at, n.card_id "
                "FROM spine.delivery_projections d "
                "JOIN spine.notices n ON n.tenant_id = d.tenant_id "
                "  AND n.notice_id = d.notice_id "
                "LEFT JOIN spine.approvals a "
                "  ON a.tenant_id = n.tenant_id "
                "  AND a.approval_id = n.approval_id "
                "WHERE d.tenant_id = %s AND d.page_token = %s",
                (tenant_id, str(token)))
            row = cur.fetchone()
        if row is None:
            # THE RIDE-BACK ASK'S PAGE (2026-09-30; the founder's rulings
            # 134–137; plan v3 §1.6, the errata's §1.5d): a token that is
            # no delivery's may be an ask's. It renders when `receivable`
            # holds, read without locks, and writes nothing.
            # While the card's protect track is reopened, an emergency
            # overlay is engaged or its audience has changed, this page
            # offers three answers and its POST refuses one of them. A No
            # and "I can't tell from here" are taken; a Yes is refused with
            # the unknown token's bytes and the ask is left as it is. That
            # state lasts as long as the card stays in it, and never past
            # the ask's ratified window (72 hours from the send), after
            # which the ask lapses and the page refuses every answer. It is
            # left so because the alternative is a page whose buttons
            # differ by state: a surface for the founder's member design
            # round (ruling 147), not this unit.
            asked = ride_back.page(conn, tenant_id=tenant_id,
                                   token=str(token))
            if asked is not None:
                return HTMLResponse(asked, headers=dict(_PAGE_HEADERS))
            # No oracle: an unknown token and a token for another tenant
            # look identical from outside.
            raise HTTPException(404, "no such notice page")
        (delivery_id, owner_ref, expiry, notice_state,
         approver_ref, approved_at, card_id) = row
        # **A NOTICE ENDS TWO WAYS, AND THE CLOCK IS THE RARER ONE.** The
        # first version of this read `expiry < now()` alone — and
        # `run_send` stamps `expiry = COALESCE(expiry, now() + 7 days)` on
        # every dispatch, so a notice RESOLVED on day one still had six
        # days on its clock. A resident forwarding the link would have been
        # shown "This notice is valid until <six days out>" with no banner
        # — the institution's own page asserting a closed notice is live —
        # while every stranger's tap kept counting against that one named
        # resident. §5.6's lifecycle (0003) has four over-states and the
        # page must read them, not infer from a timestamp.
        if notice_state in LIVE_STATES:
            over_by_state = None
        else:
            # An unmapped state resolves to the honest-uncertainty text,
            # never to a guess in either direction.
            over_by_state = OVER_STATES.get(notice_state, UNKNOWN_STATE)
        expired_by_clock = (expiry is not None
                            and expiry < datetime.now(timezone.utc))
        over = over_by_state is not None or expired_by_clock
        counted = False
        if not over:
            # **THE RECORD NEVER COSTS THE READER THE PAGE.** Everything
            # this person needs was already read above; what follows is the
            # institution's bookkeeping. A read-only standby, a failover, a
            # full volume, or a statement timeout under the open-burst must
            # not turn an emergency notice into a 500. Same rule as
            # `_safety_line_elevated` — our uncertainty is ours to carry.
            try:
                counted = _record_fetch(conn, tenant_id, delivery_id,
                                        card_id)
            # NAMED RESIDUAL, not an oversight: this catch is broad on
            # purpose (the page outranks the count, always), which means a
            # PERMANENT failure here — our own bug, not an outage — is
            # invisible outside this log line. Nothing alerts on it. The
            # honest read is that `fetch_count` can silently stop moving;
            # since Q-28 already forbids treating it as reach, nothing
            # depends on it today, and the day something does, it needs a
            # health signal before it needs a consumer.
            except Exception:  # noqa: BLE001 — the page outranks the count
                logging.getLogger(__name__).exception(
                    "notice page: the fetch record failed for delivery %s; "
                    "the page was served anyway", delivery_id)
    return HTMLResponse(
        _notice_html(owner_ref, expiry, approver_ref, approved_at,
                     over_by_state, expired_by_clock, counted),
        headers={
            # The capability rides in the URL path, so the day anyone adds
            # an outbound link it would walk out in the Referer.
            "Referrer-Policy": "no-referrer",
            "X-Content-Type-Options": "nosniff",
            "Cache-Control": "no-store",
        })


def _record_fetch(conn, tenant_id: str, delivery_id, card_id) -> bool:
    """Record that this token was FETCHED — the honest ceiling of what a
    link tap can prove, and a seam the caller is expected to survive.
    Returns whether a fetch was COUNTED (False = suppressed as prefetch).

    Deliberately does NOT touch `updated_at`. That column is the MOVER's
    clock and the sole input to `mark_ambiguous`'s sweep window
    (`notify/send.py`): a delivery stranded in `sending` by a crash is
    swept into `outcome_ambiguous` only once `updated_at` goes quiet. A
    public unauthenticated GET writing it would let a handset's repeated
    link-preview fetches hold a genuinely-unknown delivery out of the sweep
    forever — the reconciliation clock would never start for the one person
    whose outcome nobody knows.

    **THE PREFETCH WINDOW (Q-28, ruled 2026-08-07: 10 seconds).** iOS and
    Android fetch link previews ON RECEIPT, with no human present, so a
    fetch inside the first seconds of the accept is expected for
    essentially every delivery and must not fill the record. The anchor is
    `accepted_at` (0089) — the moment this row reached its OWN channel's
    accept rung, stamped by `_move` at that move and fill-once at the
    schema. There is NO state predicate, and that is the point: an anchor
    that never moves needs no state to tell it when it is valid. The
    seconds come from the ratified policy row; a MISSING row counts
    everything, and so does a NULL anchor (a row that never recorded an
    accept, including every row minted before 0089) — suppression is the
    added feature, so its absence fails toward the plain fact.

    **THE ANCHOR USED TO MOVE, AND BOTH DIRECTIONS WERE MEASURED (0089's
    header carries the full docket).** It read `state = 'gateway_accepted'
    AND updated_at > now() - N`: a carrier DLR two seconds after the
    accept moved the row off that state and ENDED the founder's ten
    seconds on the provider's clock; §5.6a's email accept rung is
    `dispatched`, a word the predicate never named, so every fetch on an
    email token counted; and when the MX finally answered, `updated_at`
    moved to the WEBHOOK's arrival and the window RE-OPENED hours late,
    silently dropping a real human tap. Overcount then undercount, one
    moving anchor. Email is where it mattered most — Gmail's image proxy,
    Outlook SafeLinks and corporate scanners fetch links with no human
    anywhere near them — and the cure covers it without naming a channel.
    What the window still does NOT do is make `fetch_count` reach: a
    forwarded link is fetched by someone who is not the recipient, and a
    prefetcher slower than the window still counts.

    **THE FIRST COUNTED FETCH SEALS `delivery.page_fetched` (Q-27,
    ratified 2026-08-07)** with the ruled band — delivery_id, fetch_count,
    first_fetched_at, and NOTHING about the requester: no user-agent, no
    IP, no geo. First-counted-only, because a per-fetch seal would hand
    any stranger holding the URL an unbounded chain-append primitive, and
    the row already carries the running count.

    The first fetch is a moment; later fetches are counted. `COALESCE`
    re-evaluates against the updated row after the lock releases, so a
    concurrent second fetch sees the first's value and re-dates nothing,
    and no increment is lost — and `RETURNING` tells THIS caller whether
    it was the one that filled the moment.
    """
    # §5.7: the domain mutation and its proof-event staging commit in ONE
    # transaction — two autocommit statements left a counted fetch the
    # chain never learned, and made "was not added" false after the count
    # committed (the door's P2-5, the fourth way the sentence could lie).
    with conn.transaction(), conn.cursor() as cur:
        cur.execute(
            "UPDATE spine.delivery_projections d SET "
            "first_fetched_at = COALESCE(d.first_fetched_at, now()), "
            "fetch_count = d.fetch_count + 1 "
            "WHERE d.tenant_id = %s AND d.delivery_id = %s "
            # THE ANCHOR, NULL-SAFE AND STATELESS (0089). Written as
            # `IS NULL OR <=` rather than `NOT (> ...)` because a NULL
            # anchor makes the negated form NULL — which no row matches —
            # and every pre-0089 row would have had its fetches silently
            # dropped by three-valued logic. The absence of an accept
            # counts the fetch, like the absence of the policy row does.
            "AND (d.accepted_at IS NULL OR d.accepted_at <= "
            "  now() - make_interval(secs => COALESCE((SELECT "
            "    (p.value->>'seconds')::numeric FROM spine.send_policy p "
            "    WHERE p.policy_key = 'page_fetch_suppression'), 0))) "
            "RETURNING d.fetch_count, d.first_fetched_at",
            (tenant_id, delivery_id))
        counted = cur.fetchone()
        if counted is None:
            return False
        fetch_count, first_at = counted
        if fetch_count == 1:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, "
                "'delivery.page_fetched', %s)",
                (tenant_id, card_id, json.dumps({
                    "delivery_id": str(delivery_id),
                    "fetch_count": fetch_count,
                    "first_fetched_at": first_at.isoformat(),
                    "_actor": {"type": "system_job",
                               "ref": "api.notice_page"}})))
        return True


def _notice_html(owner_ref, expiry, approver_ref, approved_at,
                 over_by_state, expired_by_clock: bool,
                 counted: bool) -> str:
    """The honest pilot page. **The DESIGNED page is the founder's design
    loop** (the PULSE surface); this is server-rendered, dependency-free,
    and says only what the record supports."""
    def esc(v):
        return (str(v).replace("&", "&amp;").replace("<", "&lt;")
                .replace(">", "&gt;"))
    # A notice ends two ways and they are not the same fact. Its STATE
    # ending it (resolved, withdrawn, rejected, expired) is what actually
    # happened; its CLOCK running out is a different thing, and a notice
    # closed early still carries a future expiry (`run_send` stamps one on
    # every dispatch). Say which, never blend them.
    if over_by_state == UNKNOWN_STATE:
        # No ending to report and none invented — the "shown so the record
        # does not vanish" line below would imply an ending happened.
        banner = f"<p><strong>{over_by_state}</strong></p>"
    elif over_by_state is not None:
        banner = (f"<p><strong>{over_by_state}</strong> It is shown so the "
                  "record of what you were told does not vanish.</p>")
    elif expired_by_clock:
        banner = ("<p><strong>This notice has expired</strong> — it expired "
                  f"on {esc(expiry)}. It is shown so the record of what you "
                  "were told does not vanish.</p>")
    else:
        banner = ""
    approval = (f"Approved by {esc(approver_ref)} on {esc(approved_at)}."
                if approver_ref else
                "This page's notice carries no recorded approval, which "
                "should not happen; nothing was sent on its authority.")
    # `expiry` is nullable on `spine.notices` (the NOT-NULL law is a CHECK
    # that binds only at `notice_active`), and "valid until None" is an
    # affirmative claim of validity with a Python sentinel where the date
    # goes. Say the true thing instead.
    if expiry is None:
        validity = "No expiry was recorded for this notice."
    elif over_by_state is not None:
        # The clock is NOT why this ended, so it is reported as the
        # recorded fact it is — never as a validity window that outlived
        # the notice.
        validity = f"Its recorded expiry was {esc(expiry)}."
    elif expired_by_clock:
        validity = f"This notice was valid until {esc(expiry)}."
    else:
        validity = f"This notice is valid until {esc(expiry)}."
    return (
        "<!doctype html><html lang=en><meta charset=utf-8>"
        "<meta name=viewport content='width=device-width,initial-scale=1'>"
        "<title>Campus notice</title>"
        "<body style='font:16px/1.5 system-ui;margin:2rem auto;max-width:34rem'>"
        "<h1>Campus notice</h1>"
        f"{banner}"
        f"<p>Owner: {esc(owner_ref)}.</p>"
        f"<p>{approval}</p>"
        f"<p>{validity}</p>"
        # A page that LOOKS finished and carries no notice misleads by its
        # shape even when every sentence on it is true. Say what is absent.
        "<p>This page carries the record of who authorized this notice. "
        "The notice's own content is not published here yet.</p>"
        # The fetch is filed against this delivery, so the person it is
        # filed against gets told.
        #
        # THREE WAYS THIS SENTENCE COULD HAVE BECOME A LIE, all closed:
        # (1) counting stops once the notice is OVER, so a page claiming to
        #     count when it does not would tell the reader something is
        #     recorded that is not — the tense follows the behaviour;
        # (2) the record can also fail (the try/except above) — and the
        #     first version of this cure followed the behaviour on the
        #     EXPIRY axis while still claiming a count on the FAILURE axis
        #     the same commit created. `counted` is the actual outcome, not
        #     the intent;
        # (3) "no network address is recorded" is TRUE of this notice's
        #     delivery record and FALSE of any real deployment, whose web
        #     server access log keeps the client IP by default. The claim
        #     is therefore scoped to the record we control and makes no
        #     promise about the ones we do not. Overclaiming privacy is
        #     still overclaiming.
        + ("<p>Opening this page was counted as a page fetch on this "
           "notice's delivery record. A fetch is not a claim that anyone "
           "read it."
           if counted else
           "<p>Opening this page was not added to this notice's delivery "
           "record.")
        + " Nothing about your device or location is added to that "
        "record.</p>"
        "<p>If this is an emergency, call 911.</p>"
        "</body></html>")


#: The notice page's three headers, which the ride-back ask's page and its
#: answer keep: the capability rides in the URL path.
_PAGE_HEADERS = {"Referrer-Policy": "no-referrer",
                 "X-Content-Type-Options": "nosniff",
                 "Cache-Control": "no-store"}


@app.post("/n/{token}/{word}", response_class=HTMLResponse)
def ride_back_answer(token: uuid.UUID, word: str) -> HTMLResponse:
    """THE REPORTER'S ANSWER to the ride-back ask (2026-09-30; the
    founder's rulings 134–137; plan v3 §1.5d as the errata's revision 2
    replaces it): `yes`, `no` or `unsure`, by the page's three buttons.
    No session: the per-ask token is the capability, and
    `ride_back.answer` holds the law — the word checked before any read,
    an unlocked filtered first read so a dead token takes no lock, then the
    card and ask locks and the re-check.

    While the card's protect track is reopened, an emergency overlay is
    engaged or its audience has changed, this page offers three answers and
    its POST refuses one of them. A No and "I can't tell from here" are
    taken; a Yes is refused with the unknown token's bytes and the ask is
    left as it is. That state lasts as long as the card stays in it, and
    never past the ask's ratified window (72 hours from the send), after
    which the ask lapses and the page refuses every answer. It is left so
    because the alternative is a page whose buttons differ by state: a
    surface for the founder's member design round (ruling 147), not this
    unit.

    **EVERY REFUSAL IS THE UNKNOWN TOKEN'S RESPONSE, BYTE FOR BYTE** — a
    bad word, a spent, expired, forged or other campus's token, a card that
    moved: no refusal tells a holder of a link which of those it is. (A
    token that is not UUID-shaped is FastAPI's validation 422, as on the
    page's GET.)"""
    if word not in ride_back.BUTTONS:
        raise HTTPException(404, "no such notice page")
    tenant_id = os.environ["SPINE_TENANT_ID"]
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant_id,))
        if not ride_back.answer(conn, tenant_id=tenant_id, token=str(token),
                                word=word):
            raise HTTPException(404, "no such notice page")
    return HTMLResponse(ride_back.thanks(), headers=dict(_PAGE_HEADERS))


#: THE EMAIL OPT-OUT's ONE REFUSAL (ruling 116) — the same sentence for a
#: forged link, a used one, another campus's, a text message's row, an
#: address already stopped, and the loser of two racing POSTs. A refusal that
#: varied would tell whoever holds a link which of those it is; the notice
#: page's flat 404 is the precedent. Its last clause is the key ceiling
#: (`send.py::_stop_key`; door 4612's A1): a GENUINE link is refused when the
#: key checking it is not the one that signed it — a rotation, or the key
#: unset in either runtime — and without that clause no clause would be true.
EMAIL_STOP_REFUSED = ("This link stops nothing: it is not one this campus "
                      "sent, it was already used, email to this address is "
                      "already stopped, or this campus now checks links with "
                      "a different key than the one that signed it.")


def _email_stop(token: str, *, record: bool) -> None:
    """Refuse flat, or (with `record`) stop email for the link's address —
    `notify/send.py::stop_email_by_link` holds the law. The signature is
    checked before any connection opens."""
    tenant_id = os.environ["SPINE_TENANT_ID"]
    delivery_id = read_email_stop_token(token, tenant_id)
    if delivery_id is None:
        raise HTTPException(404, EMAIL_STOP_REFUSED)
    try:
        with _conn() as conn:
            with conn.transaction(), conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (tenant_id,))
                assert_session_tenant(cur, tenant_id)
                if not stop_email_by_link(cur, tenant_id=tenant_id,
                                          delivery_id=delivery_id,
                                          record=record):
                    raise HTTPException(404, EMAIL_STOP_REFUSED)
    except psycopg.errors.UniqueViolation:
        # Two POSTs of one link (a double-submit) both passed the check; the
        # one-live index refused this one's insert, its transaction rolled
        # back, and the other's stop stands — so this link WAS just used
        # (door 4612's A1, its D8/E2).
        raise HTTPException(404, EMAIL_STOP_REFUSED) from None


def _email_stop_html(title: str, *lines: str, button: bool) -> HTMLResponse:
    """The opt-out's page, the notice page's shape: server-rendered, no
    script, no address and no person on it (a forwarded email forwards the
    link), and the capability kept out of any Referer."""
    return HTMLResponse(
        "<!doctype html><html lang=en><meta charset=utf-8>"
        "<meta name=viewport content='width=device-width,initial-scale=1'>"
        f"<title>{title}</title>"
        "<body style='font:16px/1.5 system-ui;margin:2rem auto;max-width:34rem'>"
        f"<h1>{title}</h1>"
        + "".join(f"<p>{line}</p>" for line in lines)
        + ("<form method=post><button type=submit>Stop routine email"
           "</button></form>" if button else "")
        + "<p>If this is an emergency, call 911.</p></body></html>",
        headers={"Referrer-Policy": "no-referrer",
                 "X-Content-Type-Options": "nosniff",
                 "Cache-Control": "no-store"})


@app.get("/stop-email/{token}", response_class=HTMLResponse)
def email_stop_confirm(token: str) -> HTMLResponse:
    """RULING 116's LINK, OPENED — AND OPENING IT STOPS NOTHING. The token
    is the authority (no session: the member has none); a forged or used
    one is refused flat (`EMAIL_STOP_REFUSED`).

    **WHY A GET WRITES NOTHING.** Mail scanners — Gmail's proxy, Outlook
    SafeLinks, a campus gateway — fetch every link in a message with no human
    near it (`_record_fetch` names them). A GET that stopped email would let
    a scanner stop it for the member on arrival and spend the link before
    they ever saw it. So this page says what the button does, and the POST
    beside it does it; the POST takes no body, so a mail client's RFC 8058
    one-click POST lands the same act the day the ESP adapter sends a
    `List-Unsubscribe` header (wire gate 2c; not built)."""
    _email_stop(token, record=False)
    return _email_stop_html(
        "Stop routine email",
        "This stops routine campus notices by email to the address this "
        "link was sent to. Emergency alerts may still be sent to it. Text "
        "messages are not affected.",
        "Opening this page changed nothing. Only the button below stops the "
        "email.",
        button=True)


@app.post("/stop-email/{token}", response_class=HTMLResponse)
def email_stop_record(token: str) -> HTMLResponse:
    """RULING 116's ACT: email to the link's address stops, and nothing
    else does — `notify/send.py::stop_email_by_link` writes the one email
    suppression, the SMS STOP's store and idiom (Q-37). Routine and elevated
    email is withheld from the next mint and drive; the Q-38 band still
    reaches the address. A used or forged link is refused flat."""
    _email_stop(token, record=True)
    return _email_stop_html(
        "Routine email stopped",
        "Routine email to this address is stopped. Emergency alerts may "
        "still be sent to it.",
        "Text messages are not affected: to stop routine texts, reply STOP "
        "to a campus text.",
        "Nothing here can turn routine email back on yet.",
        button=False)


def _fictional_report_scope(request: Request, tenant_id: str) -> str | None:
    """Fail closed from actual tenant state; dev prose/caller flags prove nothing.

    Capture tenant once per request. Reuse its value for producer admission,
    including appeal, rather than re-reading process configuration downstream.
    No operator identity is resolved/disclosed and no report is looked up.
    """
    try:
        with _conn() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
                cur.execute("SELECT synthetic FROM spine.tenants WHERE tenant_id = %s", (tenant_id,))
                row = cur.fetchone()
        if row is None or row[0] is not True:
            return None
        return report_surface.token(tenant_id, request.cookies.get(session.SESSION_COOKIE))
    except Exception:  # scope unavailable never enables the fictional surface
        return None


@app.get("/api/intake/report-surface")
def intake_report_surface(request: Request) -> JSONResponse:
    """A positive rendering context only; no member/session/report disclosure."""
    scope = _fictional_report_scope(request, os.environ["SPINE_TENANT_ID"])
    return JSONResponse({"scope": scope}, headers={
        "Cache-Control": "no-store", "Referrer-Policy": "no-referrer",
        "Vary": "Cookie"})


@app.get("/api/intake/safety-posture", response_model=SafetyPostureOut)
def intake_safety_posture() -> SafetyPostureOut:
    """§5.1a(iv): the intake surface reads this ON LOAD. True when the
    provider breaker is open or unreadable (fail toward open).

    Current-state correction, 2026-09-28 (G-A14-f): the earlier docstring
    said no surface read this route. ReportPage now reads it on mount,
    keeping emergency guidance prominent before typing and throughout an
    unknown posture; only an explicit false reduces to the standing line.
    This is a display posture, not a diagnosis of an individual report.
    """
    return SafetyPostureOut(elevate_safety_line=_safety_line_elevated())


# ── the health seam · the PUBLIC half (DEPLOY_RUNBOOK §III.4) ───────────────
class LivenessOut(BaseModel):
    """The WHOLE public body, and its smallness is the point.

    The guard on it is not this class — `extra="forbid"` governs what may be
    parsed IN, and nothing parses this model in. The guard is
    `test_health_seam.py`, which asserts this body **byte-for-byte as a
    dict**: a field added here to be helpful (a beat age, a db flag, a
    version string) turns that witness RED before it can reach a stranger.
    """

    model_config = ConfigDict(extra="forbid")
    #: One word, and it is the only word this route can honestly say. A
    #: `Literal` rather than a `str` so a later hand cannot quietly widen it
    #: to `degraded` / `unhealthy` — those are verdicts about things this
    #: route does not measure, listed by name in `healthz`'s docstring.
    status: Literal["up"]


@app.get("/healthz", response_model=LivenessOut)
def healthz() -> LivenessOut:
    """**IS THIS PROCESS UP.** Public, unauthenticated, no session, no
    internals — the founder's ruling (2026-08-14): *"Public `/healthz`
    answers only 'this process is up' (200/503, no internals) — enough for
    the load balancer, nothing for a stranger."*

    **WHAT IT HONESTLY MEASURES.** That a connection was accepted, a request
    crossed the ASGI stack, and this process composed an answer. That is a
    real measurement and not a tautology: it catches a dead process, a
    wedged event loop, and a container that boots but never serves — the
    three failures the checker in front of this port can actually act on
    (restart it, drain it).

    **WHAT IT DOES NOT MEASURE — READ THIS BEFORE TRUSTING A 200.** Not the
    database. Not whether the heartbeat worker is alive, or when it last
    beat. Not the provider breaker. Not whether the mind is configured. Not
    the send fence, the queue, the last inch, or whether one card has moved
    all week. **A green `/healthz` is fully compatible with a campus whose
    database is gone and whose worker has been dead for days.** It is not a
    NOC and must never be quoted as one; the honest picture lives one route
    over at `GET /api/console/health`, behind an operator session, where a
    named human can act on it.

    **THERE IS NO IN-PROCESS 503 BRANCH, DELIBERATELY — and his words said
    "200/503", so the deviation is stated here rather than hidden.** A
    process that can run this function IS up, so no condition this route
    could observe would let it answer 503 while still answering at all. The
    503-shaped signal a checker really gets when this process is NOT up is
    the ABSENCE of an answer — connection refused, or the checker's own
    timeout — delivered by the socket rather than by this handler. Buying a
    503 branch would mean probing the database from here, and that trades
    the ruling for a worse failure: a database blip would then pull every
    healthy process out of rotation at once, taking down `/n/{token}` (the
    member's notice page, E15.3's dying phone) and the two webhook routes
    along with it, and leaving nothing running to serve when the database
    came back. A liveness check that amplifies an outage is not honesty.
    **If he wants the 503, the shape he is choosing is that cascade** — say
    so, and it is a one-line change here.
    """
    return LivenessOut(status="up")


# ── D-008's single production runtime: this process serves the console ──────
#
# D-008, verbatim: *"**Vite 8 SPA (React 19 + TanStack Router 1.x) served as
# static assets by the platform**, all data through the typed API (single
# production runtime …)"*. This is that mount, and it is the LAST thing this
# module does, which is the whole of the guarantee below.
#
#: `packages/spine/api/app.py` → parents[3] is the repo root — the same walk
#: every test in `packages/spine/tests` makes to put the root on `sys.path`.
CONSOLE_DIST = pathlib.Path(__file__).resolve().parents[3] / "web" / "dist"

#: **THE PREFIXES THE SPA FALLBACK MUST NEVER ANSWER FOR.** Measured, not
#: assumed: with a catch-all registered and no guard, `GET /api/nope` returns
#: **200 with the HTML shell** — so a client checking `res.ok` reads a
#: misspelled or retired endpoint as SUCCESS and then parses `<!doctype html>`
#: as JSON. These two prefixes are the machine-to-machine surface (the typed
#: API; Twilio's and SNS's webhooks), and for them a miss must stay the flat
#: JSON 404 it is today.
#:
#: **`/n/` IS DELIBERATELY NOT IN THIS LIST, and that is not an oversight.**
#: `GET /n/{token}` is a real registered route, so it is never shadowed (see
#: below); the only paths that reach here are MALFORMED notice links — `/n/`,
#: `/n/a/b` — and those are read by a frightened person on a phone, not by a
#: machine. Handing them the SPA shell means they land on the router's
#: `Stranded` page, which carries the standing 911 line (§5.1a leg (i)) and a
#: way back. Handing them a bare JSON 404 would be correct and useless. The
#: split is by WHO READS THE ANSWER, and it is the reason this is a tuple of
#: two and not of three.
_MACHINE_PREFIXES = ("api", "webhooks")


def mount_console(target: FastAPI, dist: pathlib.Path) -> None:
    """Serve `web/dist` from this process: the hashed assets, then the SPA
    shell for every client-routed path.

    **THE ROUTE-ORDERING GUARANTEE, AND WHY IT IS ORDER AND NOT CLEVERNESS.**
    Starlette matches `app.routes` IN REGISTRATION ORDER and returns on the
    first FULL match, so a catch-all registered LAST can shadow nothing that
    was registered before it. Every API route, every webhook, and
    `GET /n/{token}` is registered above — by `include_router` at the top of
    this module and by the `@app.get`/`@app.post` decorators through it — and
    the single call to this function is the last statement in the file.
    **That ordering is the entire mechanism: called at the top of this
    module instead, this same mount would swallow the whole API.**
    `test_health_seam.py` holds both halves — that the real routes still
    answer with the mount in place, and, by inverting the order on this very
    app, that inverting it really does break them. An assertion whose
    sabotage cannot fire is decoration.

    **IT TAKES `dist` AS AN ARGUMENT RATHER THAN READING THE MODULE
    CONSTANT** so a witness can point it at a fixture and exercise the REAL
    app's real ordering. A mount that could only ever be tested against a
    developer's own build output is a mount that CI (where `web/dist` is
    git-ignored and absent) never exercises at all.
    """
    # `check_dir=False`: `StaticFiles` raises at CONSTRUCTION on a missing
    # directory, and this module is imported by every API test and both
    # workers. A build that shipped no `assets/` must 404 its assets, never
    # take the whole process down at import.
    target.mount("/assets",
                 StaticFiles(directory=dist / "assets", check_dir=False),
                 name="console-assets")

    @target.get("/{spa_path:path}", include_in_schema=False)
    def console_spa(spa_path: str) -> FileResponse:
        """The SPA shell for a client-routed path — `/console`,
        `/emergency-help`, and deep links like `/console/cards/{id}` that
        TanStack Router resolves in the browser. Typed into the address bar
        or reloaded, those paths reach THIS server, which has no route for
        them; without this they 404 and the console is unreachable by link.

        `include_in_schema=False` — a catch-all in the OpenAPI document
        would describe every path in the world as an endpoint, and D-003's
        generated-TS seam reads that document.
        """
        # `{spa_path:path}` arrives WITHOUT its leading slash, so the first
        # NON-EMPTY segment is the whole test — and it is `==`-then-prefix
        # rather than `startswith("api/")` so bare `/api` is refused too.
        # NORMALIZED, because the raw split was bypassable and the bypass
        # was DRIVEN live (A1, the 5f073fb1 retro-door; measured 2026-08-20):
        # `//api/...` made the first segment EMPTY and `/API/...` beat a
        # case-sensitive compare — three literals reached the SPA shell with
        # the operator gate never consulted. Empty segments drop; the first
        # real segment casefolds. The witness drives all six shapes.
        segments = [seg for seg in spa_path.split("/") if seg]
        if segments and segments[0].casefold() in _MACHINE_PREFIXES:
            raise HTTPException(status_code=404)
        index = dist / "index.html"
        if not index.is_file():
            # No build shipped. 404 is the honest answer; an empty page or a
            # placeholder would be this process pretending to have a console.
            raise HTTPException(status_code=404)
        return FileResponse(index)


# **THE LAST STATEMENT IN THIS MODULE, BY LAW OF THE PARAGRAPH ABOVE.** Adding
# a route below this line silently moves it behind the catch-all, where it can
# never be reached.
if CONSOLE_DIST.is_dir():
    mount_console(app, CONSOLE_DIST)
else:
    # NOT a warning and not a failure: the API, the webhooks and the member's
    # notice page are complete without the console build, and the workers
    # import this module too. It is said out loud because a process silently
    # serving no console is exactly the confusion a deploy needs named.
    logging.getLogger(__name__).info(
        "console build absent at %s — serving the API only (no SPA, no "
        "static assets). `npm run build` in web/, or a deploy image that "
        "ships web/dist, is what puts it there.", CONSOLE_DIST)
