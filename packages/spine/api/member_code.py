"""THE MEMBER'S CODE DOOR'S PAGES: `/m/code` and `/m/verify` (issue #504, slice 1.1).

Server-rendered through `ride_back._html` (no script; the safety line first; the page's mark last), every echoed
value through `html.escape`, out of the OpenAPI document, registered before the console's catch-all; every response
carries the ask door's page policy (`ask_door.DoorPolicy`, its prefixes `/ask` and `/m`).

  * `GET /m/code`: the form (rows 1-4). With no challenge cookie it mints one (32 random bytes; HttpOnly,
    SameSite=Strict, Path=/, 21 minutes; Secure and the `__Host-` prefix under https) and writes nothing. With one,
    the verify form too. Nothing is sent.
  * `POST /m/code`: her `handle`, classified by its text alone. A phone number writes one row
    (`member_sign_in.request`) and is answered with ONE page whatever the database holds: rows 5 and 6, N-1, the
    verify form, row 14's last two sentences. An email address: E-1, nothing written. Anything else: R-1, 422.
  * `POST /m/verify`: her `handle` and `code`, in the browser that asked (`member_sign_in.verify`): rows 11 and 12
    and a session cookie when FRESH holds; rows 13 and 14 when it does not; H-14, H-15, D-NC or R-2 otherwise.

Every page but the not-fictional 404 carries the link to a named person at `/ask`. A campus that is not fictional is
answered with the safety line alone (ruling 69: no draft renders there); a missing `SPINE_SESSION_SECRET` or a
database error, with the unavailable page. No wire adapter is imported here: the worker's lane texts the code.

THE WORDS. Rows 1-8 and 11-14 are the founder's, seated (ruling 325), byte for byte. Row 10 (`CODE_MESSAGE`) is
his four sentences in the order he chose on 26 November 2026, DRAFT until he seats the order. `DRAFTS` are the
hand's proposals for him (#639), each rendered beside ruling 69's mark (`receipt_door._drafted`) on a fictional
campus only. `R_1` and `R_2` are routine. English only: ruling 348 asks for Spanish, which is named and not built.
"""
from __future__ import annotations

import html
import logging
import os
import re
from contextlib import contextmanager
from urllib.parse import parse_qs

import psycopg
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from starlette.concurrency import run_in_threadpool

from packages.spine import member_sign_in, record_requests, ride_back
from packages.spine.api import ask_door, receipt_door
from packages.spine.reasons import has_visible_character

router = APIRouter()
log = logging.getLogger(__name__)

# ── HIS SEATED ROWS (ruling 325, rows 1-8 and 11-14) ──────────────────────────────────────────────────────────────
FORM_TITLE = "Get a sign-in code"
FORM_MESSAGE = ("Enter your phone number or email address linked to campus. If it is on file, we will send a code "
                "to it.")
HANDLE_LABEL = "Phone number or email address"
SEND_BUTTON = "Send a code"
ACK_TITLE = "Check your phone or email"
ACK_MESSAGE = ("If that phone number or email address is on file, a code is on its way. Enter the code below, with "
               "the same phone number or email address.")
CODE_LABEL = "Sign-in code"
VERIFY_BUTTON = "Sign in"
FRESH_TITLE = "You are signed in"
FRESH_MESSAGE = "Your code was accepted, and this browser is signed in."
STALE_TITLE = "One more step needed"
STALE_MESSAGE = ("Your code was accepted. A second check is needed before your record can be shown, and that step is "
                 "not open yet. If you need help now, contact your campus safety office. In an emergency, call 911.")
#: Ruling 325 row 10, sentences 3, 4, 1, 2 (his decided reorder; DRAFT until he seats the order).
CODE_MESSAGE = ("Do not share it with anyone. If you did not ask for it, ignore this message. Your sign-in code is "
                "{code}. It expires in {minutes} minutes.")

# ── THE HAND'S DRAFTS (ruling 69: marked, fictional campus only; his to seat, strike or amend, #639) ─────────────
DRAFTS = {
    "N-1": "If no code arrives within five minutes, you can ask a person instead.",
    "H-14": "That code did not work. Check it, or send a new code.",
    "H-15": "Too many codes were tried in this browser. Send a new code, or ask a person instead.",
    "D-NC": "This browser has no code waiting. Send a code from this browser, or ask a person instead.",
    "E-1": ("Codes can be sent only to a phone number for now. Enter your phone number, or ask a person "
            "instead."),
}
#: Routine (the hand's, inside approved behaviour).
R_1 = "This is not a phone number this page can read. Enter all 10 digits, with the area code."
R_2 = "Enter the 8 digits of your code."

CHALLENGE = "libration_member_challenge"
SESSION = "libration_member_session"
_TOKEN = re.compile(r"[A-Za-z0-9_-]{43}")
#: The longest handle read (an email address's bound).
HANDLE_MAX = 254


def _connect():
    """The door's connection seam (a witness wraps it to read the statements run)."""
    return psycopg.connect(os.environ["SPINE_DATABASE_URL"], autocommit=True)


@contextmanager
def _conn(tenant_id: str):
    conn = _connect()
    try:
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        yield conn
    finally:
        conn.close()


def _tenant() -> str:
    return os.environ["SPINE_TENANT_ID"]


# ── the page's parts ─────────────────────────────────────────────────────────────────────────────────────────────
def _p(sentence: str) -> str:
    return f"<p>{html.escape(sentence)}</p>"


def _h(title: str) -> str:
    return f"<h1>{html.escape(title)}</h1>"


def _d(key: str) -> str:
    return receipt_door._drafted(DRAFTS[key])


_ASK = (f'<p><a href="/ask">{html.escape(ask_door.ASK_DRAFTS["N-5"])}</a> '
        f"<small>{receipt_door.NOT_SEATED}</small></p>")
_HELP_NOW = receipt_door._drafted(ask_door.ROW_14)


def _page(title: str, *parts: str, status: int = 200) -> HTMLResponse:
    """A page of the door: the safety line first, then its parts, then the link to a named person."""
    return HTMLResponse(ride_back._html(title, _p(ride_back.SAFETY), *parts, _ASK), status_code=status)


def _send_form(handle: str = "") -> str:
    return ('<form method=post action="/m/code">'
            f"<label for=handle>{html.escape(HANDLE_LABEL)}</label><br>"
            f'<input id=handle name=handle type=text value="{html.escape(handle)}"><br>'
            f"<button type=submit>{html.escape(SEND_BUTTON)}</button></form>")


def _verify_form(handle: str = "") -> str:
    """Rows 3, 7 and 8. Nothing blocks a paste: no length, no pattern (ruling 347)."""
    return ('<form method=post action="/m/verify">'
            f"<label for=vhandle>{html.escape(HANDLE_LABEL)}</label><br>"
            f'<input id=vhandle name=handle type=text value="{html.escape(handle)}"><br>'
            f"<label for=code>{html.escape(CODE_LABEL)}</label><br>"
            '<input id=code name=code autocomplete="one-time-code" inputmode="numeric" type=text><br>'
            f"<button type=submit>{html.escape(VERIFY_BUTTON)}</button></form>")


def _unavailable() -> HTMLResponse:
    return _page(FORM_TITLE, _h(FORM_TITLE), _p(receipt_door.UNAVAILABLE), _HELP_NOW, status=503)


# ── the cookies ──────────────────────────────────────────────────────────────────────────────────────────────────
def _https(request: Request) -> bool:
    return request.url.scheme == "https"


def _name(name: str, https: bool) -> str:
    return f"__Host-{name}" if https else name


def _challenge(request: Request, https: bool) -> str | None:
    """The challenge her browser presented, when it is one this door could have minted."""
    value = request.cookies.get(_name(CHALLENGE, https)) or ""
    return value if _TOKEN.fullmatch(value) else None


def _set_challenge(response: HTMLResponse, token: str, https: bool) -> None:
    response.set_cookie(_name(CHALLENGE, https), token, max_age=member_sign_in.CHALLENGE_SECONDS, path="/",
                        secure=https, httponly=True, samesite="strict")


def _clear_challenge(response: HTMLResponse, https: bool) -> None:
    response.set_cookie(_name(CHALLENGE, https), "", max_age=0, path="/", secure=https, httponly=True,
                        samesite="strict")


def _set_session(response: HTMLResponse, token: str, https: bool) -> None:
    """No Max-Age: the browser keeps it for its session; the server's end is the row's `ends_at`."""
    response.set_cookie(_name(SESSION, https), token, path="/", secure=https, httponly=True, samesite="lax")


# ── what she typed ───────────────────────────────────────────────────────────────────────────────────────────────
async def _fields(request: Request) -> dict:
    """The form-encoded body as her browser sent it, read as the ask door reads its own (`ask_door._words`):
    parsed as a query string, decoded with replacement so bytes that are not UTF-8 never raise. Named `req` for the
    reason that reader gives (`test_notice_templates.OnlyReader`)."""
    req = request
    fields = parse_qs((await req.body()).decode("utf-8", "replace"), keep_blank_values=True)
    return {key: values[0] for key, values in fields.items()}


_NOISE = re.compile(r"[\s\-.()]")


def classify(handle: str) -> tuple[str, str]:
    """`("phone", "+1XXXXXXXXXX")`, `("email", normalized)` or `("unreadable", "")`, by the text alone."""
    if ("\x00" in handle or "�" in handle or len(handle) > HANDLE_MAX
            or not has_visible_character(handle)):
        return "unreadable", ""
    digits = _NOISE.sub("", handle)
    if digits.startswith("+1"):
        digits = digits[2:]
    elif len(digits) == 11 and digits.startswith("1"):
        digits = digits[1:]
    if re.fullmatch(r"[2-9][0-9]{9}", digits):
        return "phone", f"+1{digits}"
    email = handle.strip().lower()
    local, at, domain = email.partition("@")
    if at and "@" not in domain and has_visible_character(local) and has_visible_character(domain):
        return "email", email
    return "unreadable", ""


def typed_code(code: str) -> str | None:
    """Her code with white space, hyphens and trailing punctuation taken out, when it is then eight digits."""
    bare = re.sub(r"[.,;:!?]+\Z", "", re.sub(r"[\s\-]", "", code))
    return bare if re.fullmatch(r"[0-9]{8}", bare) else None


# ── the routes ───────────────────────────────────────────────────────────────────────────────────────────────────
@router.get("/m/code", response_class=HTMLResponse, include_in_schema=False)
def code_form(request: Request) -> HTMLResponse:
    https = _https(request)
    token = _challenge(request, https)
    tenant_id = _tenant()
    try:
        with _conn(tenant_id) as conn:
            if not record_requests.fictional(conn, tenant_id):
                return ask_door.not_here()
    except psycopg.Error as exc:
        log.warning("member code door: the campus read failed (%s)", type(exc).__name__)
        return _unavailable()
    if member_sign_in.secret() is None:
        return _unavailable()
    parts = [_h(FORM_TITLE), _p(FORM_MESSAGE), _send_form()]
    if token is not None:
        parts.append(_verify_form())
    response = _page(FORM_TITLE, *parts)
    if token is None:
        _set_challenge(response, member_sign_in.new_token(), https)
    return response


@router.post("/m/code", response_class=HTMLResponse, include_in_schema=False)
async def code_send(request: Request) -> HTMLResponse:
    fields = await _fields(request)
    https = _https(request)
    return await run_in_threadpool(_send, fields.get("handle", ""), https, _challenge(request, https))


def _send(handle: str, https: bool, token: str | None) -> HTMLResponse:
    kind, value = classify(handle)
    tenant_id = _tenant()
    try:
        with _conn(tenant_id) as conn:
            if not record_requests.fictional(conn, tenant_id):
                return ask_door.not_here()
            if member_sign_in.secret() is None:
                return _unavailable()
            if kind == "phone":
                token = token or member_sign_in.new_token()
                member_sign_in.request(conn, tenant_id=tenant_id, challenge_hash=member_sign_in.token_hash(token),
                                       endpoint=value)
    except psycopg.Error as exc:
        # by class only: never her number
        log.warning("member code door: the request could not be written (%s)", type(exc).__name__)
        return _unavailable()
    if kind == "email":
        return _page(FORM_TITLE, _h(FORM_TITLE), _d("E-1"), _p(FORM_MESSAGE), _send_form(handle))
    if kind != "phone":
        return _page(FORM_TITLE, _h(FORM_TITLE), _p(R_1), _p(FORM_MESSAGE), _send_form(handle), status=422)
    response = _page(ACK_TITLE, _h(ACK_TITLE), _p(ACK_MESSAGE), _d("N-1"), _verify_form(handle), _HELP_NOW)
    _set_challenge(response, token, https)
    return response


@router.post("/m/verify", response_class=HTMLResponse, include_in_schema=False)
async def code_verify(request: Request) -> HTMLResponse:
    fields = await _fields(request)
    https = _https(request)
    return await run_in_threadpool(_verify, fields.get("handle", ""), fields.get("code", ""), https,
                                   _challenge(request, https))


def _verify(handle: str, code: str, https: bool, token: str | None) -> HTMLResponse:
    kind, value = classify(handle)
    endpoint = value if kind == "phone" else handle
    typed = typed_code(code)
    tenant_id = _tenant()
    answer, session = None, None
    try:
        with _conn(tenant_id) as conn:
            if not record_requests.fictional(conn, tenant_id):
                return ask_door.not_here()
            if member_sign_in.secret() is None:
                return _unavailable()
            if token is None:
                answer = "no_challenge"
            elif typed is not None:
                answer, session = member_sign_in.verify(
                    conn, tenant_id=tenant_id, challenge_hash=member_sign_in.token_hash(token), endpoint=endpoint,
                    code=typed)
    except psycopg.Error as exc:
        log.warning("member code door: the verify failed (%s)", type(exc).__name__)
        return _unavailable()
    if answer is None:
        return _page(ACK_TITLE, _h(ACK_TITLE), _p(R_2), _verify_form(handle), status=422)
    if answer == "no_challenge":
        return _page(FORM_TITLE, _h(FORM_TITLE), _d("D-NC"), _p(FORM_MESSAGE), _send_form(handle))
    if answer == "wrong":
        return _page(ACK_TITLE, _h(ACK_TITLE), _d("H-14"), _verify_form(handle), _p(FORM_MESSAGE),
                     _send_form(handle), _HELP_NOW)
    if answer == "too_many":
        response = _page(FORM_TITLE, _h(FORM_TITLE), _d("H-15"), _p(FORM_MESSAGE), _send_form(handle), _HELP_NOW)
    elif answer in ("fresh", "again_fresh"):
        response = _page(FRESH_TITLE, _h(FRESH_TITLE), _p(FRESH_MESSAGE))
        if session is not None:
            _set_session(response, session, https)
    else:
        response = _page(STALE_TITLE, _h(STALE_TITLE), _p(STALE_MESSAGE))
    _clear_challenge(response, https)
    return response
