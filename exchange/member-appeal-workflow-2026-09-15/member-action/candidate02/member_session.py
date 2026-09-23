"""Prospective member identity; fictional local login, no operator authority.

The bearer is a random cookie; only its digest is stored. Every resolution
reads the durable session and current directory together. Public UUID scope
fields are labels, never authentication. No enrollment or IdP crossing lives
here. Local passwords are permitted only on synthetic tenants with SSO off.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import secrets
from uuid import UUID

import psycopg
from fastapi import APIRouter, Cookie, Depends, HTTPException, Request, Response
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

from packages.spine.api import oidc
from packages.spine.api.db import tenant_connection
from packages.spine.tenancy import assert_tenant_transaction

router = APIRouter(prefix="/api/member/session", tags=["member-session"])
SESSION_COOKIE = "spine_member_session"
SESSION_TTL_SECONDS = 12 * 3600  # Prototype duration; no future-user policy claim.
_TOKEN = re.compile(r"[A-Za-z0-9_-]{43}")
_UNVERIFIED = "A current member session is required."
_UNAVAILABLE = "Member session service is unavailable. Try again."


class WhoAmI(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")
    tenant_id: UUID
    member_id: UUID
    session_id: UUID
    display_name: str


class SessionContext(BaseModel):
    tenant_id: UUID
    member: WhoAmI | None


class LoginIn(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    handle: str = Field(min_length=1, max_length=64, pattern=r"^[!-~]+$")
    password: str = Field(min_length=1, max_length=72, repr=False)

    @field_validator("password")
    @classmethod
    def password_bytes(cls, value):
        # bcrypt consumes at most 72 bytes. Never silently truncate a secret.
        if len(value.encode("utf-8")) > 72 or "\x00" in value:
            raise ValueError("Invalid password input.")
        return value


async def _login_body(request: Request) -> LoginIn:
    # Avoid FastAPI's default validation detail echoing credential input.
    _same_origin(request)
    if request.headers.get("content-type", "").split(";", 1)[0].strip().lower() != "application/json":
        raise HTTPException(422, "Provide a valid handle and password.")
    chunks = bytearray()
    async for chunk in request.stream():
        chunks.extend(chunk)
        if len(chunks) > 2048:
            raise HTTPException(422, "Provide a valid handle and password.")
    try:
        return LoginIn.model_validate(json.loads(chunks))
    except (ValueError, UnicodeError, ValidationError):
        raise HTTPException(422, "Provide a valid handle and password.") from None


def _same_origin(request: Request) -> None:
    # SameSite covers cross-site cookies, while this also refuses a browser
    # POST from another origin on the same site. Non-browser clients may omit
    # Origin; the header is a CSRF restraint, never an authentication factor.
    origin = request.headers.get("origin")
    if origin is not None and origin != f"{request.url.scheme}://{request.url.netloc}":
        raise HTTPException(403, "Use the member sign-in page on this origin.")


def _tenant() -> str:
    try:
        return str(UUID(os.environ["SPINE_TENANT_ID"]))
    except (KeyError, ValueError):
        raise HTTPException(503, _UNAVAILABLE) from None


def _digest(token: str | None) -> bytes | None:
    return (hashlib.sha256(token.encode("ascii")).digest()
            if isinstance(token, str) and _TOKEN.fullmatch(token) else None)


def _scope(row, tenant_id: str) -> WhoAmI:
    return WhoAmI(tenant_id=UUID(tenant_id), member_id=row[0],
                  session_id=row[1], display_name=row[2])


def member_in_transaction(conn, *, tenant_id: str, token: str | None) -> WhoAmI | None:
    """Reuse inside a caller-owned report transaction when that seam lands.

Absent cookie is the only anonymous case. Present-but-invalid credentials
refuse. The caller owns HTTP mapping for database/transaction failures.
This read authenticates at its statement snapshot; it does not lock a member
for later actions or authorize any operator act.
"""
    with conn.cursor() as cur:
        assert_tenant_transaction(cur, tenant_id)
        if token is None:
            return None
        digest = _digest(token)
        if digest is None:
            raise HTTPException(401, _UNVERIFIED)
        cur.execute(
            "SELECT m.member_id,s.session_id,m.display_name "
            "FROM spine.member_sessions s JOIN spine.members m "
            "ON m.tenant_id=s.tenant_id AND m.member_id=s.member_id "
            "WHERE s.tenant_id=%s AND s.token_digest=%s "
            "AND s.revoked_at IS NULL AND s.expires_at>clock_timestamp() "
            "AND m.active",
            (tenant_id, digest))
        row = cur.fetchone()
    if row is None:
        raise HTTPException(401, _UNVERIFIED)
    return _scope(row, tenant_id)


def member_for_action(conn, *, tenant_id: str, token: str | None) -> WhoAmI:
    """Authenticate and fence one short mutation in the caller's transaction.

Lock the member before the session. Both SHARE locks last until transaction end
or rollback of a containing savepoint; discard this admission after rollback.
Revocation and directory changes either precede admission and are observed, or
wait for the locks to release. Check expiry after all lock waits; wall-clock
expiry itself cannot be locked. Call immediately before local writes, with no
intervening external work, and again after rollback or substantial intervening
work. This grants identity only, never object or operator authority.
No transaction, commit, cookie change or HTTP response is owned by this helper.
"""
    with conn.cursor() as cur:
        assert_tenant_transaction(cur, tenant_id)
        digest = _digest(token)
        if digest is None:
            raise HTTPException(401, _UNVERIFIED)
        # The first read locates the immutable identity; it grants no authority.
        cur.execute(
            "SELECT member_id,session_id FROM spine.member_sessions "
            "WHERE tenant_id=%s AND token_digest=%s",
            (tenant_id, digest))
        located = cur.fetchone()
        if located is None:
            raise HTTPException(401, _UNVERIFIED)
        member_id, session_id = located
        cur.execute(
            "SELECT active,display_name FROM spine.members "
            "WHERE tenant_id=%s AND member_id=%s FOR SHARE",
            (tenant_id, member_id))
        member = cur.fetchone()
        if member is None or not member[0]:
            raise HTTPException(401, _UNVERIFIED)
        cur.execute(
            "SELECT session_id FROM spine.member_sessions "
            "WHERE tenant_id=%s AND member_id=%s AND session_id=%s "
            "AND token_digest=%s FOR SHARE",
            (tenant_id, member_id, session_id, digest))
        if cur.fetchone() is None:
            raise HTTPException(401, _UNVERIFIED)
        # This statement starts after the locks were acquired, including waits.
        cur.execute(
            "SELECT revoked_at IS NULL AND expires_at>clock_timestamp() "
            "FROM spine.member_sessions WHERE tenant_id=%s AND session_id=%s "
            "AND member_id=%s AND token_digest=%s",
            (tenant_id, session_id, member_id, digest))
        current = cur.fetchone()
        if current is None or not current[0]:
            raise HTTPException(401, _UNVERIFIED)
        return _scope((member_id, session_id, member[1]), tenant_id)


def optional_member(
    token: str | None = Cookie(default=None, alias=SESSION_COOKIE),
) -> WhoAmI | None:
    """Missing cookie → None; presented invalid cookie → 401; outage → 503."""
    if token is None:
        return None
    if _digest(token) is None:
        raise HTTPException(401, _UNVERIFIED)
    tenant_id = _tenant()
    try:
        with tenant_connection(tenant_id) as conn:
            member = member_in_transaction(conn, tenant_id=tenant_id, token=token)
        return member
    except (psycopg.Error, ValueError, KeyError):
        raise HTTPException(503, _UNAVAILABLE) from None


def require_member(member: WhoAmI | None = Depends(optional_member)) -> WhoAmI:
    if member is None:
        raise HTTPException(401, _UNVERIFIED)
    return member


def _cookie(response: Response, token: str, *, max_age: int):
    # Host-only, TLS-only, and inaccessible to page script. Deployment must
    # provide HTTPS (or a browser's trustworthy localhost treatment).
    response.set_cookie(SESSION_COOKIE, token, max_age=max_age, path="/",
                        secure=True, httponly=True, samesite="strict")


@router.post("/login", response_model=WhoAmI)
def login(response: Response, body: LoginIn = Depends(_login_body)) -> WhoAmI:
    if oidc.provider() is not None or oidc.required():
        raise HTTPException(503, "Local member sign-in is disabled while SSO is configured or required.")
    tenant_id = _tenant()
    token = secrets.token_urlsafe(32)
    try:
        with tenant_connection(tenant_id) as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT m.member_id,m.display_name FROM spine.members m "
                "JOIN spine.tenants t ON t.tenant_id=m.tenant_id "
                "WHERE m.tenant_id=%s AND m.handle=%s AND m.active "
                "AND m.identity_namespace='synthetic-local' AND t.synthetic "
                "AND m.password_hash=crypt(%s,m.password_hash)",
                (tenant_id, body.handle, body.password))
            row = cur.fetchone()
            if row is None:
                raise HTTPException(401, "Member sign-in was refused.")
            cur.execute(
                "INSERT INTO spine.member_sessions (tenant_id,member_id,token_digest,expires_at) "
                "VALUES (%s,%s,%s,clock_timestamp()+(%s * interval '1 second')) RETURNING session_id",
                (tenant_id, row[0], _digest(token), SESSION_TTL_SECONDS))
            identity = _scope((row[0], cur.fetchone()[0], row[1]), tenant_id)
        # The token reaches the browser only after the owned COMMIT succeeds.
    except (psycopg.Error, ValueError, KeyError):
        raise HTTPException(503, _UNAVAILABLE) from None
    _cookie(response, token, max_age=SESSION_TTL_SECONDS)
    response.headers["Cache-Control"] = "no-store"
    return identity


@router.get("/whoami", response_model=WhoAmI)
def whoami(response: Response, member: WhoAmI = Depends(require_member)) -> WhoAmI:
    response.headers["Cache-Control"] = "no-store"
    return member


@router.get("/context", response_model=SessionContext)
def context(response: Response, member: WhoAmI | None = Depends(optional_member)) -> SessionContext:
    tenant_id = _tenant()
    if member is None:
        try:
            with tenant_connection(tenant_id) as conn:
                if conn.execute("SELECT 1 FROM spine.tenants WHERE tenant_id=%s", (tenant_id,)).fetchone() is None:
                    raise HTTPException(503, _UNAVAILABLE)
        except (psycopg.Error, ValueError, KeyError):
            raise HTTPException(503, _UNAVAILABLE) from None
    response.headers["Cache-Control"] = "no-store"
    return SessionContext(tenant_id=UUID(tenant_id), member=member)


@router.post("/logout")
def logout(request: Request, response: Response, token: str | None = Cookie(default=None, alias=SESSION_COOKIE)) -> dict:
    _same_origin(request)
    digest = _digest(token)
    if digest is not None:
        tenant_id = _tenant()
        try:
            with tenant_connection(tenant_id) as conn:
                conn.execute("UPDATE spine.member_sessions SET revoked_at=clock_timestamp() "
                             "WHERE tenant_id=%s AND token_digest=%s AND revoked_at IS NULL",
                             (tenant_id, digest))
        except (psycopg.Error, ValueError, KeyError):
            raise HTTPException(503, _UNAVAILABLE) from None
    # Missing/malformed tokens could never authenticate. Otherwise this line
    # is reached only after the specific token's durable revocation commit.
    _cookie(response, "", max_age=0)
    response.headers["Cache-Control"] = "no-store"
    return {"logged_out": True}
