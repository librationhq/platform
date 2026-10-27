"""The code door (unit MD-3): ruling 144's one-time code (MB-2), sent on
the fake wire (`notify/fake_wire.py`). A fresh pass mints a member session
(`member_session.py`, unit MD-4), and `member_record.py` decides what it
opens. It seals nothing: a request, a code, a send, a failure and a
throttle write no event.

* `GET /m/code` serves the request form; `POST /m/code` calls `issue` and
  answers one acknowledgment page, which carries the verify form;
  `POST /m/code/verify` calls `verify` and answers `member_door.refused()`,
  the fresh page, which sets the member session's cookie, or the stale page.
* `issue(conn, tenant_id, handle, source, wire)` sends a code to a handle
  on file and returns None whenever it returns, whatever the handle, so its
  outward result is one; a failure raises, and the route answers
  `member_door.refused()`.
* `verify(conn, tenant_id, handle, code, source)` returns
  `(member_ref, fresh)` or None (lead decision L-4: freshness is judged
  once, inside verify's transaction).
* `fresh(cur, tenant_id, member_ref, contact_id)` is founder ruling A21's
  test (lead decision L-7, below).

L-2: the code store is `intake_meta.member_door_codes`, deletable by the
runtime role, and holds keyed MACs only, never a code, handle, endpoint,
`contact_id` or `member_ref`.
L-3: on a campus that is not fictional each route answers one constant
(404, the page headers, an empty body) before any member word, code row,
send or attempt.
L-7: a contact is fresh iff it is this member's live, not-opted-out sms
row and a `member_sms` report from its endpoint was received inside
`FRESHNESS` and no earlier than the row's `GREATEST(as_of, mirrored_at)`.
Not counted: a web report's `reporter_ref` (self-asserted), a ride-back
link answer (it proves the link), STOP/START texts (they file no report),
and this door's own past successes (a new holder of a recycled number
would refresh himself). So an email contact is never fresh at this head:
an email-only member always needs the second step. Also at this head the
inbound route validates no provider signature (`SmsInboundIn`'s docstring,
`api/app.py:329-332`: unauthenticated in the sandbox until the wire gate),
so a `member_sms` row's From is caller-asserted, as a web report's
`reporter_ref` is, and `fresh` can be made true by anyone who can reach
that route; MD-4 must not let a fresh result open more than founder
ruling A21 allows until the wire gate validates signatures.
L-8: one live code per contact (a partial unique index and ON CONFLICT DO
NOTHING); a code wrongly tried `member_door.ATTEMPTS` times is dead but
keeps `spent_at` NULL, so it blocks the next code until it expires and
`issue` prunes it. The bound is per code: at most `ATTEMPTS` wrong codes
are judged against one code, however many sources guess, and one code is
live per contact at a time, so a code's lifetime judges at most
`ATTEMPTS`; a `CODE_LIFETIME` window that spans an expiry can judge twice
that, and a member with an sms and an email contact has two such bounds.
A submission `_judgeable` rejects carries no guess and is not counted
against the code (lead decision L-12); it still records `failed` on the
handle+source throttle.
THE CEILING: anyone who holds her handle can make the wire send her
contact one code message per `CODE_LIFETIME`, and from rotating sources
spend each code's `ATTEMPTS` wrong tries. A burned code holds her one
live code until it expires, so her own request sends nothing meanwhile,
and he can burn every new code: he can keep the code door shut for her
for as long as he keeps doing so. That is a denial, never access: his
guesses open nothing. Her way past a held door is founder ruling A21's
second step, which MD-5 and MD-6 are to build.

Settings, PROVISIONAL (ruling 72), each with its register row in
`exchange/PROVISIONAL_SETTINGS.md`: `CODE_DIGITS` and `CODE_LIFETIME` are
PS-20's six digits and ten minutes, now built (the MD-3 section's PS-111,
which also names the per-code cap `member_door.ATTEMPTS`); `FRESHNESS` is
founder ruling A21's window (the MD-3 section's PS-112).

Nothing here logs except one line naming a failure's class.
"""
from __future__ import annotations

import hashlib
import hmac
import html
import ipaddress
import logging
import os
import re
import secrets
import uuid
from datetime import timedelta
from urllib.parse import parse_qs

import psycopg
from fastapi import APIRouter, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import HTMLResponse

from packages.spine import ride_back
from packages.spine.api import member_door, receipt_door, session
from packages.spine.member.identity import contact_on_file, normalize_handle
from packages.spine.notify import fake_wire
from packages.spine.notify.provider import SendAmbiguous, SendRefused
from packages.spine.tenancy import assert_session_tenant

#: PROVISIONAL (ruling 72; PS-20, the MD-3 section's PS-111).
CODE_DIGITS = 6
#: PROVISIONAL (ruling 72; PS-20, the MD-3 section's PS-111).
CODE_LIFETIME = timedelta(minutes=10)
#: PROVISIONAL (ruling 72; founder ruling A21's window, the MD-3 section's
#: PS-112): the hand chose it, and it binds no campus but the fictional one.
FRESHNESS = timedelta(days=30)

#: The MACs' own prefix and tags: no other MAC under the session secret
#: (the receipt's, the throttle key) can read as either.
_DOMAIN = b"libration.member_code\x00"
_CONTACT = b"contact\x00"
_CODE = b"code\x00"
#: Compared against when no live row exists, so the unknown-handle path
#: runs the same compare (and selects on a MAC no contact can have).
_DECOY = b"\x00" * 32
_JUDGEABLE = re.compile(r"[0-9]{%d}" % CODE_DIGITS)
#: The `reporter_ref` bound (`api/app.py:245`): longer is malformed.
_LONGEST = 320


def _canon(tenant_id) -> str:
    """Lead decision L-6: one spelling per campus for every MAC."""
    return str(uuid.UUID(str(tenant_id)))


def _mac(tag, *parts) -> bytes:
    """HMAC-SHA256 under the session secret over the domain prefix, a tag
    and the length-prefixed parts (MD-2's `throttle_key` encoding).

    ponytail: the key is the operator-session secret: rotating it voids
    every live code, an unset secret's per-process key fails codes across
    processes, and it carries the receipt's BEFORE ANY REAL CAMPUS debt
    (`api/receipt_door.py:72-76`); a code keyring is the upgrade."""
    msg = _DOMAIN + tag
    for p in parts:
        b = str(p).encode("utf-8")
        msg += len(b).to_bytes(4, "big") + b
    return hmac.new(session._secret(), msg, hashlib.sha256).digest()


def _judgeable(code):
    """The code stripped, iff it is exactly `CODE_DIGITS` ASCII digits;
    other scripts' digits are not judged. Anything else carries no guess,
    so `verify` does not count it against the code (lead decision L-12)."""
    if not isinstance(code, str):
        return None
    s = code.strip()
    return s if _JUDGEABLE.fullmatch(s) else None


# ── THE MESSAGE (W-03) ──────────────────────────────────────────────────────
#: DRAFT member words: placeholders until the founder seats them.
CODE_SUBJECT = "Your sign-in code"
CODE_MESSAGE = ("Your sign-in code is {code}. It expires in {minutes} "
                "minutes. If you did not ask for it, ignore this message.")


def _message(code):
    minutes = int(CODE_LIFETIME.total_seconds() // 60)
    return (f"{CODE_MESSAGE.format(code=code, minutes=minutes)} "
            f"{receipt_door.NOT_SEATED}")


# ── THE STATEMENTS ──────────────────────────────────────────────────────────
_PRUNE = ("DELETE FROM intake_meta.member_door_codes "
          "WHERE tenant_id = %s AND expires_at < now()")
_INSERT = ("INSERT INTO intake_meta.member_door_codes (tenant_id, "
           "contact_mac, code_mac, expires_at) VALUES (%s, %s, %s, now() + %s) "
           "ON CONFLICT DO NOTHING RETURNING code_id")
_LIVE = ("SELECT code_id, code_mac FROM intake_meta.member_door_codes "
         "WHERE tenant_id = %s AND contact_mac = %s AND spent_at IS NULL "
         "AND expires_at > now() AND attempts < %s FOR UPDATE")
_SPEND = ("UPDATE intake_meta.member_door_codes SET spent_at = now() "
          "WHERE tenant_id = %s AND code_id = %s")
_MISS = ("UPDATE intake_meta.member_door_codes SET attempts = attempts + 1 "
         "WHERE tenant_id = %s AND code_id = %s")
_FRESH = (
    "SELECT EXISTS (SELECT 1 FROM spine.member_contacts c "
    "JOIN spine.reports r ON r.reporter_ref = c.endpoint "
    "WHERE c.tenant_id = %s AND c.contact_id = %s AND c.member_ref = %s "
    "AND c.channel = 'sms' AND c.superseded_at IS NULL AND NOT c.opted_out "
    "AND r.tenant_id = %s AND r.source_channel = 'member_sms' "
    "AND r.received_at > now() - %s "
    "AND r.received_at >= GREATEST(c.as_of, c.mirrored_at))")
_SYNTHETIC = "SELECT synthetic FROM spine.tenants WHERE tenant_id = %s"


def issue(conn, tenant_id, handle, source, wire) -> None:
    """Send a code to `handle` when it is on file; None whenever it returns.

    It returns None whatever the handle; a failure raises, and the route
    answers `member_door.refused()`.

    One transaction: the guard; `admit` on (handle, source) (a throttled
    key sends nothing, and issue records no attempt); the prune of this
    campus's expired codes, matched or not; `contact_on_file`; the insert,
    which one live code per contact refuses; the send, only when a row was
    inserted. A refused or ambiguous send rolls the insert back.

    ponytail: timing is not equalized at the database: a matched request
    inserts and sends, an unmatched one does not."""
    try:
        with conn.transaction():
            with conn.cursor() as cur:
                assert_session_tenant(cur, tenant_id)
                if not member_door.admit(
                        cur, tenant_id, member_door.throttle_key(handle, source)):
                    return None
                cur.execute(_PRUNE, (tenant_id,))
                found = contact_on_file(cur, tenant_id, handle)
                if found is None:
                    return None
                _, contact_id = found
                t = _canon(tenant_id)
                code = f"{secrets.randbelow(10 ** CODE_DIGITS):0{CODE_DIGITS}d}"
                cur.execute(_INSERT, (tenant_id, _mac(_CONTACT, t, contact_id),
                                      _mac(_CODE, t, contact_id, code),
                                      CODE_LIFETIME))
                row = cur.fetchone()
                if row is None:
                    return None
                endpoint = normalize_handle(handle)
                if "@" in endpoint:
                    subject = f"{CODE_SUBJECT} {receipt_door.NOT_SEATED}"
                    wire.send(endpoint=endpoint, subject=subject,
                              body=_message(code), client_ref=str(row[0]))
                else:
                    wire.send(endpoint=endpoint, body=_message(code),
                              client_ref=str(row[0]))
    except (SendRefused, SendAmbiguous):
        pass
    return None


def verify(conn, tenant_id, handle, code, source):
    """`(member_ref, fresh)` when `code` is the live code of the contact on
    file for `handle`; None otherwise. One transaction: the guard; `admit`
    on (handle, source), recording `throttled` when it refuses; the live
    row, locked FOR UPDATE; one constant-time compare (against a decoy when
    there is no row); on a match the row is spent and `passed` recorded; on
    a miss `failed` is recorded, and a live row's `attempts` grows only when
    the code was judgeable (lead decision L-12: a code `_judgeable` rejects
    carries no guess, so it never burns her code).

    ponytail: timing is not equalized at the database: a judgeable wrong
    code on a live row updates `attempts`, an unknown handle updates
    nothing."""
    with conn.transaction():
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            key = member_door.throttle_key(handle, source)
            if not member_door.admit(cur, tenant_id, key):
                member_door.record(cur, tenant_id, key, "throttled")
                return None
            found = contact_on_file(cur, tenant_id, handle)
            t = _canon(tenant_id)
            contact_id = found[1] if found else ""
            cur.execute(_LIVE, (tenant_id, _mac(_CONTACT, t, contact_id)
                                if found else _DECOY, member_door.ATTEMPTS))
            row = cur.fetchone()
            norm = _judgeable(code)
            same = hmac.compare_digest(
                bytes(row[1]) if row else _DECOY,
                _mac(_CODE, t, contact_id, norm or ""))
            if same and row and found and norm:
                cur.execute(_SPEND, (tenant_id, row[0]))
                member_door.record(cur, tenant_id, key, "passed")
                return found[0], fresh(cur, tenant_id, found[0], contact_id)
            if row and norm:
                cur.execute(_MISS, (tenant_id, row[0]))
            member_door.record(cur, tenant_id, key, "failed")
            return None


def fresh(cur, tenant_id, member_ref, contact_id) -> bool:
    """Founder ruling A21's test, as lead decision L-7 reads it (the module
    docstring): one statement, each table scoped by its own tenant.

    ponytail: the window narrows the recycled-number gap and cannot close
    it; an inbound mail path would let an email contact be fresh."""
    assert_session_tenant(cur, tenant_id)
    cur.execute(_FRESH, (tenant_id, contact_id, member_ref, tenant_id,
                         FRESHNESS))
    return bool(cur.fetchone()[0])


# ── THE PAGES (W-01, W-02, W-04; DRAFT) ─────────────────────────────────────
#: DRAFT member words: placeholders until the founder seats them.
FORM_TITLE = "Get a sign-in code"
FORM_MESSAGE = ("Enter the phone number or email address your campus has "
                "for you. If it is on file, we will send a code to it.")
HANDLE_LABEL = "Phone number or email address"
SEND_BUTTON = "Send a code"
ACK_TITLE = "Check your phone or email"
ACK_MESSAGE = ("If that phone number or email address is on file, a code "
               "is on its way. Enter it below with the same phone number "
               "or email address.")
CODE_LABEL = "Code"
VERIFY_BUTTON = "Sign in"
FRESH_TITLE = "Code accepted"
FRESH_MESSAGE = "Your code was accepted, and this browser is signed in."
STALE_TITLE = "One more step needed"
STALE_MESSAGE = ("Your code was accepted. A second check is needed before "
                 "your record can be shown, and that step is not open yet.")
RECORD_LINK = "See your record"
SIGN_OUT = "Sign out"


def _seat(text):
    return f"{html.escape(text)} <small>{receipt_door.NOT_SEATED}</small>"


def _form(action, *fields):
    rows = "".join(
        f"<p><label>{_seat(label)} <input name={name} maxlength={_LONGEST}"
        f"></label></p>" for label, name in fields[:-1])
    return (f'<form method=post action="{action}">{rows}'
            f"<p><button>{html.escape(fields[-1])}</button> "
            f"<small>{receipt_door.NOT_SEATED}</small></p></form>")


def _built(title, message, form=""):
    return ride_back._html(
        f"{title} {receipt_door.NOT_SEATED}",
        f"<p>{html.escape(ride_back.SAFETY)}</p>",
        f"<h1>{_seat(title)}</h1>",
        receipt_door._drafted(message), form)


_FORM_PAGE = _built(FORM_TITLE, FORM_MESSAGE, _form(
    "/m/code", (HANDLE_LABEL, "handle"), SEND_BUTTON))
_ACK_PAGE = _built(ACK_TITLE, ACK_MESSAGE, _form(
    "/m/code/verify", (HANDLE_LABEL, "handle"), (CODE_LABEL, "code"),
    VERIFY_BUTTON))
_FRESH_PAGE = _built(FRESH_TITLE, FRESH_MESSAGE, (
    f'<p><a href="/m/record">{_seat(RECORD_LINK)}</a></p>'
    + _form("/m/logout", SIGN_OUT)))
_STALE_PAGE = _built(STALE_TITLE, STALE_MESSAGE)


def _page(body):
    return HTMLResponse(body, headers=dict(member_door._PAGE_HEADERS))


def _closed():
    """Lead decision L-3's constant: no member word on a campus that is
    not fictional."""
    return HTMLResponse(b"", status_code=404,
                        headers=dict(member_door._PAGE_HEADERS))


# ── THE ROUTES ──────────────────────────────────────────────────────────────
router = APIRouter()


def _door(act):
    """Open the connection, read the campus flag first, then `act`. Any
    failure answers `member_door.refused()`.

    ponytail: a failure looks like the closed door, never an open one, and
    the class name in the one log line is its only trace; an operator alert
    on that line is the upgrade."""
    try:
        tenant_id = os.environ["SPINE_TENANT_ID"]
        with session._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(_SYNTHETIC, (tenant_id,))
                row = cur.fetchone()
            if not (row and row[0]):
                return _closed()
            return act(conn, tenant_id)
    except Exception as exc:
        logging.getLogger(__name__).warning(
            "member code door: a request failed (%s)", type(exc).__name__)
        return member_door.refused()


def _source(req) -> str:
    """The peer address, or one constant (a merge throttles more).

    ponytail: no forwarding header is read, because no proxy is trusted;
    behind a proxy every member shares its address and so its throttle."""
    try:
        return ipaddress.ip_address(req.client.host).compressed
    except (AttributeError, TypeError, ValueError):
        return "unknown"


def _field(fields, name):
    value = (fields.get(name) or [""])[0]
    return None if len(value) > _LONGEST else value


async def _fields(req):
    return parse_qs((await req.body()).decode("utf-8", "replace"))


@router.get("/m/code", response_class=HTMLResponse, include_in_schema=False)
def code_form() -> HTMLResponse:
    return _door(lambda conn, tenant_id: _page(_FORM_PAGE))


def _requested(handle, source):
    def act(conn, tenant_id):
        with conn.cursor() as cur:
            wire = fake_wire.FakeWire(cur, tenant_id)
        issue(conn, tenant_id, handle, source, wire)
        return _page(_ACK_PAGE)
    return _door(act)


@router.post("/m/code", response_class=HTMLResponse, include_in_schema=False)
async def code_request(request: Request) -> HTMLResponse:
    # `req`: test_notice_templates.OnlyReader matches source text
    req = request
    fields = await _fields(req)
    return await run_in_threadpool(_requested, _field(fields, "handle"),
                                   _source(req))


def _verified(handle, code, source, secure):
    from packages.spine.api import member_session

    def act(conn, tenant_id):
        got = verify(conn, tenant_id, handle, code, source)
        if got is None:
            return member_door.refused()
        if not got[1]:
            return _page(_STALE_PAGE)
        page = _page(_FRESH_PAGE)
        member_session.set_cookie(page, member_session.mint(
            got[0], tenant_id, "code", ["code"], False), secure=secure)
        return page
    return _door(act)


@router.post("/m/code/verify", response_class=HTMLResponse,
             include_in_schema=False)
async def code_verify(request: Request) -> HTMLResponse:
    req = request
    fields = await _fields(req)
    return await run_in_threadpool(_verified, _field(fields, "handle"),
                                   _field(fields, "code"), _source(req),
                                   req.url.scheme == "https")
