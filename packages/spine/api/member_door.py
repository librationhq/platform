"""The member door's one refusal and its handle+source throttle (unit
MD-2): the throttle ruling 144 names, built before any door uses it.

* `refused()` is the one answer every failure gets — a bad proof, an
  unknown handle, a throttled key: one status, one set of headers, one
  body, so the answer never tells whether a handle is known (F04). A
  campus that is not fictional is closed before any member word (the code
  door's own constant, `api/member_code.py`).
* `throttle_key(handle, source)` is the key failed attempts are counted
  on: an HMAC of the normalized handle and the source, never either one.
* `admit(cur, tenant_id, key)` says whether one more proof may be judged.
* `record(cur, tenant_id, key, outcome)` writes the attempt, and first
  deletes the campus's attempts older than `RETENTION`.

The table is `intake_meta.member_door_attempts`, not a `spine` table
(decision L-1): the runtime role may DELETE in `intake_meta` and never in
`spine`, and a retention clock is a deletion or it is nothing.

THE RETENTION CEILING: the prune runs on the write path only, so on a quiet
door rows outlive `RETENTION` until the next attempt. A standing-worker
sweep is owed; the register's row for the clock names it.

Settings, PROVISIONAL (ruling 72), each with its register row in
`exchange/PROVISIONAL_SETTINGS.md`: `ATTEMPTS` and `WINDOW` are PS-20's
"five attempts per fifteen minutes" (`exchange/PROVISIONAL_SETTINGS.md:32`),
now built (the MD-2 section's
pointer row); `RETENTION` is the MD-2 section's retention row. PS-20's six
digits and ten minutes are the code door's, not built here.

It reads facts, opens nothing and seals nothing: a failure, a throttle and
an attempt write no event. The code door (`api/member_code.py`) calls
it. No logging.
"""
from __future__ import annotations

import hashlib
import hmac
import html
import uuid
from datetime import timedelta

from fastapi.responses import HTMLResponse

from packages.spine import ride_back
from packages.spine.api import receipt_door, session
from packages.spine.member.identity import normalize_handle
from packages.spine.tenancy import assert_session_tenant

#: PROVISIONAL (ruling 72; PS-20, MD-2's pointer row): failed attempts
#: judged per key per window.
ATTEMPTS = 5
#: PROVISIONAL (ruling 72; PS-20, MD-2's pointer row).
WINDOW = timedelta(minutes=15)
#: PROVISIONAL (ruling 72; the MD-2 section's retention row): set by the
#: hand; it binds no campus but the fictional one.
RETENTION = timedelta(days=7)

#: The key's own prefix: no other MAC under the session secret (the
#: receipt's, the operator session's) can read as a throttle key.
_DOMAIN = b"libration.member_throttle\x00"
#: The tag a handle `normalize_handle` refuses is keyed under, so a
#: malformed handle's key never equals a normalized one's.
_MALFORMED = b"malformed\x00"
_NORMALIZED = b"normalized\x00"

# ── THE ONE REFUSAL (F04) ───────────────────────────────────────────────────
#: DRAFT member words (SR-5): stand-ins until the founder seats them.
TITLE = "Sign-in not completed"
MESSAGE = ("We could not complete this sign-in. You can try again later, "
           "or reach a person through the ways your campus lists.")

#: A copy of `api/app.py::_PAGE_HEADERS` (importing `app` here is circular);
#: a witness pins the copy to the original.
_PAGE_HEADERS = {"Referrer-Policy": "no-referrer",
                 "X-Content-Type-Options": "nosniff",
                 "Cache-Control": "no-store"}

_BODY = ride_back._html(
    f"{TITLE} {receipt_door.NOT_SEATED}",
    f"<p>{html.escape(ride_back.SAFETY)}</p>",
    f"<h1>{html.escape(TITLE)} <small>{receipt_door.NOT_SEATED}</small></h1>",
    receipt_door._drafted(MESSAGE))
# ponytail: one body, so one size; padding to a fixed size bucket is owed
# the day a second refusal body exists.


def refused() -> HTMLResponse:
    """The one refusal: 404, the page headers, the one body — the same bytes
    for every failure, on every campus."""
    return HTMLResponse(_BODY, status_code=404, headers=dict(_PAGE_HEADERS))


# ── THE KEY ─────────────────────────────────────────────────────────────────
def throttle_key(handle, source) -> bytes:
    """HMAC-SHA256 under the session secret over the domain prefix and a
    length-prefixed (handle, source): 32 bytes, never None. A handle
    `normalize_handle` refuses (or a non-str) is keyed as its repr under its
    own tag, so it never shares a normalized handle's key.

    ponytail: the key is the operator-session secret, so rotating it (or an
    unset secret's per-process key) resets every throttle — the receipt's
    BEFORE ANY REAL CAMPUS debt (`api/receipt_door.py:72-76`); a throttle
    keyring is the upgrade.
    ponytail: the bound is per (handle, source); guessing spread across
    sources is bounded per code by the code door. What "source" means
    behind a proxy is the caller's choice. `normalize_handle`'s NANP
    reading only merges throttle buckets."""
    norm = normalize_handle(handle)
    if norm is None:
        tag, h = _MALFORMED, repr(handle).encode("utf-8", "backslashreplace")
    else:
        tag, h = _NORMALIZED, norm.encode("utf-8")
    s = str(source).encode("utf-8", "backslashreplace")
    msg = (_DOMAIN + tag + len(h).to_bytes(4, "big") + h
           + len(s).to_bytes(4, "big") + s)
    return hmac.new(session._secret(), msg, hashlib.sha256).digest()


# ── THE THROTTLE ────────────────────────────────────────────────────────────
_LOCK = "SELECT pg_advisory_xact_lock(hashtext(%s))"
_COUNT = ("SELECT count(*) FROM intake_meta.member_door_attempts "
          "WHERE tenant_id = %s AND throttle_key = %s AND outcome = 'failed' "
          "AND attempted_at > now() - %s")
_PRUNE = ("DELETE FROM intake_meta.member_door_attempts "
          "WHERE tenant_id = %s AND attempted_at < now() - %s")
_INSERT = ("INSERT INTO intake_meta.member_door_attempts "
           "(tenant_id, throttle_key, outcome) VALUES (%s, %s, %s)")


def admit(cur, tenant_id, key) -> bool:
    """True iff fewer than `ATTEMPTS` `failed` attempts on (tenant, key) lie
    inside `WINDOW`. `passed` and `throttled` rows are never counted.

    The bound holds under concurrency only inside one transaction: this
    takes a transaction-scoped advisory lock on (tenant, key) as its own
    statement and only afterwards runs the count, so with READ COMMITTED
    each attempt committed during the wait is counted. The caller
    holds that lock from `admit` to its `record`, in one transaction."""
    assert_session_tenant(cur, tenant_id)
    cur.execute(_LOCK, (f"member_door:{str(uuid.UUID(str(tenant_id)))}:"
                        f"{bytes(key).hex()}",))
    cur.execute(_COUNT, (tenant_id, bytes(key), WINDOW))
    return cur.fetchone()[0] < ATTEMPTS


def record(cur, tenant_id, key, outcome) -> None:
    """Write one attempt; first delete this campus's attempts older than
    `RETENTION`.

    ponytail: the clock is enforced on the write path only — on a quiet door
    rows outlive `RETENTION` until the next attempt; a standing-worker sweep
    (the `damper.sweep_expired_keys` pattern) is the upgrade."""
    assert_session_tenant(cur, tenant_id)
    cur.execute(_PRUNE, (tenant_id, RETENTION))
    cur.execute(_INSERT, (tenant_id, bytes(key), outcome))
