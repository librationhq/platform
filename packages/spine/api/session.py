"""THE OPERATOR SESSION SEAM — where the witnessed name becomes real.

THE HUMAN'S SEAT, arc 1 (the auth/session foundation). This module is the
answer to the covenant question the whole product turns on: *"a named human
always in the loop"* is TRUE only if the approver's name is one the SYSTEM
WITNESSED, not a string a client typed.

**WHAT IS TRUE TODAY, AND WHY IT IS NOT ENOUGH.** Three acts take a name as an
ARGUMENT the caller supplies:

  * `notify/compose.py::record_approval(..., approver_ref=...)` — the C1 door's
    F1 flagged this exact trust-the-arg boundary, and its own comment admits
    "no tenant-registry table exists yet, so membership cannot be verified
    here";
  * `notify/freeze.py::set_freeze(..., actor_ref=...)` — the gravest switch in
    the product, whose named human is whatever string the call passes
    (CLOSED at the console since R2: `console_api.py::console_throw_freeze`
    and `console_lift_freeze` feed it `operator.handle` and nothing else);
  * the console masthead drew a HARDCODED seat (§11-A14).

A signature is only as honest as the identity behind it, and an ARGUMENT is
not an identity — it is a claim. This module makes the claim checkable: an
operator signs in against the seeded directory (`spine.operators`, migration
0092), the server hands back a SIGNED session cookie, and the ACTING-PLANE
GUARD below resolves that cookie to a directory operator — never a body field.

**THE ONE INVARIANT THIS ARC EXISTS TO ESTABLISH:** an acting route carries a
session-derived witnessed operator; it may NEVER accept an operator name from
the request body. `require_operator` is the dependency that enforces it — it
reads ONLY the signed cookie and has no parameter a body could bind to, so a
route that gets its operator from `Depends(require_operator)` cannot be handed
a forged one. The AGGREGATE READS are untouched: the T0 house posture (the
queue, the ledger, the notices, the send-posture — all unauthenticated by
declared design, §6 puts SSO in Phase 2) still answers; this guard gates the
ACTING plane — and, since R3 (2026-08-12), the person-naming read
(`/escalations`), and since C2-3 (2026-08-13) the card EXPORT, whose verbatim
sealed payloads carry `member_ref` and the harmed roster. Two reads, one
guard, one reason: a person's ref is served to a witnessed seat or to nobody.

**HOW THE NEXT ARCS PLUG IN — AND BOTH HAVE NOW LANDED ON EXACTLY THIS
SHAPE.** This arc built no act; withdraw-from-approved (safety fork #1),
hold-to-sign (the approve act), the resolve act (R4a) and the freeze switch
(R2) each does exactly this and nothing more. The second sketch below is not a
prediction any more — `POST /api/console/send-posture/freeze` is the built
route's real path, and its `/lift` twin is the same body reversed:

    @router.post("/cards/{card_id}/notices/{notice_id}/withdraw")
    def withdraw(..., operator: WitnessedOperator = Depends(require_operator)):
        # the witnessed name, from the session — NOT from `body`:
        record_approval(conn, ..., approver_ref=operator.handle, reason=body.reason)

    @router.post("/send-posture/freeze")
    def throw_freeze(body, operator: WitnessedOperator = Depends(require_operator)):
        set_freeze(conn, actor_ref=operator.handle, reason=body.reason, frozen=True)

The `approver_ref` / `actor_ref` those functions take stops being a client
string and becomes `operator.handle` — a handle the login witnessed against
the directory. The functions do not change; what feeds them does. That is the
whole seam, and it is the reason this brick is laid first.

**T0, AND SAID PLAINLY. REAL SSO/IdP IS THE T1 SEAM.** The login here verifies
a per-seat SANDBOX password (bcrypt in the directory) — the SHAPE of auth real
against FICTIONAL identities. A real deployment replaces the password path with
the campus IdP (SAML/OIDC) and mints the SAME signed session on the far side of
it; nothing downstream of `require_operator` changes when it does. The signing
secret is `SPINE_SESSION_SECRET` (the founder's to set at deploy); unset, this
process signs with an EPHEMERAL per-run secret and says so — sessions then die
on restart, which is honest and safe for a sandbox and refuses to be a
forgeable hardcoded key.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import logging
import os
import secrets
import time
import uuid
from contextlib import contextmanager

import psycopg
from fastapi import APIRouter, Cookie, Depends, HTTPException, Response
from pydantic import BaseModel, ConfigDict, Field

from packages.spine.tenancy import assert_session_tenant

router = APIRouter(prefix="/api/console", tags=["console-session"])

#: The cookie the browser carries. HttpOnly (below), so page script can neither
#: read it nor forge it — the identity rides a channel JavaScript cannot touch.
SESSION_COOKIE = "spine_operator_session"

#: A shift. Long enough that an operator is not re-signing-in mid-incident,
#: short enough that a stateless token (no server-side revocation in T0 — see
#: `logout`) cannot outlive its usefulness by much.
SESSION_TTL_SECONDS = 12 * 3600

_LOG = logging.getLogger(__name__)


def _dsn() -> str:
    return os.environ["SPINE_DATABASE_URL"]


# ponytail: the same `_conn` idiom as `console_api.py` and `app.py`. Not lifted
# into a shared `api/db.py` because both of those state, in their own words,
# that the cycle-avoidance and the six-line cost make that refactor's day the
# day a THIRD module needs it. This is that third module — but lifting it is a
# diff in `console_api.py`/`app.py` (files two arcs share) for tidiness this arc
# does not need, so the note moves here and the lift stays cheap for whoever
# does need it.
@contextmanager
def _conn():
    conn = psycopg.connect(_dsn(), autocommit=True)
    try:
        # The session tenant, set once for every operator read (the console_api
        # precedent). spine.operators is FORCE-RLS: with app.tenant_id unset,
        # RLS returns EMPTY and every lookup below reads "no such operator" —
        # which for the guard fails CLOSED (no session), but `assert_session_
        # tenant` makes the cause loud instead of a mystery 401.
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (os.environ["SPINE_TENANT_ID"],))
        yield conn
    finally:
        conn.close()


# ── the signing (stdlib HMAC-SHA256; no dependency) ─────────────────────────
# A signed bearer token, not a server-side session row. The token IS the
# proof: it carries the operator id + tenant + expiry, HMAC-signed, so the
# guard verifies it with the secret alone and reads no session table. The
# directory is still the authority — the guard re-reads the operator row every
# request (below), so a disabled seat stops acting the moment `active` flips,
# token or no token.
_EPHEMERAL_SECRET: bytes | None = None


def _secret() -> bytes:
    """The HMAC key. `SPINE_SESSION_SECRET` when set (the deploy seam); an
    EPHEMERAL per-process key otherwise, announced once — never a hardcoded
    default, because a shipped default secret is a signing key anyone can
    forge against, which would defeat the one property this module exists
    for. Read from the env EVERY call (not cached) so a deploy can rotate it
    and a test can sabotage it."""
    env = os.environ.get("SPINE_SESSION_SECRET")
    if env:
        return env.encode("utf-8")
    global _EPHEMERAL_SECRET
    if _EPHEMERAL_SECRET is None:
        _EPHEMERAL_SECRET = secrets.token_bytes(32)
        _LOG.warning(
            "SPINE_SESSION_SECRET is unset — signing operator sessions with an "
            "EPHEMERAL per-process key. Sessions will not survive a restart, "
            "and this is NOT for production; set SPINE_SESSION_SECRET at deploy.")
    return _EPHEMERAL_SECRET


def _b64e(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def _b64d(txt: str) -> bytes:
    return base64.urlsafe_b64decode(txt + "=" * (-len(txt) % 4))


def _sign(msg: str) -> str:
    return _b64e(hmac.new(_secret(), msg.encode("ascii"), hashlib.sha256).digest())


def mint_token(operator_id: str, tenant_id: str, *, now: int | None = None) -> str:
    """A signed session for a witnessed operator. `msg.sig`, where `msg` is the
    base64url payload and `sig` is its HMAC — tamper either half and the guard
    refuses. Public so the login mints it and a test can drive the seam."""
    issued = int(now if now is not None else time.time())
    payload = {"op": operator_id, "tid": tenant_id,
               "iat": issued, "exp": issued + SESSION_TTL_SECONDS}
    msg = _b64e(json.dumps(payload, separators=(",", ":"),
                           sort_keys=True).encode("utf-8"))
    return f"{msg}.{_sign(msg)}"


def _verify_token(token: str) -> dict | None:
    """The signed payload, or None for anything not currently valid — a wrong
    signature, a tampered payload, a malformed token, or an expired one. None
    is the ONLY failure signal: the caller turns every None into the one flat
    401, so no distinction leaks to a client."""
    parts = token.split(".")
    if len(parts) != 2:
        return None
    msg, sig = parts
    # constant-time — a timing side channel on the signature is a slow forge.
    if not hmac.compare_digest(sig, _sign(msg)):
        return None
    try:
        payload = json.loads(_b64d(msg))
    except (ValueError, json.JSONDecodeError):
        return None
    if not isinstance(payload, dict):
        return None
    exp = payload.get("exp")
    if not isinstance(exp, (int, float)) or exp < time.time():
        return None
    return payload


# ── the witnessed identity + the acting-plane guard ─────────────────────────
class WitnessedOperator(BaseModel):
    """WHO the system will let act, resolved from the session and the directory
    — never from a request body. The `handle` is what the next arc feeds
    `record_approval`/`set_freeze` as the witnessed name."""
    operator_id: str
    handle: str
    display_name: str
    tenant_id: str
    campus: str


#: ONE refusal for every un-witnessed cause — no cookie, bad signature, expired,
#: unknown or disabled operator. A message that varied with the cause would let
#: a caller learn which operator ids or handles exist. The real reason is the
#: caller's own to know (they hold the token); the record's is logged, never
#: spoken. The status is 401 (not 403): there is no session, so the ask is to
#: establish one — and 401 without a `WWW-Authenticate` challenge is the honest
#: shape for a cookie-session console (there is no scheme to name).
_UNWITNESSED = HTTPException(
    status_code=401,
    detail="this seat has no witnessed session — an operator must sign in. "
           "This refusal does not say whether a session was absent, expired, "
           "or forged, deliberately.")


def _resolve_operator(operator_id: str, token_tenant: str) -> WitnessedOperator | None:
    """The signed operator id → a LIVE directory row, or None. The directory is
    the authority: a valid signature over a seat that has been disabled or
    removed resolves to None and the guard refuses."""
    # A token minted for another campus is not this seat's. The console is
    # bound to one tenant (SPINE_TENANT_ID, the T0 house posture); a token whose
    # `tid` is not it never reaches the row read. Checked BEFORE the connection
    # so a cross-tenant token costs nothing and cannot probe.
    tenant_id = os.environ["SPINE_TENANT_ID"]
    if token_tenant != tenant_id:
        return None
    # `op` is a signed claim, but a signed claim is not a well-formed one: an
    # `op` that is not a UUID would reach `operator_id`'s uuid column as a raw
    # `InvalidTextRepresentation` — a 500 out of the guard whose contract is
    # "None is the ONLY failure signal, turned into the one flat 401" (the
    # auth door's F1). It fails CLOSED today, but T1 SSO mints the SAME token
    # from an IdP subject that is very plausibly not a spine UUID, so it is
    # closed here at the seam that cutover lands on: a malformed op is None.
    try:
        uuid.UUID(str(operator_id))
    except (ValueError, AttributeError, TypeError):
        return None
    with _conn() as conn, conn.cursor() as cur:
        # The tenancy discipline, honored even though this is a point lookup:
        # the guard's miss already fails closed, but an unset/mismatched GUC is
        # named loudly rather than read as "no such operator".
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT o.operator_id, o.handle, o.display_name, t.display_name "
            "FROM spine.operators o "
            "JOIN spine.tenants t ON t.tenant_id = o.tenant_id "
            "WHERE o.tenant_id = %s AND o.operator_id = %s AND o.active",
            (tenant_id, operator_id))
        row = cur.fetchone()
    if row is None:
        return None
    return WitnessedOperator(operator_id=str(row[0]), handle=row[1],
                             display_name=row[2], tenant_id=tenant_id,
                             campus=row[3])


def require_operator(
    session: str | None = Cookie(default=None, alias=SESSION_COOKIE),
) -> WitnessedOperator:
    """THE ACTING-PLANE GUARD. A FastAPI dependency: the future acting routes
    declare `operator: WitnessedOperator = Depends(require_operator)` and get a
    witnessed identity or a loud 401 — never a body-supplied name.

    **THE BYPASS THIS SHAPE FORBIDS.** Its only input is the signed cookie
    (`alias=SESSION_COOKIE`). It has no parameter a request body, query, or
    path could bind to, so there is no way for a caller to pass an operator
    into it — the identity comes from the session or the request is refused.
    That is the structural half of the invariant; `test_session.py` is the
    behavioural half (a body naming another operator is ignored).
    """
    if not session:
        raise _UNWITNESSED
    payload = _verify_token(session)
    if payload is None:
        raise _UNWITNESSED
    operator = _resolve_operator(str(payload.get("op", "")),
                                 str(payload.get("tid", "")))
    if operator is None:
        raise _UNWITNESSED
    return operator


# ── the login seam + the first protected surface ────────────────────────────
class LoginIn(BaseModel):
    """The sign-in body — a handle and the seat's password. `extra="forbid"`
    so a body smuggling `operator_id`, `tenant`, or any other identity field is
    refused outright: the ONLY things the client asserts here are a handle to
    look up and a secret to prove, and the server decides everything else."""
    model_config = ConfigDict(extra="forbid")
    handle: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=1, max_length=256)


class WhoAmI(BaseModel):
    """WHO is at this seat — the answer the masthead renders. Every field is the
    server's, resolved from the session; the client asserted none of it."""
    operator_id: str
    handle: str
    display_name: str
    tenant_id: str
    #: `campus · the named seat` — the identity claim the masthead makes, stated
    #: by the server because a label about who is in the room is not the
    #: client's to compose (the §6 masthead law; the time component of the old
    #: fixture is dropped, not faked — there is no live clock in this arc).
    seat: str


def _whoami(operator: WitnessedOperator) -> WhoAmI:
    return WhoAmI(operator_id=operator.operator_id, handle=operator.handle,
                  display_name=operator.display_name,
                  tenant_id=operator.tenant_id,
                  seat=f"{operator.campus} · {operator.display_name}")


@router.post("/session/login", response_model=WhoAmI)
def login(body: LoginIn, response: Response) -> WhoAmI:
    """An operator signs in → a SIGNED session cookie → the witnessed seat.

    The password is verified IN SQL against the directory's bcrypt hash
    (`password_hash = crypt(input, password_hash)`) — the plaintext never
    leaves this request and no hash is recomputed here.

    **ANTI-ORACLE — IN THE BODY, NOT YET THE CLOCK (the auth door's F2, named
    not silenced).** The refusal is one BYTE-IDENTICAL sentence whether the
    handle is unknown, the seat is disabled, or the password is wrong — a
    varying *answer* is a directory of every seat, and that channel is closed.
    But `crypt()` runs only for a row that already matched handle+active, so an
    unknown handle skips bcrypt and answers ~6-10ms faster: the *latency* still
    distinguishes a real seat from a phantom. At T0 this reveals nothing — the
    three handles and the one password are published in 0092 behind the SANDBOX
    marker — and the whole password path DISSOLVES at the T1 SSO cutover, which
    is why the fix is this honest scope + the flag (§11) rather than constant-
    work bolted onto a doomed path. THE FLAG THE CUTOVER MUST CARRY: SSO must
    not reintroduce a skip-work-on-unknown-subject timing oracle. On
    success the cookie is set HttpOnly + SameSite=strict (page script cannot
    read or forge it; it does not ride a cross-site request, which is the
    acting plane's CSRF floor). `Secure` is owed at the HTTPS deploy seam — a
    T0 http sandbox cannot set it without dropping the cookie, and SameSite +
    HttpOnly carry the sandbox until then.
    """
    tenant_id = os.environ["SPINE_TENANT_ID"]
    with _conn() as conn, conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT o.operator_id, o.handle, o.display_name, t.display_name "
            "FROM spine.operators o "
            "JOIN spine.tenants t ON t.tenant_id = o.tenant_id "
            "WHERE o.tenant_id = %s AND o.handle = %s AND o.active "
            "AND o.password_hash = crypt(%s, o.password_hash)",
            (tenant_id, body.handle, body.password))
        row = cur.fetchone()
    if row is None:
        raise HTTPException(
            status_code=401,
            detail="sign-in refused — the handle and password did not match "
                   "an active seat. This refusal does not say which was "
                   "wrong, deliberately.")
    operator = WitnessedOperator(operator_id=str(row[0]), handle=row[1],
                                 display_name=row[2], tenant_id=tenant_id,
                                 campus=row[3])
    response.set_cookie(
        SESSION_COOKIE, mint_token(operator.operator_id, tenant_id),
        max_age=SESSION_TTL_SECONDS, httponly=True, samesite="strict",
        secure=False, path="/")
    return _whoami(operator)


@router.get("/session/whoami", response_model=WhoAmI)
def whoami(operator: WitnessedOperator = Depends(require_operator)) -> WhoAmI:
    """The first surface behind the acting-plane guard — proof of the seam end
    to end. It takes NO body and NO query: the answer is the session's operator,
    resolved from the signed cookie against the directory, and a client cannot
    ask it to be anyone else. Refuses 401 (the flat refusal) without a session.
    """
    return _whoami(operator)


@router.post("/session/logout")
def logout(response: Response) -> dict:
    """Drop the session cookie. T0 is STATELESS — the token carries its own
    expiry and there is no server-side session store, so this clears the
    browser's copy and nothing more; a token already copied elsewhere stays
    valid until it expires. Server-side revocation (a session store, or a
    short TTL + refresh) is the T1 seam, named here rather than implied."""
    response.delete_cookie(SESSION_COOKIE, path="/")
    return {"signed_out": True}
