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
import os
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Literal

import psycopg
from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict, Field

from packages.spine.console.queue import (
    EvidenceRow, QueuePage, read_evidence, read_queue)
from packages.spine.intake.damper import submit_report
from packages.spine.intake.tripwire import tripwire_hit
from packages.spine.understand.health_store import (
    HEALTH_PROVIDER, DbProviderHealth)

app = FastAPI(title="Libration spine", version="0.1.0")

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
    """§5.1a(iii): under an OPEN provider breaker the intake surface elevates
    the standing 911 line to a PROMINENT interstitial — a degraded
    understanding pipeline cannot be trusted to triage, so every reporter
    sees the crisis line prominently even if the tripwire missed their
    phrasing. Read from the DURABLE breaker (piece 1) — a GLOBAL table this
    owner connection may read directly, no tenant scope.

    **FAIL TOWARD OPEN (the piece-1 door's rule):** ANY error reading the
    breaker ELEVATES. A person in crisis must never miss the crisis line on
    OUR uncertainty; a spurious interstitial costs a moment, a missed one can
    cost a life. `is_open` itself fails loud (piece 1), so this catches that
    and turns it into the safe answer, never a silent "closed".
    """
    try:
        # The key is stated, not defaulted: reader and writer share the ONE
        # symbol (the piece-2 door's P1 — drift kills the signal silently).
        return DbProviderHealth(
            lambda: psycopg.connect(_dsn(), autocommit=True),
            provider=HEALTH_PROVIDER).is_open
    except Exception:  # noqa: BLE001 — uncertainty elevates, never hides
        return True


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


class ReportOut(BaseModel):
    # "queued" is the honest word when §5.0's damper defers intake under
    # flood: the submission is ON THE RECORD and will land, but it is
    # NOT yet a card — and the surface must not tell the member it is.
    disposition: Literal["admitted", "queued"]
    card_id: str | None = None
    report_id: str | None = None
    # The surface renders the §5.8 deflection on true; the seal is staged
    # at that render, not here.
    emergency_redirect: bool
    # §5.1a(iii): the provider breaker was open at submit → the surface keeps
    # the 911 line ELEVATED even if the form loaded before the outage.
    safety_line_elevated: bool = False


class DeflectionSealOut(BaseModel):
    sealed: bool
    already_sealed: bool = False


class SafetyPostureOut(BaseModel):
    # True → the surface elevates the standing 911 line to a prominent
    # interstitial (§5.1a(iii)). Independent of a report's own emergency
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
    the card carries no live deflection."""
    from fastapi import HTTPException
    tenant_id = os.environ["SPINE_TENANT_ID"]
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant_id,))
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT r.card_id, c.overlay FROM spine.reports r "
                    "JOIN spine.cards c ON c.tenant_id = r.tenant_id "
                    "AND c.card_id = r.card_id "
                    "WHERE r.tenant_id = %s AND r.report_id = %s "
                    "FOR UPDATE OF c",
                    (tenant_id, report_id))
                row = cur.fetchone()
                if row is None:
                    raise HTTPException(404, "unknown report")
                card_id, overlay = row
                if overlay != "engaged":
                    raise HTTPException(
                        409, "no live deflection on this card — sealing "
                             "it would be a false event")
                cur.execute(
                    "SELECT count(*) FROM spine.event_staging "
                    "WHERE tenant_id = %s AND card_id = %s "
                    "AND literal = 'redirect.deflection_sealed'",
                    (tenant_id, card_id))
                if cur.fetchone()[0] > 0:
                    return DeflectionSealOut(sealed=True,
                                             already_sealed=True)
                import json
                cur.execute(
                    "INSERT INTO spine.event_staging (tenant_id, card_id, "
                    "literal, payload) VALUES "
                    "(%s, %s, 'redirect.deflection_sealed', %s)",
                    (tenant_id, card_id, json.dumps({
                        "surface": "member_web",
                        "report_ref": str(report_id),
                        "_actor": {"type": "system_job",
                                   "ref": "member_web_surface"}})))
    return DeflectionSealOut(sealed=True)


@app.get("/api/console/queue", response_model=QueuePage)
def console_queue() -> QueuePage:
    """The operator's queue — this system's FIRST read path.

    Every endpoint before this one was a write. Reading is where the
    reporter shield stops being an invariant of the store and becomes an
    invariant of a projection, so the shield lives one layer below this
    function: `read_queue` runs under `spine_console_reader`, which holds
    column-level SELECT that does not include `reporter_ref`. A hand that
    widens this endpoint does not leak a reporter — it gets a permission
    error (migration 0015).
    """
    tenant_id = os.environ["SPINE_TENANT_ID"]
    with _conn() as conn:
        return read_queue(conn, tenant_id=tenant_id)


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


@app.post("/api/reports", response_model=ReportOut)
def create_report(body: ReportIn) -> ReportOut:
    tenant_id = os.environ["SPINE_TENANT_ID"]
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
                             safety_line_elevated=elevated)
        with conn.cursor() as cur:
            cur.execute("SELECT overlay FROM spine.cards WHERE card_id = %s",
                        (out["card_id"],))
            overlay = cur.fetchone()[0]
    return ReportOut(disposition="admitted", card_id=out["card_id"],
                     report_id=out["report_id"],
                     emergency_redirect=(overlay == "engaged"),
                     safety_line_elevated=elevated)


@app.get("/api/intake/safety-posture", response_model=SafetyPostureOut)
def intake_safety_posture() -> SafetyPostureOut:
    """§5.1a(iii): the intake surface reads this ON LOAD to decide whether to
    ELEVATE the standing 911 line to a prominent interstitial. True when the
    provider breaker is open — or when it cannot be read at all (fail toward
    open). A person landing on the form during an outage must see the line
    elevated immediately, before they type a word."""
    return SafetyPostureOut(elevate_safety_line=_safety_line_elevated())
