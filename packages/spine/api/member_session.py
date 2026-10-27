"""The member session (unit MD-4): the session MB-2's code door mints
(`member_code.py`), signed under its own key.

L-21: a token is `msg.sig`, the console's form (`session.py`): `msg` is
the base64url of the compact, sorted-key payload, and `sig` is its
HMAC-SHA256 under a key derived from the session secret and this
module's own domain prefix, so no operator-side signer makes a token that
verifies here and no member token verifies there. The payload holds
exactly `t`, `tid`, `m`, `lvl`, `via`, `sim`, `iat` and `exp`, and no
`op` key; `verify` refuses a missing, extra or wrong-typed key.
L-22: `require_member` returns the verified payload or None and never
raises. `require_operator`'s raising shape would answer the framework's
JSON, while every member route answers `member_door.refused()`'s page,
so the route turns None into that page.

`TTL` is PROVISIONAL (ruling 72; the MD-4 section's PS-115).

Sign-out clears this browser's cookie and nothing more: no server-side
revocation exists yet, so a token copied before sign-out stays valid
until its `exp`, at most `TTL` after it was minted.

Nothing here logs.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import time
import uuid
from datetime import timedelta

from fastapi import Cookie

from packages.spine.api import oidc, session

#: PROVISIONAL (ruling 72; the MD-4 section's PS-115): the hand chose it,
#: and it binds no campus but the fictional one.
TTL = timedelta(minutes=30)
COOKIE = "spine_member_session"
#: Closed sets; MD-5 and MD-6 grow them.
LEVELS = ("code",)
FACTORS = ("code",)

_DOMAIN = b"libration.member_session\x00"
_KEYS = {"t": str, "tid": str, "m": str, "lvl": str, "via": list,
         "sim": bool, "iat": int, "exp": int}


def _key() -> bytes:
    """Derived on every call, as the secret is read on every call.

    ponytail: the key derives from the operator-session secret, so
    rotating it voids member sessions too, an unset secret's per-process
    key fails sessions across processes, and it carries the receipt's
    BEFORE ANY REAL CAMPUS debt (`api/receipt_door.py:72-76`); a
    member-session keyring is the upgrade."""
    return hmac.new(session._secret(), _DOMAIN, hashlib.sha256).digest()


def _sig(msg: str) -> str:
    return session._b64e(hmac.new(_key(), msg.encode("ascii"),
                                  hashlib.sha256).digest())


def mint(member_ref, tenant_id, level, via, sim, *, now=None) -> str:
    """A signed member session; raises on a level or factor outside the
    closed sets."""
    via = list(via)
    if level not in LEVELS or not via or any(f not in FACTORS for f in via):
        raise ValueError("member session: unknown level or factor")
    issued = int(now if now is not None else time.time())
    payload = {"t": "member", "tid": str(uuid.UUID(str(tenant_id))),
               "m": str(member_ref), "lvl": level, "via": via,
               "sim": bool(sim), "iat": issued,
               "exp": issued + int(TTL.total_seconds())}
    msg = session._b64e(json.dumps(payload, separators=(",", ":"),
                                   sort_keys=True).encode("utf-8"))
    return f"{msg}.{_sig(msg)}"


def verify(raw, *, now=None) -> dict | None:
    """The payload, or None for anything not currently valid: a wrong
    signature, a tampered half, a malformed token, a wrong `t`, an expired
    one, or a bad key set. None is the only failure signal."""
    if not isinstance(raw, str):
        return None
    parts = raw.split(".")
    if len(parts) != 2:
        return None
    msg, sig = parts
    try:
        if not oidc.ct_eq(sig, _sig(msg)):
            return None
        payload = json.loads(session._b64d(msg))
    except ValueError:
        return None
    if not isinstance(payload, dict) or set(payload) != set(_KEYS):
        return None
    for k, typ in _KEYS.items():
        if (typ is int and isinstance(payload[k], bool)
                or not isinstance(payload[k], typ)):
            return None
    if payload["t"] != "member":
        return None
    if payload["lvl"] not in LEVELS:
        return None
    if not payload["via"] or any(f not in FACTORS for f in payload["via"]):
        return None
    if payload["exp"] <= (now if now is not None else time.time()):
        return None
    return payload


def set_cookie(response, token, *, secure) -> None:
    response.set_cookie(COOKIE, token, max_age=int(TTL.total_seconds()),
                        httponly=True, samesite="strict", secure=secure,
                        path="/m")


def clear_cookie(response) -> None:
    response.delete_cookie(COOKIE, path="/m")


def require_member(
    member: str | None = Cookie(default=None, alias=COOKIE),
) -> dict | None:
    """The verified payload, or None. Its one input is the signed cookie:
    nothing a body, query or path could bind."""
    return verify(member) if member else None
