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
# then the API accepts an explicit reporter_ref and the tier law holds
# (tier is provenance, never a verdict).
import os
import uuid
from contextlib import contextmanager
from datetime import datetime
from typing import Any, Literal

import psycopg
from fastapi import FastAPI
from pydantic import BaseModel, Field

from packages.spine.intake.intake import intake_report

app = FastAPI(title="Libration spine", version="0.1.0")


def _dsn() -> str:
    return os.environ["SPINE_DATABASE_URL"]


@contextmanager
def _conn():
    conn = psycopg.connect(_dsn(), autocommit=True)
    try:
        yield conn
    finally:
        conn.close()


class ReportIn(BaseModel):
    source_channel: Literal[
        "member_web", "operator_console", "coordinator_relay",
        "campus_email", "outage_page", "perception_self_report"]
    reporter_ref: str | None = None
    verification_tier: Literal[
        "authenticated_member", "operator", "coordinator_relay",
        "email_domain_verified", "unverified"]
    content_text: str = Field(min_length=1, max_length=20_000)
    occurred_at: datetime | None = None
    provenance: dict[str, Any]


class ReportOut(BaseModel):
    card_id: str
    report_id: str
    # The surface renders the §5.8 deflection on true; the seal is staged
    # at that render, not here.
    emergency_redirect: bool


class DeflectionSealOut(BaseModel):
    sealed: bool
    already_sealed: bool = False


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


@app.post("/api/reports", response_model=ReportOut)
def create_report(body: ReportIn) -> ReportOut:
    tenant_id = os.environ["SPINE_TENANT_ID"]
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant_id,))
        out = intake_report(
            conn, tenant_id=tenant_id,
            source_channel=body.source_channel,
            reporter_ref=body.reporter_ref,
            verification_tier=body.verification_tier,
            content_text=body.content_text,
            occurred_at=body.occurred_at,
            provenance=body.provenance)
        with conn.cursor() as cur:
            cur.execute("SELECT overlay FROM spine.cards WHERE card_id = %s",
                        (out["card_id"],))
            overlay = cur.fetchone()[0]
    return ReportOut(card_id=out["card_id"], report_id=out["report_id"],
                     emergency_redirect=(overlay == "engaged"))
