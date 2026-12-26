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
a forged one. ~~The OPEN READS are untouched: the T0 house posture (the
queue, the notices, the send-posture — unauthenticated by
declared design, §6 puts SSO in Phase 2) still answers~~ — retired
2026-11-24 (#534): ruling 213 (2026-10-01) put EVERY console read behind this
guard, and the four sign-in doors (login, logout, the OIDC start and
callback) are the only console routes that answer without a session. Before
that ruling this guard gated the ACTING plane — and, since R3 (2026-08-12),
the person-naming read
(`/escalations`), since C2-3 (2026-08-13) the card EXPORT (verbatim sealed
payloads carry `member_ref` and the harmed roster), and since the reckoning's
reporter-shield ruling (2026-08-27) the card LEDGER, whose entries carry the
reporter's own `actor_ref`.

**~~"A PERSON'S REF IS SERVED TO A WITNESSED SEAT OR TO NOBODY."~~ THAT
SENTENCE STOOD HERE AND WAS FALSE — RETIRED 2026-08-21 (the re-door's WAVE-2
F-01), and retired rather than deleted because a reader who remembers it
needs to meet the correction.** It read as an ABSOLUTE ACROSS THE ROUTER; it
was true of the two reads it was written beside and of nothing else. MEASURED
COOKIELESS, on main, at 4d41ebc:

    GET /api/console/queue                 → 200, ungated (app.py:358); it
                                             serves card_id
    GET /api/console/cards/<card_id>/ledger→ 200, ungated (console_api.py:716);
                                             its entries carry `actor_ref`,
                                             and for a `report.received` that
                                             actor IS THE REPORTER — their own
                                             phone number or address, written
                                             by `intake.py:141`
                                             (`_actor {type: human, ref:
                                             reporter_ref}`), popped into
                                             `spine.events.actor_ref` by
                                             `fold.py`, served by
                                             `ledger.py:245`.

So a caller with no session read a card id off the open queue and got a
person's contact back from the open ledger, in two hops — the leak the
reckoning found, and the founder ruled the ledger gated on 2026-08-27. The
ledger line above is the measurement as it stood at 4d41ebc, kept so the
correction meets a reader who remembers it.

**WHAT IS TRUE INSTEAD, IN THE SCOPE THAT EARNED IT.** Three acts closed the
person-naming reads: R3 (2026-08-12) `/escalations`, C2-3 (2026-08-13) the
EXPORT (sealed payloads verbatim — `member_ref` and the harmed roster), and
the reckoning's reporter-shield ruling (2026-08-27) the LEDGER (its entries'
`actor_ref`, the reporter's own contact). All three are served to a witnessed
seat or to nobody; that absolute is theirs.

**~~THE QUEUE STAYS OPEN BY DECLARED POSTURE, NOT BY OVERSIGHT.~~ THE QUEUE
IS GATED (ruling 213, landed 2026-11-24, #534); the paragraph that argued for
its openness is kept below, struck in sense, because it measured what the
queue serves and that measurement still stands.** T0's house
posture is that the queue stays open (§6; `console/escalation_read.py` records
the same posture beside its own gate) and this repo is a sandbox on fictional
data. The queue serves, from `console.queue`, the shield's own projection
(0015/0017), every field `console/queue.py::QueueRow` names — among them the
`card_id`, the card's states, the `report_id`, and the report's own words in
`content_text` (null where the report is elevated) — and never an
`actor_ref`, so hop 1 of the retired measured path carries no reporter's
ref. It does carry a member's words to a caller with no session: the
capability ledger's J-all.privacy row states that exposure (Q-13).
(~~"The queue serves only `card_id` from `console.queue`, the shield's own
projection (0015/0017) — never an `actor_ref` — so hop 1 of the retired
measured path carries no identity."~~ — RETIRED 2026-09-26, old words kept:
the queue serves `report_id` and `content_text` beside the `card_id`.)
`test_console_ledger.py::
test_the_LEDGER_REFUSES_without_a_session_and_NAMES_NOBODY` is the event that
re-graded the pin — loudly, never a quiet green.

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

**THE T1 CROSSING IS BUILT — AND IT MOVED EXACTLY ONE MOMENT (ARC-η).** This
docstring used to say *"a real deployment replaces the password path with the
campus IdP … nothing downstream of `require_operator` changes when it does."*
That sentence is now machinery, on the founder's ruling **C3-1c (THE THIRD
COUNCIL, 2026-08-13)**: *"T1 CROSSING GO — REAL IdP … OIDC authorization-code,
the IdP replaces only the password check — the operator DIRECTORY stays the
authority and the witnessed-seat architecture stands unchanged."*

**WHAT CHANGED, MEASURED AND EXHAUSTIVE: the authentication moment, and
nothing else.** `mint_token`, `_verify_token`, `SESSION_COOKIE`, the cookie's
name, `require_operator`, `WitnessedOperator`, `whoami` and `logout` are
untouched, and every acting route behind `Depends(require_operator)` with them.
**THE EDITS THAT ARE NOT NOTHING, SAID RATHER THAN GLOSSED:** `_resolve_operator`
and `login` now build their row read from the shared `_SEAT_SELECT` +
`_witnessed` instead of each spelling the same four columns (three doors, one
read — a mechanical dedup with no predicate moved); the session cookie's
`secure` flag follows the request's scheme instead of a hardcoded `False`
(`_set_session_cookie`), curing a residual this docstring already owed; and
`_verify_token`'s signature compare goes through `oidc.ct_eq` so a non-ASCII
cookie can no longer raise a 500 out of the guard that fronts the whole acting
plane (the auth panel's F1). Two doors now open onto the same corridor:

    POST /session/login          → bcrypt against the directory  (T0 sandbox)
    GET  /session/oidc/callback  → an ID token from the campus IdP (T1)

and both end in the identical line — `mint_token(operator.operator_id,
tenant_id)` over a row `spine.operators` returned. **The session token never
carries an IdP subject.** The subject is exchanged for a SEAT once, at the
callback, and what rides the cookie afterwards is the spine's own
`operator_id`; so the directory is still re-read on every single request and a
seat disabled mid-shift stops acting exactly as before. (Since issue #602 a
random session id, `sid`, rides beside `op`: it names the session, never the
person, and the directory stays the authority on who may act.)

**THE DIRECTORY DECIDES, THE IdP ONLY ASSERTS.** A validated token proves who
a person is; it does not grant anything. The callback looks the subject up in
`spine.operators.oidc_subject` (migration 0099) and **an identity with no row
is refused flatly and provisions NOTHING** — a seat is a founder/institutional
act, and a machine that seats its own operators has repealed the covenant this
module exists to keep.

**THE POSTURE SWITCH IS THE ENVIRONMENT, AND IT IS HONEST IN BOTH POSITIONS.**
`oidc.provider()` reads `SPINE_OIDC_ISSUER` + `SPINE_OIDC_CLIENT_ID` +
`SPINE_OIDC_CLIENT_SECRET` (all three or none) on every call:

  * **UNCONFIGURED — which is this whole tree today** — the T0 sandbox
    password stands with its honest non-production label, and the crossing's
    two routes answer *"no identity provider is configured"* rather than
    pretending. (A provider that IS configured and cannot be reached gets its
    own sentence: pretending an outage is a posture would be the same lie in
    the other direction.) No real IdP is reachable from any test: the socket
    tripwire in `packages/spine/tests/__init__.py` refuses every non-loopback
    connect.
  * **CONFIGURED** — the sandbox password is RETIRED: `login` refuses **410**
    with a sentence naming the crossing and the door that replaced it, before
    it touches the database, and the refusal is byte-identical for a correct
    password, a wrong one and an unknown handle (so a closed door is not a
    directory either).

The signing secret is `SPINE_SESSION_SECRET` (the founder's to set at deploy);
unset, this process signs with an EPHEMERAL per-run secret and says so —
sessions then die on restart, which is honest and safe for a sandbox and
refuses to be a forgeable hardcoded key. A value with no visible character is
unset too, with its own line (issue #1018). The IdP's client secret obeys the
same law: it lives in the environment, never in a committed file, and no value
of it appears anywhere in this tree.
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
from fastapi import APIRouter, Cookie, Depends, HTTPException, Request, Response
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, ConfigDict, Field, field_validator

from packages.spine.api import oidc
from packages.spine.api.connect_bound import (
    SEND_SECONDS, connect_bound, connect_wait)
from packages.spine.reasons import (
    has_visible_character,
    is_visible_single_line,
    require_canonical_uuid,
)
from packages.spine.tenancy import assert_session_tenant

router = APIRouter(prefix="/api/console", tags=["console-session"])

#: The cookie the browser carries. HttpOnly (below), so page script can neither
#: read it nor forge it — the identity rides a channel JavaScript cannot touch.
SESSION_COOKIE = "spine_operator_session"

#: A shift. Long enough that an operator is not re-signing-in mid-incident,
#: short enough that a token nobody signed out of cannot outlive its
#: usefulness by much. A signed-out one ends at once (`logout`, issue #602).
SESSION_TTL_SECONDS = 12 * 3600

#: THE CROSSING'S OWN COOKIE — the `state` and `nonce` of ONE sign-in attempt,
#: signed with the same key as the session and carrying nothing else. It is
#: separate from the session cookie because it is not an identity: it is a
#: browser proving that the callback landing on it is the one IT started.
OIDC_FLOW_COOKIE = "spine_oidc_flow"

#: Long enough for a person to type a campus password and answer an MFA
#: prompt; short enough that an abandoned attempt is not a standing invitation.
OIDC_FLOW_TTL_SECONDS = 600

#: The path the operator is returned to once the crossing succeeds.
OIDC_LANDING = "/console"

_LOG = logging.getLogger(__name__)


def _dsn() -> str:
    return os.environ["SPINE_DATABASE_URL"]


def _require_exact_uuid_str(value: object, *, field: str) -> str:
    """Require an exact primitive `str` PostgreSQL UUID and return canonical
    lowercase hyphenated text. Rejects `uuid.UUID` (including uninitialized or
    forged `object.__new__(uuid.UUID)`), subclasses, and non-`str` values
    BEFORE calling `require_canonical_uuid` so hostile `__repr__` or `.int`
    cannot raise or smuggle non-UUID strings into SQL, and never reflects raw
    untrusted string values in raised `ValueError` messages (#3625, #3627)."""
    if type(value) is not str:
        raise ValueError(f"{field} must be a plain UUID string")
    try:
        return require_canonical_uuid(value, field=field)
    except ValueError:
        raise ValueError(
            f"{field} must be a valid UUID (hyphenated, 32-hex, or braced)"
        ) from None


def _optional_exact_uuid_str(value: object, *, field: str) -> str | None:
    """Return canonical lowercase hyphenated UUID text when `value` is an exact
    primitive `str` PostgreSQL UUID; otherwise `None` without calling `repr()`
    or touching `uuid.UUID` attributes (#3625, #3627)."""
    if type(value) is not str:
        return None
    try:
        return require_canonical_uuid(value, field=field)
    except ValueError:
        return None


def _env_tenant_id() -> str:
    """Read and canonicalize `SPINE_TENANT_ID` as an exact primitive `str`
    UUID before any SQL, GUC, or comparison (#3286)."""
    raw = os.environ["SPINE_TENANT_ID"]
    if type(raw) is not str:
        raise ValueError("SPINE_TENANT_ID must be a plain UUID string")
    return _require_exact_uuid_str(raw, field="tenant_id")


# ponytail: the same `_conn` idiom as `console_api.py` and `app.py`. Not lifted
# into a shared `api/db.py` because both of those state, in their own words,
# that the cycle-avoidance and the six-line cost make that refactor's day the
# day a THIRD module needs it. This is that third module — but lifting it is a
# diff in `console_api.py`/`app.py` (files two arcs share) for tidiness this arc
# does not need, so the note moves here and the lift stays cheap for whoever
# does need it.
@contextmanager
def _conn():
    tenant_id = _env_tenant_id()
    # A caller nobody is watching asks for psycopg's own wait: `connect_wait(None)`.
    bound = {"connect_timeout": SEND_SECONDS} if connect_bound(_dsn()) else {}
    conn = psycopg.connect(_dsn(), autocommit=True, **bound)
    try:
        # The session tenant, set once for every operator read (the console_api
        # precedent). ~~"spine.operators is FORCE-RLS: with app.tenant_id
        # unset, RLS returns EMPTY and every lookup below reads 'no such
        # operator' — which for the guard fails CLOSED (no session)"~~ —
        # RETIRED 2026-08-21 (the re-door's quarantine F-2): this connection
        # is `postgres` (rolsuper/rolbypassrls), so RLS does not bind and an
        # unset GUC empties nothing. "Fails CLOSED" was the dangerous half —
        # it read as a second belt that is not there. The lookup is scoped by
        # `WHERE o.tenant_id = %s` (`_SEAT_SELECT`) against SPINE_TENANT_ID —
        # THE SAME env var this line sets the GUC from, so, exactly as the
        # export route says of its own identical construction, the guard's
        # MISMATCH branch is unreachable here. What it still catches is a
        # MALFORMED `SPINE_TENANT_ID`: `spine.current_tenant()` casts the GUC
        # to uuid, the cast raises, and the refusal NAMES `app.tenant_id`
        # instead of arriving as a mystery 401.
        # (This comment first cited `_OPERATOR`, a constant that has never
        # existed in this file, and claimed a check that cannot fire here —
        # a cure re-creating the defect it was curing. Corrected 2026-08-21
        # in the open, on the door's limb.)
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant_id,))
        yield conn
    finally:
        conn.close()


# ── the signing (stdlib HMAC-SHA256; no dependency) ─────────────────────────
# A signed bearer token. The token IS the proof: it carries the operator id +
# tenant + expiry + a random session id (`sid`), HMAC-signed, so the guard
# verifies it with the secret alone. ~~"and reads no session table"~~ —
# retired 2026-11-26 (issue #602): the guard also reads
# `spine.operator_session_ends`, where `logout` records a session's end, and
# refuses a token whose `sid` is there. Only ENDED sessions have a row; a live
# one is still the token alone. The directory is still the authority — the
# guard re-reads the operator row every request (below), so a disabled seat
# stops acting the moment `active` flips, token or no token.
_EPHEMERAL_SECRET: bytes | None = None

#: (2026-11-30, issue #1018) The one line for a value with no visible
#: character. It names the variable and no character of the value.
_BLANK_SECRET_WARNING = (
    "SPINE_SESSION_SECRET is set but has no visible character, so it is "
    "treated as unset — signing operator sessions with an EPHEMERAL "
    "per-process key. Sessions will not survive a restart, and this is NOT "
    "for production; set SPINE_SESSION_SECRET at deploy.")
_BLANK_SECRET_WARNED = False


def _secret() -> bytes:
    """The HMAC key. `SPINE_SESSION_SECRET` when set (the deploy seam); an
    EPHEMERAL per-process key otherwise, announced once — never a hardcoded
    default, because a shipped default secret is a signing key anyone can
    forge against, which would defeat the one property this module exists
    for. Read from the env EVERY call (not cached) so a deploy can rotate it
    and a test can sabotage it.

    (2026-11-30, issue #1018) A value with no visible character (white space
    or invisible characters only: `reasons.has_visible_character`, the
    tree's one emptiness gate) is treated exactly as an unset one: the same
    ephemeral key, announced once by its own line instead of the unset one.
    ~~`if env:`~~ took it as the key, so anyone who guessed the secret was
    blank could sign a seat's cookie and a member's receipt. A value with a
    visible character is the key byte for byte, as before."""
    env = os.environ.get("SPINE_SESSION_SECRET")
    if has_visible_character(env):
        return env.encode("utf-8")
    global _EPHEMERAL_SECRET, _BLANK_SECRET_WARNED
    if env and not _BLANK_SECRET_WARNED:
        _BLANK_SECRET_WARNED = True
        _LOG.warning(_BLANK_SECRET_WARNING)
    if _EPHEMERAL_SECRET is None:
        _EPHEMERAL_SECRET = secrets.token_bytes(32)
        if not env:
            _LOG.warning(
                "SPINE_SESSION_SECRET is unset — signing operator sessions "
                "with an EPHEMERAL per-process key. Sessions will not survive "
                "a restart, and this is NOT for production; set "
                "SPINE_SESSION_SECRET at deploy.")
    return _EPHEMERAL_SECRET


def _b64e(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def _b64d(txt: str) -> bytes:
    if type(txt) is not str:
        raise ValueError("base64url input must be str")
    return base64.urlsafe_b64decode(txt + "=" * (-len(txt) % 4))


def _sign(msg: str) -> str:
    if type(msg) is not str:
        raise ValueError("signed message must be str")
    return _b64e(hmac.new(_secret(), msg.encode("ascii"), hashlib.sha256).digest())


#: Upper bound for `now` timestamps in signed tokens (ISO-8601 year 9999 minus
#: the session TTL so `iat` and `exp` stay bounded 12-digit integers safe for
#: `int_max_str_digits` and PostgreSQL `to_timestamp`).
_MAX_TOKEN_EPOCH_SECONDS = 253_402_300_799 - SESSION_TTL_SECONDS


def _require_token_claim_str(value: object, *, field: str) -> str:
    """Require an exact non-empty single-line storable `str` for a signed token
    claim (refusing `str` subclasses, NUL bytes, lone surrogates, controls,
    newlines, bidi controls, and invisible-only values) without echoing raw
    values in raised errors (#3721)."""
    if type(value) is not str:
        raise ValueError(f"{field} must be a plain string")
    storable_text(value)
    if not is_visible_single_line(value):
        raise ValueError(f"{field} must be a non-empty single-line string")
    return value


def _require_epoch_now(now: int | float | None) -> int:
    """Validate an exact finite non-`bool` non-negative epoch timestamp within
    `[0, _MAX_TOKEN_EPOCH_SECONDS]` and return `int(value)` (#3721)."""
    raw = time.time() if now is None else now
    if not oidc._is_finite_number(raw):
        raise ValueError("now must be a finite int or float timestamp")
    if raw < 0 or raw > _MAX_TOKEN_EPOCH_SECONDS:
        raise ValueError("now must be a non-negative epoch timestamp within range")
    return int(raw)


def mint_token(operator_id: str, tenant_id: str, *, now: int | None = None) -> str:
    """A signed session for a witnessed operator. `msg.sig`, where `msg` is the
    base64url payload and `sig` is its HMAC — tamper either half and the guard
    refuses. Public so the login mints it and a test can drive the seam.

    `sid` is a fresh random id for THIS session (issue #602): two sign-ins of
    one seat are two sessions, and `logout` ends only the one it is handed.
    It names no person."""
    clean_op = _require_token_claim_str(operator_id, field="operator_id")
    clean_tid = _require_token_claim_str(tenant_id, field="tenant_id")
    issued = _require_epoch_now(now)
    payload = {"op": clean_op, "tid": clean_tid, "sid": str(uuid.uuid4()),
               "iat": issued, "exp": issued + SESSION_TTL_SECONDS}
    msg = _b64e(json.dumps(payload, separators=(",", ":"),
                           sort_keys=True, allow_nan=False).encode("utf-8"))
    return f"{msg}.{_sign(msg)}"


def _verify_token(token: str) -> dict | None:
    """The signed payload, or None for anything not currently valid — a wrong
    signature, a tampered payload, a malformed token, or an expired one. None
    is the ONLY failure signal: the caller turns every None into the one flat
    401, so no distinction leaks to a client."""
    if type(token) is not str:
        return None
    parts = token.split(".")
    if len(parts) != 2:
        return None
    msg, sig = parts
    if type(msg) is not str or type(sig) is not str:
        return None
    # Starlette decodes HTTP Cookie headers as latin-1, so an attacker can put
    # non-ASCII bytes in `msg`; `_sign(msg)` encodes as ASCII and would raise
    # UnicodeEncodeError -> 500 instead of returning None -> flat 401.
    if not msg.isascii():
        return None
    # Constant-time — a timing side channel on the signature is a slow forge —
    # AND via `oidc.ct_eq`, which compares BYTES so a non-ASCII `sig` (an
    # attacker controls the cookie) cannot raise TypeError → 500 out of the
    # guard that fronts the whole acting plane (the auth panel's F1, one of
    # three sites fixed by the one helper).
    if not oidc.ct_eq(sig, _sign(msg)):
        return None
    try:
        payload = oidc._loads_strict_json(_b64d(msg))
    except (ValueError, json.JSONDecodeError):
        return None
    if type(payload) is not dict:
        return None
    exp = payload.get("exp")
    if not oidc._is_finite_number(exp) or exp < time.time():
        return None
    return payload


def _mint_flow(state: str, nonce: str, *, now: int | None = None) -> str:
    """One sign-in attempt's `state` and `nonce`, signed into the browser's own
    cookie — the same `msg.sig` shape as the session, so the crossing needs no
    server-side store and no second signer.

    **THE `t` STAMP IS LOAD-BEARING.** Both cookies are signed with the same
    key, so without a type stamp a stolen session token would parse as a flow
    (and the reverse). `_read_flow` requires it; `_resolve_operator` refuses a
    flow payload anyway (its `op` is absent, and absent is not a UUID), so the
    class is closed from both ends rather than one.
    """
    clean_state = _require_token_claim_str(state, field="state")
    clean_nonce = _require_token_claim_str(nonce, field="nonce")
    issued = _require_epoch_now(now)
    payload = {"t": "flow", "st": clean_state, "no": clean_nonce,
               "exp": issued + OIDC_FLOW_TTL_SECONDS}
    msg = _b64e(json.dumps(payload, separators=(",", ":"),
                           sort_keys=True, allow_nan=False).encode("utf-8"))
    return f"{msg}.{_sign(msg)}"


def _read_flow(raw: str | None) -> dict | None:
    """The signed flow, or None for anything not currently valid."""
    if type(raw) is not str or not raw:
        return None
    payload = _verify_token(raw)
    if payload is None or payload.get("t") != "flow":
        return None
    if type(payload.get("st")) is not str or type(payload.get("no")) is not str:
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
def _unwitnessed() -> HTTPException:
    """Fresh HTTP 401 refusal per call (never a module-level singleton that
    retains `__traceback__`, `f_locals`, or `__context__`)."""
    return HTTPException(
        status_code=401,
        detail="this seat has no witnessed session — an operator must sign in. "
               "This refusal does not say whether a session was absent, expired, "
               "or forged, deliberately.")


#: THE CROSSING'S ONE REFUSAL. A missing or replayed flow cookie, a state that
#: does not round-trip, a code the provider will not exchange, a token that
#: fails any validation leg, and **an IdP identity that holds no seat on this
#: campus** all answer with this exact sentence. That last one is why the
#: flatness matters most: a refusal that said *"we know who you are, you just
#: have no seat"* would confirm to anyone with a campus account whether a given
#: person is an operator here, which is a directory of the people who can act.
def _oidc_refused() -> HTTPException:
    """Fresh HTTP 401 OIDC refusal per call (never a module-level singleton
    that retains `__traceback__`, `f_locals`, or `__context__`)."""
    return HTTPException(
        status_code=401,
        detail="sign-in refused — this identity does not hold a seat on this "
               "campus, or the sign-in could not be completed. This refusal does "
               "not say which, deliberately.")


#: The honest unconfigured posture. Not a 404 (the route exists), not a 401
#: (nobody was refused) — the crossing is simply not wired here yet, and
#: saying so is the whole of it.
def _no_idp() -> HTTPException:
    """Fresh HTTP 503 unconfigured-IdP refusal per call (never a module-level
    singleton that retains `__traceback__`, `f_locals`, or `__context__`)."""
    return HTTPException(
        status_code=503,
        detail="no identity provider is configured for this deployment — the "
               "campus sign-in crossing is not wired here. This is a statement "
               "about this deployment, not about you.")


#: **A DIFFERENT FACT, AND IT GETS ITS OWN SENTENCE.** A configured provider
#: that cannot be reached is not an unconfigured deployment, and answering
#: "not wired here" would be this module lying about its own state. It is safe
#: to say: nobody has identified themselves yet, so this leaks nothing about
#: anybody — and an operator staring at a door deserves to know the fault is
#: not theirs. (The CALLBACK deliberately does NOT distinguish this: there, an
#: exchange that failed could be a dead provider or a forged code, and saying
#: which would be an oracle.)
def _idp_unreachable() -> HTTPException:
    """Fresh HTTP 503 unreachable-IdP refusal per call (never a module-level
    singleton that retains `__traceback__`, `f_locals`, or `__context__`)."""
    return HTTPException(
        status_code=503,
        detail="the campus identity provider could not be reached — sign-in "
               "cannot start right now. This is a statement about the provider, "
               "not about you; nothing here is wrong with your account.")


#: **THE ISSUER-MISMATCH FACT, TOLD APART FROM AN OUTAGE (R4).** The provider
#: WAS reached and named itself differently than configured — the likeliest
#: landing-day fault (a wrong `SPINE_OIDC_ISSUER`), and reporting it as "could
#: not be reached" would send an admin chasing a network problem that isn't
#: there. Safe to say plainly: nobody has identified themselves yet.
def _idp_issuer_mismatch() -> HTTPException:
    """Fresh HTTP 503 issuer-mismatch refusal per call (never a module-level
    singleton that retains `__traceback__`, `f_locals`, or `__context__`)."""
    return HTTPException(
        status_code=503,
        detail="the campus identity provider was reached but identifies itself "
               "differently than this deployment expects — sign-in cannot proceed "
               "until the configured issuer matches it. This is a configuration "
               "fault to fix, not a problem with your account.")


#: **THE LATCH'S REFUSAL (B2).** SSO was DECLARED required (`SPINE_OIDC_REQUIRED`)
#: but the config is missing or partial. Fail CLOSED — the published sandbox
#: seats must NOT sign back in on a lost secret. 503, because the deployment is
#: incompletely configured; an administrator must finish it, and there is no
#: password fallback while SSO is required, deliberately.
def _oidc_misconfigured() -> HTTPException:
    """Fresh HTTP 503 required-but-misconfigured refusal per call (never a
    module-level singleton that retains `__traceback__`, `f_locals`, or
    `__context__`)."""
    return HTTPException(
        status_code=503,
        detail="this deployment requires campus single sign-on, but its identity "
               "provider is not fully configured — sign-in is unavailable until an "
               "administrator completes it. No password fallback is offered while "
               "single sign-on is required, deliberately.")


#: THE RETIREMENT, in one sentence that names the ruling, the door that
#: replaced this one, and the one thing that did NOT change: the seat.
def _password_retired() -> HTTPException:
    """Fresh HTTP 410 password-retired refusal per call (never a module-level
    singleton that retains `__traceback__`, `f_locals`, or `__context__`)."""
    return HTTPException(
        status_code=410,
        detail="the sandbox password retired when this campus crossed to its "
               "identity provider (T1, founder ruling C3-1c, 2026-08-13). Sign in "
               "at /api/console/session/oidc/start — the seat is the same; only "
               "the proof of who you are moved.")


#: ONE seat read, three ways in. The session guard looks a seat up by its id,
#: the T0 login by handle-and-password, the T1 callback by the IdP subject —
#: and all three must return the SAME columns of the SAME live row, or the
#: identity the console renders depends on which door it came through. The
#: caller appends its own predicate; `o.active` is already in here because
#: *every* door refuses a disabled seat.
_SEAT_SELECT = (
    "SELECT o.operator_id, o.handle, o.display_name, t.display_name "
    "FROM spine.operators o "
    "JOIN spine.tenants t ON t.tenant_id = o.tenant_id "
    "WHERE o.tenant_id = %s AND o.active AND ")


def _witnessed(row, tenant_id: str) -> WitnessedOperator:
    """A `_SEAT_SELECT` row → the identity every surface downstream uses."""
    return WitnessedOperator(operator_id=str(row[0]), handle=row[1],
                             display_name=row[2], tenant_id=tenant_id,
                             campus=row[3])


def _resolve_operator(
    operator_id: str,
    token_tenant: str,
    *,
    session_id: str | None = None,
) -> WitnessedOperator | None:
    """The signed operator id → a LIVE directory row, or None. The directory is
    the authority: a valid signature over a seat that has been disabled or
    removed resolves to None and the guard refuses.

    When `session_id` is supplied (issue #3288), the `spine.operator_session_ends`
    revocation check is folded into the SAME single SQL query on the SAME single
    connection (`AND NOT EXISTS (...)`), eliminating the 2-conn vs 1-conn
    revoked-token oracle and halving DB connections per guarded request."""
    # A token minted for another campus is not this seat's. The console is
    # bound to one tenant (SPINE_TENANT_ID, the T0 house posture); a token whose
    # `tid` is not it never reaches the row read. Enforce exact primitive `str`
    # and canonical UUID on `token_tenant`, `operator_id`, and `session_id`
    # strictly BEFORE `require_canonical_uuid`, comparison, or SQL so a
    # `str`/`UUID` subclass, uninitialized/forged `object.__new__(uuid.UUID)`,
    # hostile `__repr__`, or `urn:uuid:` returns None cleanly with zero SQL
    # (#3286, #3625).
    canonical_token_tenant = _optional_exact_uuid_str(
        token_tenant, field="token_tenant"
    )
    if canonical_token_tenant is None:
        return None
    canonical_operator_id = _optional_exact_uuid_str(
        operator_id, field="operator_id"
    )
    if canonical_operator_id is None:
        return None
    canonical_session_id: str | None = None
    if session_id is not None:
        canonical_session_id = _optional_exact_uuid_str(
            session_id, field="session_id"
        )
        if canonical_session_id is None:
            return None
    tenant_id = _env_tenant_id()
    if canonical_token_tenant != tenant_id:
        return None
    with _conn() as conn, conn.cursor() as cur:
        # The tenancy discipline, honored even though this is a point lookup:
        # the guard's miss already fails closed, but an unset/mismatched GUC is
        # named loudly rather than read as "no such operator".
        assert_session_tenant(cur, tenant_id)
        if canonical_session_id is None:
            cur.execute(_SEAT_SELECT + "o.operator_id = %s",
                        (tenant_id, canonical_operator_id))
        else:
            cur.execute(
                _SEAT_SELECT + "o.operator_id = %s "
                "AND NOT EXISTS ("
                "SELECT 1 FROM spine.operator_session_ends e "
                "WHERE e.tenant_id = o.tenant_id AND e.session_id = %s)",
                (tenant_id, canonical_operator_id, canonical_session_id))
        row = cur.fetchone()
    return None if row is None else _witnessed(row, tenant_id)


def _session_id(payload: dict) -> str | None:
    """The token's session id in its canonical form, or None when `payload` is
    not an exact `dict` or `sid` is absent, not an exact `str`, or not a
    PostgreSQL-accepted UUID (#3286, #3625)."""
    if type(payload) is not dict:
        return None
    return _optional_exact_uuid_str(payload.get("sid"), field="sid")


def _session_is_open(session_id: str) -> bool:
    """False once `logout` has recorded this session's end (issue #602).

    The database is the authority, not this process: an end recorded by any
    worker, or before a restart, refuses the token here. `require_operator`
    now folds this read into `_resolve_operator(..., session_id=...)` on a
    single connection (#3288); this helper remains for direct/mocked callers."""
    canonical_sid = _require_exact_uuid_str(session_id, field="session_id")
    tenant_id = _env_tenant_id()
    with _conn() as conn, conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute("SELECT 1 FROM spine.operator_session_ends "
                    "WHERE tenant_id = %s AND session_id = %s",
                    (tenant_id, canonical_sid))
        return cur.fetchone() is None


_STOCK_RESOLVE_OPERATOR = _resolve_operator
_STOCK_SESSION_IS_OPEN = _session_is_open


def _validate_witnessed_operator(
    operator: object,
    *,
    expected_tenant: str | None = None,
) -> tuple[WitnessedOperator | None, str | None]:
    """Validate an exact `WitnessedOperator` instance with canonical UUID
    identifiers, visible single-line seat fields, and (when provided) matching
    `expected_tenant`. Returns `(canonical_operator, None)` or
    `(None, reason_tag)` without letting corrupted/hollow models raise (#3721)."""
    if type(operator) is not WitnessedOperator:
        return None, "type"
    try:
        raw_op_id = operator.operator_id
        raw_op_tenant = operator.tenant_id
        raw_handle = operator.handle
        raw_display_name = operator.display_name
        raw_campus = operator.campus
        op_id = _require_exact_uuid_str(raw_op_id, field="operator_id")
        op_tenant = _require_exact_uuid_str(raw_op_tenant, field="tenant_id")
        if (
            not is_visible_single_line(raw_handle)
            or not is_visible_single_line(raw_display_name)
            or not is_visible_single_line(raw_campus)
        ):
            return None, "fields"
    except Exception:  # noqa: BLE001 — fail closed on corrupted hollow WitnessedOperator
        return None, "fields"
    if expected_tenant is not None and op_tenant != expected_tenant:
        return None, "tenant"
    return (
        WitnessedOperator(
            operator_id=op_id,
            handle=raw_handle,
            display_name=raw_display_name,
            tenant_id=op_tenant,
            campus=raw_campus,
        ),
        None,
    )


def _transient_psycopg_cause(exc: BaseException) -> BaseException | None:
    """Return the first transient `psycopg.Error` (excluding
    `InvalidTextRepresentation`) in `exc`'s `__cause__`/`__context__` chain, or
    `None` for genuine tenancy mismatches.

    Reads C-level `BaseException` descriptors and tests exact runtime classes
    via `issubclass(type(c), ...)` so `@property __class__`/`__cause__` spoofs
    cannot mask a tenancy failure, with a visited-id set and depth cap guarding
    cycles (#3721)."""
    seen: set[int] = {id(exc)}
    cur: BaseException = exc
    for _ in range(64):
        cause = BaseException.__cause__.__get__(cur)
        if cause is not None:
            nxt = cause
        elif not BaseException.__suppress_context__.__get__(cur):
            nxt = BaseException.__context__.__get__(cur)
        else:
            return None
        if nxt is None or id(nxt) in seen:
            return None
        seen.add(id(nxt))
        nxt_type = type(nxt)
        if issubclass(nxt_type, psycopg.errors.InvalidTextRepresentation):
            return None
        if issubclass(nxt_type, psycopg.Error):
            return nxt
        cur = nxt
    return None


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
    if type(session) is not str or not session:
        raise _unwitnessed()
    payload = _verify_token(session)
    if payload is None:
        raise _unwitnessed()
    # A token with no well-formed session id cannot be signed out of, so it
    # is refused before any read: that is every token minted before issue
    # #602 (everyone signed in at the deploy signs in once more), and a
    # malformed `sid` is the flat 401 here rather than a 500 at the uuid
    # column below.
    session_id = _session_id(payload)
    if session_id is None:
        raise _unwitnessed()
    canonical_op = _optional_exact_uuid_str(payload.get("op"), field="op")
    canonical_tid = _optional_exact_uuid_str(payload.get("tid"), field="tid")
    if canonical_op is None or canonical_tid is None:
        raise _unwitnessed()
    env_tenant = _env_tenant_id()
    if canonical_tid != env_tenant:
        raise _unwitnessed()
    if (
        _resolve_operator is _STOCK_RESOLVE_OPERATOR
        and _session_is_open is _STOCK_SESSION_IS_OPEN
    ):
        operator = _resolve_operator(
            canonical_op, canonical_tid, session_id=session_id
        )
        if operator is None:
            raise _unwitnessed()
        validated, _reason = _validate_witnessed_operator(
            operator, expected_tenant=env_tenant
        )
        if validated is None:
            raise _unwitnessed()
        return validated
    # Compatibility path when tests patch `_resolve_operator` or
    # `_session_is_open` individually with the legacy 2-argument signature.
    operator = _resolve_operator(canonical_op, canonical_tid)
    if operator is None:
        raise _unwitnessed()
    validated, _reason = _validate_witnessed_operator(
        operator, expected_tenant=env_tenant
    )
    if validated is None:
        raise _unwitnessed()
    if _session_is_open(session_id) is not True:
        raise _unwitnessed()
    return validated


def storable_text(value: str | None) -> str | None:
    """U2b's text rule, the one source (U2g, door 4466 B1): a value PostgreSQL
    cannot store is refused at the model, with a sentence that carries none of
    it, before any connection opens. On U2f's tip a NUL answered 500 on the
    sign-in route and on nine console fields. It lives here rather than on
    `app.py::ReportIn` because every module with a request model can import
    this one without a cycle (app → console_api → session)."""
    if value is not None and '\x00' in value:
        raise ValueError('Text contains an unsupported null character.')
    # A lone surrogate, the one thing a str can hold that UTF-8 cannot
    # encode. pydantic-core refuses one on a length-bounded field, but a
    # bare `str` accepts it, so the refusal is made here rather than left to
    # that (door 4455 A3).
    if value is not None:
        try:
            value.encode('utf-8')
        except UnicodeEncodeError:
            raise ValueError('Text is not encodable as UTF-8.') from None
    return value


# ── the login seam + the first protected surface ────────────────────────────
class LoginIn(BaseModel):
    """The sign-in body — a handle and the seat's password. `extra="forbid"`
    so a body smuggling `operator_id`, `tenant`, or any other identity field is
    refused outright: the ONLY things the client asserts here are a handle to
    look up and a secret to prove, and the server decides everything else."""
    model_config = ConfigDict(extra="forbid")
    handle: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=1, max_length=256)
    _text = field_validator("handle", "password")(storable_text)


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


def _is_https(request: Request) -> bool:
    """Case-insensitive HTTPS scheme check reading ASGI `scope['scheme']`
    directly so non-UTF-8 `query_string` bytes never trigger `request.url`'s
    strict UTF-8 decode (#3211)."""
    scheme = request.scope.get("scheme")
    return type(scheme) is str and scheme.lower() == "https"


def _revocable_prior_session(
    prior_cookie: str | None,
    *,
    tenant_id: str,
    new_session_id: str | None = None,
) -> tuple[str, int | float] | None:
    """Return `(prior_sid, prior_exp)` if `prior_cookie` is a valid, unexpired
    session token for `tenant_id` with a `sid` distinct from `new_session_id`
    (issue #3288, #3627); otherwise `None`."""
    canonical_tenant = _require_exact_uuid_str(tenant_id, field="tenant_id")
    canonical_new_sid = (
        None
        if new_session_id is None
        else _require_exact_uuid_str(new_session_id, field="new_session_id")
    )
    if type(prior_cookie) is not str or not prior_cookie:
        return None
    payload = _verify_token(prior_cookie)
    if payload is None:
        return None
    prior_sid = _session_id(payload)
    if prior_sid is None:
        return None
    prior_tid = _optional_exact_uuid_str(payload.get("tid"), field="tid")
    if prior_tid is None or prior_tid != canonical_tenant:
        return None
    if canonical_new_sid is not None and prior_sid == canonical_new_sid:
        return None
    return prior_sid, payload["exp"]


def _set_session_cookie(request: Request, response: Response,
                        operator: WitnessedOperator, tenant_id: str,
                        *, token: str | None = None) -> None:
    """The ONE line both doors end on — the T0 password and the T1 crossing
    hand the browser the identical cookie, minted the identical way.

    `secure` follows the request's own scheme rather than a constant: an https
    deployment gets the flag it is owed, and the T0 http sandbox keeps a cookie
    a hardcoded `secure=True` would silently drop. **Behind a TLS-terminating
    proxy this reads `http` unless the server is run with proxy headers
    honoured** — the cookie still works, it merely loses a flag, which is the
    non-breaking direction; the proxy's configuration is the founder's
    (§11-A41).
    """
    cookie_value = (
        mint_token(operator.operator_id, tenant_id) if token is None else token
    )
    response.set_cookie(
        SESSION_COOKIE, cookie_value,
        max_age=SESSION_TTL_SECONDS, httponly=True, samesite="strict",
        secure=_is_https(request), path="/")


@router.post("/session/login", response_model=WhoAmI)
def login(body: LoginIn, request: Request, response: Response) -> WhoAmI:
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
    not reintroduce a skip-work-on-unknown-subject timing oracle. **IT DID
    NOT, AND THE SHAPE IS WHY:** the crossing does no per-subject work at all
    until it holds a cryptographically validated token, and both answers then
    run the SAME indexed point lookup — a seated subject additionally mints a
    token and sets a cookie, microseconds behind three network round trips
    (discovery, the code exchange, the JWKS fetch) that dominate the whole
    request. There is no cheap path for a phantom to be measured against. On
    success the cookie is set HttpOnly + SameSite=strict (page script cannot
    read or forge it; it does not ride a cross-site request, which is the
    acting plane's CSRF floor). `Secure` rides the request's own scheme
    (`_set_session_cookie`), so a T0 http sandbox still keeps its cookie and an
    https deployment gets the flag it is owed without a second knob to forget.

    **AND WHEN THE CAMPUS HAS AN IdP, THIS DOOR IS CLOSED.** The retirement is
    the first thing that happens here — before the body is read for anything,
    before a connection is opened — so a retired password costs the database
    nothing and can time nothing.

    **AND WHEN SSO IS DECLARED REQUIRED BUT THE CONFIG IS PARTIAL, THIS DOOR
    IS ALSO CLOSED (the latch, B2).** Without the latch a crossed campus that
    lost one secret would silently fall back to the PUBLISHED sandbox seats —
    the most dangerous state made the most permissive. `oidc.required()` is the
    founder's declaration that turns that fallback into a fail-closed 503.
    """
    if oidc.provider() is not None:
        raise _password_retired()
    if oidc.required():
        # SSO declared binding, config missing/partial → fail CLOSED, never
        # fall back to the published sandbox password (auth panel B2).
        raise _oidc_misconfigured()
    tenant_id = _env_tenant_id()
    with _conn() as conn, conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            _SEAT_SELECT + "o.handle = %s "
            "AND o.password_hash = crypt(%s, o.password_hash)",
            (tenant_id, body.handle, body.password))
        row = cur.fetchone()
        if row is None:
            raise HTTPException(
                status_code=401,
                detail="sign-in refused — the handle and password did not match "
                       "an active seat. This refusal does not say which was "
                       "wrong, deliberately.")
        operator = _witnessed(row, tenant_id)
        new_token = mint_token(operator.operator_id, tenant_id)
        new_payload = _verify_token(new_token)
        new_sid = None if new_payload is None else _session_id(new_payload)
        prior = _revocable_prior_session(
            request.cookies.get(SESSION_COOKIE),
            tenant_id=tenant_id,
            new_session_id=new_sid,
        )
        if prior is not None:
            prior_sid, prior_exp = prior
            try:
                cur.execute(
                    "INSERT INTO spine.operator_session_ends "
                    "(session_id, tenant_id, valid_until) "
                    "VALUES (%s, %s, to_timestamp(%s)) "
                    "ON CONFLICT (tenant_id, session_id) DO NOTHING",
                    (prior_sid, tenant_id, prior_exp))
            except Exception as exc:  # noqa: BLE001 — log class only, never break sign-in
                _LOG.warning(
                    "session: prior session revocation failed (%s)",
                    type(exc).__name__)
    _set_session_cookie(request, response, operator, tenant_id, token=new_token)
    return _whoami(operator)


@router.get("/session/whoami", response_model=WhoAmI)
def whoami(operator: WitnessedOperator = Depends(require_operator)) -> WhoAmI:
    """The first surface behind the acting-plane guard — proof of the seam end
    to end. It takes NO body and NO query: the answer is the session's operator,
    resolved from the signed cookie against the directory, and a client cannot
    ask it to be anyone else. Refuses 401 (the flat refusal) without a session.
    """
    return _whoami(operator)


# ── THE T1 CROSSING — OIDC authorization-code (founder ruling C3-1c) ────────
def _resolve_by_subject(subject: str) -> WitnessedOperator | None:
    """A validated IdP subject → the seat this campus granted it, or None.

    **THE ONLY NEW DIRECTORY READ IN THE WHOLE CROSSING**, and it is the same
    read the other two doors make (`_SEAT_SELECT`), one predicate different. It
    WRITES NOTHING: there is no branch here that creates an operator, and no
    PRODUCTION code path writes `oidc_subject` — only the arc's own witness
    does, by hand, to prove a seating. A person's seat arrives by a
    founder/institutional act or it does not exist.
    """
    if type(subject) is not str or not is_visible_single_line(subject):
        return None
    try:
        storable_text(subject)
    except ValueError:
        return None
    tenant_id = _env_tenant_id()
    with _conn() as conn, conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(_SEAT_SELECT + "o.oidc_subject = %s", (tenant_id, subject))
        row = cur.fetchone()
    return None if row is None else _witnessed(row, tenant_id)


@router.get("/session/oidc/start")
def oidc_start(request: Request) -> RedirectResponse:
    """Begin the crossing: mint a `state` and a `nonce`, remember them in the
    browser's own signed cookie, and send the operator to the campus IdP.

    **THE FLOW COOKIE IS `SameSite=lax` AND THE SESSION COOKIE IS `strict`, AND
    THAT DIFFERENCE IS LOAD-BEARING.** The callback arrives as a top-level
    navigation FROM the provider — a cross-site context — and a `strict` cookie
    is not sent on one. A crossing whose CSRF cookie is unreadable at the
    moment it is checked fails every sign-in; `lax` is the exact grade that
    rides a top-level GET and nothing else. The session cookie stays `strict`
    because nothing about the acting plane's CSRF floor moved.

    Its `path` is the crossing's own, so it is not attached to a single other
    request in the product, and it expires in ten minutes either way.
    """
    prov = oidc.provider()
    if prov is None:
        # Required-but-partial fails CLOSED (misconfigured); otherwise this
        # deployment simply has no crossing wired (the honest T0 posture).
        raise (_oidc_misconfigured() if oidc.required() else _no_idp())
    issuer_mismatch = False
    unreachable = False
    try:
        doc = oidc.discover(prov.issuer)
        state, nonce = secrets.token_urlsafe(24), secrets.token_urlsafe(24)
        target = oidc.authorization_url(
            doc, prov, redirect_uri=_redirect_uri(request), state=state,
            nonce=nonce)
        storable_text(target)
        oidc._assert_reachable(target)
        # 307, not 302: the method is preserved by definition and there is no
        # chance of a body being dropped by a client that rewrites the verb.
        response = RedirectResponse(target, status_code=307)
        response.set_cookie(
            OIDC_FLOW_COOKIE, _mint_flow(state, nonce),
            max_age=OIDC_FLOW_TTL_SECONDS, httponly=True, samesite="lax",
            secure=_is_https(request),
            path="/api/console/session/oidc")
    except oidc.IssuerMismatch:
        # The provider ANSWERED and named a different issuer — a deployment
        # misconfiguration, not an outage, and told apart from one (R4).
        _LOG.warning("the identity provider names a different issuer than "
                     "SPINE_OIDC_ISSUER — a deployment misconfiguration")
        issuer_mismatch = True
    except Exception:
        # The provider is unreachable or answering nonsense. That is not a
        # refusal of this person and it is not "unconfigured" either — it is
        # its own fact, said in its own words and logged in full.
        _LOG.exception("the identity provider's discovery could not be read")
        unreachable = True
    if issuer_mismatch:
        raise _idp_issuer_mismatch() from None
    if unreachable:
        raise _idp_unreachable() from None
    return response


@router.get("/session/oidc/callback")
def oidc_callback(
    request: Request,
    code: str | None = None,
    state: str | None = None,
    flow: str | None = Cookie(default=None, alias=OIDC_FLOW_COOKIE),
) -> RedirectResponse:
    """The far side of the crossing: an authorization code becomes a WITNESSED
    session, or nothing at all.

    The order is deliberate — **the browser's own claim is checked before the
    provider is ever contacted**, so a forged callback cannot make this
    deployment talk to an IdP on an attacker's schedule:

      1. the flow cookie must verify (signed, unexpired, stamped `flow`);
      2. `state` must match it, compared in constant time — the CSRF leg;
      3. the code is exchanged for an ID token over the back channel;
      4. the token is validated whole (`api/oidc.py`: RS256 signature against
         the published JWKS, `iss`, `aud`/`azp`, `exp`, and the `nonce` this
         browser started with);
      5. **the subject is looked up in the directory**, which is the only step
         that decides anything: a seat, or the flat refusal.

    Every failure above raises a fresh `_oidc_refused()`, and the cause is
    logged rather than spoken. **The subject is deliberately absent from that
    log**: it is the provider's name for a real person, and an operations log
    is not a place to accumulate identities. The seat that could not be found
    is found by asking the IdP's own console, not by reading ours.

    **RESIDUAL — the nonce is bound, not single-use.** A successful crossing
    deletes the flow cookie, but a failed or abandoned attempt leaves its nonce
    replayable for the cookie's 600s life (`OIDC_FLOW_TTL_SECONDS`). Binding
    already stops a token minted for ANOTHER attempt; a one-time nonce store
    would additionally stop the SAME token being replayed inside that window,
    and it is the T1-hardening seam named here rather than implied (§11-A41).
    """
    prov = oidc.provider()
    if prov is None:
        raise (_oidc_misconfigured() if oidc.required() else _no_idp())
    # RFC 6749 §4.1.2.1 & §3.1 (#3736): refuse error responses (even when
    # `code` and `state` are also smuggled alongside `error`, or when `error`
    # is blank) and refuse duplicate `state`/`code` HTTP Parameter Pollution
    # BEFORE flow/state validation or any back-channel IdP exchange.
    state_count = 0
    code_count = 0
    has_error = False
    for key, _value in request.query_params.multi_items():
        low = key.casefold()
        if low in ("error", "error_description", "error_uri"):
            has_error = True
        elif low == "state":
            state_count += 1
        elif low == "code":
            code_count += 1
    if has_error:
        _LOG.warning("an OIDC callback carried an error response parameter — refused")
        raise _oidc_refused()
    if state_count > 1 or code_count > 1:
        _LOG.warning("an OIDC callback carried duplicate state or code parameters — refused")
        raise _oidc_refused()
    payload = _read_flow(flow)
    if (
        payload is None
        or type(state) is not str
        or not state
        or not oidc.ct_eq(payload["st"], state)
    ):
        _LOG.warning("an OIDC callback arrived with no matching flow cookie")
        raise _oidc_refused()
    if type(code) is not str or not code:
        # The provider refused, or the person cancelled (`?error=...`). Their
        # reason is theirs; ours is one flat refusal.
        _LOG.warning("an OIDC callback arrived without an authorization code")
        raise _oidc_refused()
    exchange_failed = False
    try:
        doc = oidc.discover(prov.issuer)
        raw = oidc.exchange_code(doc, prov, code=code,
                                 redirect_uri=_redirect_uri(request))
        keys = oidc.fetch_jwks(doc)
    except Exception:
        _LOG.exception("the OIDC code exchange failed")
        exchange_failed = True
    if exchange_failed:
        raise _oidc_refused() from None
    subject = oidc.validate_id_token(raw, prov=prov, keys=keys,
                                     nonce=payload["no"])
    if subject is None:
        _LOG.warning("an OIDC id_token failed validation and was refused")
        raise _oidc_refused()
    subject_invalid = False
    try:
        if type(subject) is not str or not is_visible_single_line(subject):
            raise ValueError("invalid subject")
        storable_text(subject)
    except ValueError:
        _LOG.warning("an OIDC id_token carried an unstorable subject and was refused")
        subject_invalid = True
    if subject_invalid:
        raise _oidc_refused() from None
    operator = _resolve_by_subject(subject)
    if operator is None:
        _LOG.warning("an authenticated identity holds no seat on this campus "
                     "— refused, and NOTHING was provisioned")
        raise _oidc_refused()
    validated, reason = _validate_witnessed_operator(operator)
    if validated is None:
        if reason == "type":
            _LOG.warning("an OIDC subject lookup returned a non-WitnessedOperator "
                         "seat — refused")
        else:
            _LOG.warning("an OIDC subject lookup returned malformed operator fields "
                         "— refused")
        raise _oidc_refused()
    env_tenant = _env_tenant_id()
    if validated.tenant_id != env_tenant:
        _LOG.warning("an OIDC subject lookup returned a cross-tenant operator "
                     "— refused")
        raise _oidc_refused()
    op_id = validated.operator_id
    op_tenant = validated.tenant_id
    new_token = mint_token(op_id, op_tenant)
    new_payload = _verify_token(new_token)
    new_sid = None if new_payload is None else _session_id(new_payload)
    prior = _revocable_prior_session(
        request.cookies.get(SESSION_COOKIE),
        tenant_id=op_tenant,
        new_session_id=new_sid,
    )
    if prior is not None:
        prior_sid, prior_exp = prior
        try:
            # Not bounded: the sign-in goes on without this, so nobody would hear
            # that the earlier session was left open.
            with connect_wait(None), _conn() as conn, conn.cursor() as cur:
                assert_session_tenant(cur, op_tenant)
                try:
                    cur.execute(
                        "INSERT INTO spine.operator_session_ends "
                        "(session_id, tenant_id, valid_until) "
                        "VALUES (%s, %s, to_timestamp(%s)) "
                        "ON CONFLICT (tenant_id, session_id) DO NOTHING",
                        (prior_sid, op_tenant, prior_exp))
                except Exception as exc:  # noqa: BLE001 — log class only, never break sign-in
                    _LOG.warning(
                        "session: prior session revocation failed on oidc callback (%s)",
                        type(exc).__name__)
        except ValueError as exc:
            cause = _transient_psycopg_cause(exc)
            if cause is None:
                raise
            _LOG.warning(
                "session: prior session revocation failed on oidc callback (%s)",
                type(cause).__name__)
        except Exception as exc:  # noqa: BLE001 — log class only, never break sign-in
            _LOG.warning(
                "session: prior session revocation failed on oidc callback (%s)",
                type(exc).__name__)
    response = RedirectResponse(OIDC_LANDING, status_code=303)
    _set_session_cookie(request, response, validated, op_tenant, token=new_token)
    response.delete_cookie(OIDC_FLOW_COOKIE, path="/api/console/session/oidc")
    return response


def _redirect_uri(request: Request) -> str:
    """Where the provider sends the operator back.

    `SPINE_OIDC_REDIRECT_URI` when set, because the value REGISTERED with the
    provider is the founder's and must match to the byte (§11-A41); otherwise
    this server's own callback URL, which is right for a direct-served
    deployment and for the witness, and wrong for a proxy that rewrites the
    host — which is exactly when the founder sets the variable.
    """
    configured = os.environ.get("SPINE_OIDC_REDIRECT_URI", "").strip()
    return configured or str(request.url_for("oidc_callback"))


@router.post("/session/logout")
def logout(
    response: Response,
    session: str | None = Cookie(default=None, alias=SESSION_COOKIE),
) -> dict:
    """End this session on the server, then drop the browser's cookie.

    ~~"T0 is STATELESS … a token already copied elsewhere stays valid until
    it expires"~~ — retired 2026-11-26 (issue #602, first slice). When the
    cookie is a session this campus signed and has not expired, its `sid` is
    recorded in `spine.operator_session_ends` FIRST; only then is the cookie
    deleted and `signed_out` answered, so a copy of the token taken before
    sign-out is refused by `require_operator` afterwards.

    It is NOT behind `require_operator`: logout stays one of the four public
    sign-in doors, so a browser whose session has already lapsed can still
    clear its cookie. No cookie, or one that is malformed, tampered, expired,
    signed for another campus or carries no well-formed `sid`, writes
    nothing and answers as before: nobody ends a session they cannot prove
    they hold. A second sign-out of the same session records nothing more
    (`ON CONFLICT DO NOTHING`) and answers the same. If the end cannot be
    written the error propagates (a bare 500 until the next slice): the
    cookie is not deleted and nothing says `signed_out`, because the session
    still works."""
    payload = _verify_token(session) if type(session) is str and session else None
    session_id = None if payload is None else _session_id(payload)
    # The campus is read only for a session that verified: a cookieless
    # sign-out touches neither the environment nor the database.
    tenant_id = None if session_id is None else _env_tenant_id()
    token_tid = (
        None
        if session_id is None
        else _optional_exact_uuid_str(payload.get("tid"), field="tid")
    )
    if session_id is not None and token_tid == tenant_id:
        with _conn() as conn, conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "INSERT INTO spine.operator_session_ends "
                "(session_id, tenant_id, valid_until) "
                "VALUES (%s, %s, to_timestamp(%s)) "
                "ON CONFLICT (tenant_id, session_id) DO NOTHING",
                (session_id, tenant_id, payload["exp"]))
    response.delete_cookie(SESSION_COOKIE, path="/")
    return {"signed_out": True}
