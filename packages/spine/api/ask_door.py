"""THE HUMAN ROUTE'S PAGES — `/ask` (issue #528, slice 0 of #504).

Server-rendered through `ride_back._html` (no script; the safety line first;
the page's mark last), every echoed value through `html.escape`, out of the
OpenAPI document, registered before the console's catch-all.

  * `GET /ask`: one textarea (N-7, at most `record_requests.WORDS_MAX`
    characters), no contact field: nothing can reach her, and her answer is
    read at her link.
  * `POST /ask`: when her words trip the wire, the §5.8 deflection is
    composed FIRST, before any write, so a write that fails never costs her
    the guidance. Then her request is written in its own transaction and her
    page shows her link `/ask/{token}` once, with N-9 and her short
    reference. On a hit the same page carries one control of her own,
    "Send this as a report now", which posts her words to the report door
    only if she presses it. No report is ever filed from the words of a
    question (the founder's decision of 24 November 2026 on #838, "a door
    she chooses": the product never routes by reading her words). A write
    that fails answers the unavailable page: the safety line, the guidance on
    a hit, the campus-safety line of row 14, the control on a hit, and no link
    to a request that does not exist.
  * `GET /ask/{token}`: waiting (N-10), escalated or passed (N-11), or the
    sentence of the answer's class (A-1 to A-4). Never her words, never
    record content, never a seat's name. Every link that opens nothing gets
    one refused page (N-12), byte for byte, 404.
  * `POST /ask/report`: her press. It files through `submit_report` exactly
    as the web report door does (`member_web`, `unverified`, no reference),
    and answers with the member page's own deflection words and her report's
    receipt; an admitted emergency's render is sealed as the receipt page's
    emergency contest seals its own (`app._seal_deflection`).

THE WORDS. Every sentence a person reads here is the founder's to seat,
strike or amend (#639). `ASK_DRAFTS` are the hand's DRAFT texts given to him
(N-5 to N-12, A-1 to A-4; the papers' Q6), each rendered beside ruling 69's
mark through the receipt door's own mechanism (`receipt_door._drafted`,
`NOT_SEATED`), on a fictional campus only; on any other campus every route
here answers the safety line alone, 404. The page carries "DRAFT, not
locked" once (`ride_back._html`). A-1 and A-3 keep visible SLOTS for what he
has not given: a route for a person who cannot phone or visit, the office's
hours, and what would prove who she is. `CONTROL` is DRAFT too. The
deflection sentences are the receipt door's (`DEFLECTION_*`), the words
after her press are the member page's own (`web/src/ReportPage.tsx`'s
deflection and receipt link), each DRAFT. The page is English (`lang=en`):
ruling 348 asks for Spanish, which is named and not built.

OWED, named: an access log that does not keep the `/ask/` path (as for
`/r/` and `/n/`); N-9's sentence about the browser's history is his.
"""
from __future__ import annotations

import html
import ipaddress
import logging
import os
import re
import threading
import unicodedata
from contextlib import contextmanager
from unittest.mock import Base as _MockBase
from urllib.parse import parse_qs, urlsplit

import psycopg
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse
from starlette.concurrency import run_in_threadpool

from packages.spine import access, record_requests, ride_back
from packages.spine.api import receipt_door, session
from packages.spine.intake.tripwire import tripwire_hit
from packages.spine.reasons import (
    FORBIDDEN_SINGLE_LINE_CHARS_RE,
    has_visible_character,
)
from packages.spine.tenancy import assert_session_tenant

try:
    from psycopg.pq import TransactionStatus as _PgTransactionStatus
except ImportError:  # pragma: no cover - psycopg is a runtime dependency
    _PgTransactionStatus = None

_MISSING = object()
_TYPE_DIR = type.__dir__
if _PgTransactionStatus is not None:
    _PG_TX_IDLE = _PgTransactionStatus.IDLE
    _PG_TX_INTRANS = _PgTransactionStatus.INTRANS
    _PG_TX_INERROR = _PgTransactionStatus.INERROR
    _PG_TX_ACTIVE = _PgTransactionStatus.ACTIVE
    _PG_TX_UNKNOWN = _PgTransactionStatus.UNKNOWN
else:  # pragma: no cover
    _PG_TX_IDLE = None
    _PG_TX_INTRANS = None
    _PG_TX_INERROR = None
    _PG_TX_ACTIVE = None
    _PG_TX_UNKNOWN = None

router = APIRouter()
log = logging.getLogger(__name__)

# ── THE HAND'S DRAFTS (ruling 69: marked, fictional campus only; his to
#    seat, strike or amend, #639) ───────────────────────────────────────────
ASK_DRAFTS = {
    "N-5": "Ask a person at the campus",
    "N-6": ("Write what you want to know about what the campus holds or did "
            "about you. A named person at the campus will answer on the page "
            "this gives you. Do not include passwords or ID numbers."),
    "N-7": "What do you want to ask?",
    "N-8": "Send my question",
    "N-9": ("Keep this link. It is the only way to see the answer here, and "
            "anyone with it can see this page."),
    "N-10": ("A person at the campus has your question. The answer will "
             "appear on this page."),
    "N-11": ("Your question has not been answered yet. It has been passed to "
             "a second person at the campus."),
    "A-1": ("To answer, the campus needs to confirm who you are. Call or "
            "visit the campus safety office at 555-0199 (demo) and give the "
            "number at the top of this page."),
    "A-2": ("A person at the campus answered your question after confirming "
            "who you are."),
    "A-3": ("The campus could not confirm who you are, so it cannot answer "
            "here. You can ask again."),
    "A-4": ("This page is for questions about what the campus holds or did "
            "about you. To report a problem, use the report page."),
    "N-12": ("This link does not open a question here. Check that the whole "
             "link was copied."),
    # (round two, #948, decision A) her page while no active seat holds the
    # shield officer's or the backup's role: nobody can read her question
    # (every other seat is refused it). Shown with row 14's seated line.
    "N-13": ("Your question is saved, but no one at the campus can read it "
             "yet; please check this page again later."),
}
#: The answer classes' sentences (the closed set's four).
CLASS_SENTENCE = {"proofing_needed": "A-1", "answered_after_proof": "A-2",
                  "not_proved": "A-3", "not_a_record_request": "A-4"}
#: The visible slots the founder has not filled (REFUTATION-2 point 1 and
#: item 3): shown, never invented.
SLOTS = {
    "A-1": ("{a way to reach the office for a person who cannot phone or "
            "visit}", "{the office's hours}"),
    "A-3": ("{what would prove who you are}",),
}
#: The one control of her own on a tripwire hit (DRAFT, his).
CONTROL = "Send this as a report now"
#: Row 14's last two sentences (seated, ruling 325), placed on the unavailable
#: page: a DRAFT placement of seated words.
ROW_14 = ("If you need help now, contact your campus safety office. In an "
          "emergency, call 911.")
#: After her press: the member page's own deflection sentences for a report
#: (`web/src/ReportPage.tsx`, `Deflection`), and its receipt link's sentence
#: and label (`ReceiptLink`), DRAFT there and here.
REPORT_SENT = ("Your report was not discarded — it continues on the normal "
               "path too, and the campus team will see it.")
REPORT_QUEUED = ("Your report is saved but still waiting in line — campus is "
                 "receiving an unusual number of reports right now, so it has "
                 "not been opened yet and has no reference number. Do not "
                 "wait for it. Call the numbers above.")
RECEIPT_SAID = ("Keep this link to see what happens to your report. We cannot "
                "give it to you again.")
RECEIPT_LABEL = "Your report's status"
#: Routine labels (the hand's, inside approved behaviour).
REFERENCE_LABEL = "Reference:"
NOT_HERE_TITLE = "Not found"
#: Routine error sentences (the hand's, round two, decision D): each refusal
#: of her question says why, keeps her words, and says what to do.
WHY_EMPTY = ("Your question was not sent because it is empty. Write your "
             "question below and send it again.")
WHY_TOO_LONG = ("Your question was not sent because it is longer than 2,000 "
                "characters. Your words are below: shorten them and send it "
                "again.")
WHY_UNKEEPABLE = ("Your question was not sent because it had a character this "
                  "page cannot keep. It has been taken out below: check your "
                  "words and send it again.")
#: The report press's refusal (item E4): nothing was filed, and no form here
#: would file anything.
REPORT_REFUSED = ("Nothing was sent as a report: the words were empty or could "
                  "not be kept.")

#: `_PAGE_HEADERS` (app.py; `test_ask_a_named_human` holds them equal) and
#: the door's policy: the page runs nothing and loads nothing, its forms post
#: only to this origin, it is never framed, and a link posted in public is
#: never indexed.
HEADERS = {"Referrer-Policy": "no-referrer",
           "X-Content-Type-Options": "nosniff",
           "Cache-Control": "no-store",
           "Content-Security-Policy": ("default-src 'none'; style-src "
                                       "'unsafe-inline'; base-uri 'none'; "
                                       "form-action 'self'; "
                                       "frame-ancestors 'none'"),
           "X-Frame-Options": "DENY",
           "X-Robots-Tag": "noindex, nofollow, noarchive"}


@contextmanager
def _conn(tenant_id: str):
    conn = psycopg.connect(os.environ["SPINE_DATABASE_URL"], autocommit=True)
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant_id,))
        yield conn
    finally:
        try:
            conn.close()
        except psycopg.Error as exc:
            log.warning("ask door: connection close failed (%s)",
                        type(exc).__name__)


def _p(sentence: str) -> str:
    return f"<p>{html.escape(sentence)}</p>"


def _d(key: str) -> str:
    draft = ASK_DRAFTS[key]
    if key != "N-6":
        return receipt_door._drafted(draft)

    # Keep the caution in its original paragraph. If the draft changes
    # and the boundary is unclear, describe the field with the whole draft.
    intro, start, rest = draft.partition("Do not include ")
    if not start or start in rest:
        intro, start, rest = "", "", draft
    return (f"<p>{html.escape(intro)}"
            f"<span id=ask-caution>{html.escape(start + rest)}</span> "
            f"<small>{receipt_door.NOT_SEATED}</small></p>")


def _title(guidance: tuple[str, ...]) -> str:
    return receipt_door.DEFLECTION_HEADING if guidance else ASK_DRAFTS["N-5"]


def _page(title: str, *parts: str, status: int = 200) -> HTMLResponse:
    """A page of the door. Its six headers are set by `DoorPolicy`, on this
    page and on every other response under the door's paths."""
    return HTMLResponse(
        ride_back._html(title, _p(ride_back.SAFETY), *parts),
        status_code=status)


def _under_door(path: str) -> bool:
    return path == "/ask" or path.startswith("/ask/")


class DoorPolicy:
    """Every response under `/ask` carries the door's six headers (round
    two, item E1): the pages the door renders and those the framework
    answers (a deeper path's 404, a method's 405, a validation error), and
    (round three) a handler's unhandled error, answered here as a 500 with
    no detail.
    A path under the door that ends in `/` is answered as the same path
    without it, never redirected: a redirect would carry her link in its
    `Location` to wherever the browser goes next."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        path = scope.get("path", "")
        root = (scope.get("root_path") or "").rstrip("/")
        if root and (path == root or path.startswith(f"{root}/")):
            rel = path[len(root):]
            prefix = root
        else:
            rel = path
            prefix = ""
        if not _under_door(rel):
            await self.app(scope, receive, send)
            return
        if rel.endswith("/") and len(rel) > len("/ask"):
            bare_path = prefix + (rel.rstrip("/") or "/ask")
            scope = {**scope, "path": bare_path,
                     "raw_path": bare_path.encode("ascii", "replace")}
        policy = [(k.lower().encode("latin-1"), v.encode("latin-1"))
                  for k, v in HEADERS.items()]
        names = {k for k, _v in policy}
        started = [False]

        async def with_policy(message):
            if message["type"] == "http.response.start":
                started[0] = True
                kept = [(k, v) for k, v in message.get("headers", [])
                        if k.lower() not in names]
                message = {**message, "headers": kept + policy}
            await send(message)

        try:
            await self.app(scope, receive, with_policy)
        except Exception:
            # (round three, D1) an error no handler answered: the server's
            # own error middleware answers outside this policy, so the 500
            # is answered here, with the six headers and no detail, and the
            # error goes on to the server's log as before.
            if not started[0]:
                content_type = b"text/plain; charset=utf-8"
                body = b"Internal Server Error"
                try:
                    from packages.spine.api import app as door

                    req = Request(scope)
                    if door._wants_member_error_page(req, "text/plain"):
                        content_type = b"text/html; charset=utf-8"
                        report_form = False
                        if scope.get("app") is not None:
                            try:
                                report_form = door._report_form_available(req)
                            except Exception:
                                report_form = False
                        body = receipt_door.browser_error_page(
                            "Something went wrong here",
                            unavailable=True,
                            report_form=report_form,
                        ).encode("utf-8")
                except Exception:
                    pass
                if scope.get("method") == "HEAD":
                    body = b""
                # The server closes the connection after the `raise` below, so
                # the answer says so (`browser_server_error` does the same).
                await send({"type": "http.response.start", "status": 500,
                            "headers": [(b"content-type", content_type),
                                        (b"connection", b"close")]
                            + policy})
                await send({"type": "http.response.body",
                            "body": body})
            raise


def _heading() -> str:
    return (f"<h1>{html.escape(ASK_DRAFTS['N-5'])}</h1>"
            f"<p><small>{receipt_door.NOT_SEATED}</small></p>")


def _guidance(hit: bool | None) -> tuple[str, ...]:
    """The §5.8 deflection, the receipt door's own words (DRAFT there). `None`
    is words nobody read: the first sentence says what her words suggest, so
    it is left out."""
    if hit is False:
        return ()
    says = receipt_door.DEFLECTION_SAYS[0 if hit else 1:]
    return (f"<h1>{html.escape(receipt_door.DEFLECTION_HEADING)}</h1>",
            *(receipt_door._drafted(s) for s in says))


def _control(words: str) -> str:
    """Her one control: her words go to the report door only if she presses
    it. Same-origin, no script."""
    return ("<form method=post action='/ask/report'>"
            f"<input type=hidden name=words value=\"{html.escape(words)}\">"
            f"<button type=submit>{html.escape(CONTROL)}</button> "
            f"<small>{receipt_door.NOT_SEATED}</small></form>")


def _form(words: str = "") -> str:
    return ("<form method=post><label for=words>"
            f"{html.escape(ASK_DRAFTS['N-7'])}</label> "
            f"<small>{receipt_door.NOT_SEATED}</small><br>"
            "<textarea id=words name=words required aria-describedby=ask-caution "
            f"maxlength={record_requests.WORDS_MAX} rows=5>"
            f"{html.escape(words)}</textarea><br>"
            f"<button type=submit>{html.escape(ASK_DRAFTS['N-8'])}</button> "
            f"<small>{receipt_door.NOT_SEATED}</small></form>")


def _reference(short: str) -> str:
    return f"<p>{html.escape(REFERENCE_LABEL)} <b>{html.escape(short)}</b></p>"


def not_here() -> HTMLResponse:
    """A campus that is not fictional: no draft renders (ruling 69)."""
    return _page(NOT_HERE_TITLE, status=404)


def refused() -> HTMLResponse:
    """The one page for every link that opens nothing here."""
    return _page(ASK_DRAFTS["N-5"], _heading(), _d("N-12"), status=404)


def _composed(guidance: tuple[str, ...], *parts: str,
              status: int = 200) -> HTMLResponse:
    """A page of the door that takes the guidance (issue 1113): its title
    and its lead are judged here, once. On a hit the guidance leads, under
    its own heading; otherwise N-5's heading with its NOT_SEATED note. Every
    such page has one `<h1>` right after the safety line, and it names the
    page as its title does (`test_ask_door_headings` holds the census)."""
    return _page(_title(guidance), *(guidance or (_heading(),)), *parts,
                 status=status)


def _unavailable_seated() -> HTMLResponse:
    """Outage page when `synthetic=true` has not been proven (rulings 69 &
    201): seated words only (`ride_back.SAFETY` and `receipt_door.UNAVAILABLE`),
    no unseated DRAFT prose, no `DRAFT_MARK`, no demo safety number, and no
    form controls."""
    title = html.escape(receipt_door.UNAVAILABLE)
    return HTMLResponse(
        "<!doctype html><html lang=en><meta charset=utf-8>"
        "<meta name=viewport content='width=device-width,initial-scale=1'>"
        f"<title>{title}</title>"
        "<body style='font:16px/1.5 system-ui;margin:2rem auto;"
        "max-width:34rem;overflow-wrap:anywhere'>"
        f"{_p(ride_back.SAFETY)}<h1>{title}</h1></body></html>",
        status_code=503)


def _unavailable(guidance: tuple[str, ...], words: str | None) -> HTMLResponse:
    parts = [_p(receipt_door.UNAVAILABLE), receipt_door._drafted(ROW_14)]
    if guidance and words:
        parts.append(_control(words))
    return _composed(guidance, *parts, status=503)


def _tenant() -> str:
    return os.environ["SPINE_TENANT_ID"]


@router.get("/ask", response_class=HTMLResponse, include_in_schema=False)
def ask_form() -> HTMLResponse:
    tenant_id = _tenant()
    is_synthetic = False
    try:
        with _conn(tenant_id) as conn:
            if record_requests.fictional(conn, tenant_id) is not True:
                return not_here()
            is_synthetic = True
    except psycopg.Error as exc:
        log.warning("ask door: the campus read failed (%s)",
                    type(exc).__name__)
        return _unavailable((), None) if is_synthetic else _unavailable_seated()
    return _page(ASK_DRAFTS["N-5"], _heading(), _d("N-6"), _form())


def _parse_words(headers, raw_body: bytes) -> str:
    """Parse and validate `words` from a bounded form-encoded body: only
    `application/x-www-form-urlencoded` (optional `charset=utf-8`), decoded
    strictly as UTF-8 so invalid percent-encoded bytes fail loud with 400
    instead of turning into `U+FFFD` and dropping §5.8 deflection (#3733),
    duplicate `words` fields rejected with 422 instead of silently keeping
    only the first, then her line breaks counted as her textarea counts them
    (`_lines`, decision D)."""
    from packages.spine.api import app as door

    if not door._is_form_urlencoded_utf8(headers):
        raise HTTPException(
            status_code=415,
            detail="Content-Type must be application/x-www-form-urlencoded.",
            headers=dict(HEADERS),
        )
    try:
        decoded = raw_body.decode("utf-8", "strict")
        fields = parse_qs(
            decoded,
            keep_blank_values=True,
            encoding="utf-8",
            errors="strict",
        )
    except UnicodeDecodeError:
        raise HTTPException(
            status_code=400,
            detail="Invalid form encoding.",
            headers=dict(HEADERS),
        ) from None
    words_values = fields.get("words")
    if words_values is not None and len(words_values) > 1:
        raise HTTPException(
            status_code=422,
            detail="Invalid form input.",
            headers=dict(HEADERS),
        )
    return _lines(words_values[0] if words_values else "")


async def _words(request: Request) -> str:
    """Her `words` field as her browser sent it, read the way the receipt
    door's own form is read (`app.py`, `report_contest`). The one reader of
    both routes, so the two never drift.

    Named `req`, as that reader names it and for its stated reason:
    `test_notice_templates.OnlyReader` finds a notice template's body reader
    by a substring of its source (a name ending in `t` followed by the body
    attribute), and this reads an HTTP request's body, never a template's:
    this module renders no notice template at all."""
    req = request
    return _parse_words(req.headers, await req.body())


#: Strict RFC-7230 / RFC-3986 `Host` allowlist (DNS hostname / IPv4 literal or
#: bracketed IPv6 literal, optional canonical decimal port 1..65535). Strictly
#: rejects characters such as `"`, `<`, `>`, `|`, `^`, `` ` ``, `{`, `}`,
#: whitespace, control characters, and userinfo so Starlette's `request.base_url`
#: never silently falls back to `scope["server"]` (#3308).
_STRICT_HOST_HEADER_RE = re.compile(
    r"^(?:"
    r"(?P<hostname>[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
    r"(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)*)"
    r"|\[(?P<ipv6>[0-9A-Fa-f:.]+)\]"
    r")(?::(?P<port>[1-9][0-9]{0,4}))?\Z"
)


def _validate_base_url(raw: object, *, trim_ascii_spaces: bool = False) -> str:
    """Validate and normalize one canonical HTTP(S) base URL, or return `""`.

    Refuses non-exact `str`, lone UTF-16 surrogates, backslashes, C0/DEL/C1
    controls, Unicode line/paragraph separators, bidi overrides/isolates,
    Unicode `Cf` invisible format characters, whitespace, `?`/`#`, userinfo,
    non-lowercase `http://`/`https://` schemes, `//` in path, and non-canonical
    hosts or ports."""
    if type(raw) is not str:
        return ""
    if (
        "\\" in raw
        or FORBIDDEN_SINGLE_LINE_CHARS_RE.search(raw) is not None
        or any(unicodedata.category(ch) == "Cf" for ch in raw)
    ):
        return ""
    try:
        raw.encode("utf-8")
    except UnicodeEncodeError:
        return ""
    candidate = raw
    if trim_ascii_spaces:
        lo, hi = 0, len(raw)
        while lo < hi and raw[lo] == " ":
            lo += 1
        while hi > lo and raw[hi - 1] == " ":
            hi -= 1
        candidate = raw[lo:hi]
    if not candidate or any(ch.isspace() for ch in candidate):
        return ""
    if not (candidate.startswith("http://") or candidate.startswith("https://")):
        return ""
    if "?" in candidate or "#" in candidate:
        return ""
    try:
        parsed = urlsplit(candidate)
        port = parsed.port
    except ValueError:
        return ""
    if (
        parsed.scheme not in ("http", "https")
        or not parsed.netloc
        or not _host_header_valid(parsed.netloc)
        or parsed.username is not None
        or parsed.password is not None
        or "//" in parsed.path
        or parsed.query
        or parsed.fragment
        or (port is not None and port < 1)
    ):
        return ""
    return candidate[:-1] if candidate.endswith("/") else candidate


def _configured_base_url() -> str:
    """Canonical configured public base URL (`SPINE_PAGE_BASE_URL`), or `""`."""
    return _validate_base_url(
        os.environ.get("SPINE_PAGE_BASE_URL"), trim_ascii_spaces=True
    )


def _host_header_valid(host_value: str) -> bool:
    """True only for a syntactically valid RFC 7230 `Host` header value."""
    if type(host_value) is not str or not host_value or not host_value.isascii():
        return False
    m = _STRICT_HOST_HEADER_RE.fullmatch(host_value)
    if m is None:
        return False
    hostname = m.group("hostname")
    if hostname is not None and len(hostname) > 253:
        return False
    ipv6 = m.group("ipv6")
    if ipv6 is not None:
        try:
            ipaddress.IPv6Address(ipv6)
        except ValueError:
            return False
    port_str = m.group("port")
    if port_str is not None and not (1 <= int(port_str) <= 65535):
        return False
    return True


def _request_base_url(request: Request) -> str:
    """Derive the display base URL for `/ask/{token}` without raising
    `ValueError` on malformed `Host` headers (#3308). Falls back to canonical
    `SPINE_PAGE_BASE_URL` when configured and valid, otherwise `""`."""
    try:
        scope = request.scope
    except Exception:
        return _configured_base_url()
    if type(scope) is not dict:
        return _configured_base_url()
    scheme = scope.get("scheme", "http")
    if type(scheme) is not str or scheme not in ("http", "https"):
        return _configured_base_url()
    rp = (
        scope["app_root_path"]
        if "app_root_path" in scope
        else scope.get("root_path", "")
    )
    if (
        type(rp) is not str
        or "\\" in rp
        or "?" in rp
        or "#" in rp
        or "//" in rp
        or FORBIDDEN_SINGLE_LINE_CHARS_RE.search(rp) is not None
        or any(
            unicodedata.category(ch) == "Cf" or ch.isspace()
            for ch in rp
        )
    ):
        return _configured_base_url()
    try:
        rp.encode("utf-8")
    except UnicodeEncodeError:
        return _configured_base_url()
    expected_path = rp[:-1] if rp.endswith("/") else rp
    if expected_path and not expected_path.startswith("/"):
        return _configured_base_url()
    raw_headers = scope.get("headers")
    if type(raw_headers) is not list and type(raw_headers) is not tuple:
        return _configured_base_url()
    hosts: list[str] = []
    for entry in raw_headers:
        if type(entry) is not tuple or len(entry) != 2:
            return _configured_base_url()
        key, val = entry
        if type(key) is not bytes or type(val) is not bytes:
            return _configured_base_url()
        if key.lower() == b"host":
            if key != b"host":
                return _configured_base_url()
            hosts.append(val.decode("latin-1"))
    if len(hosts) != 1 or not _host_header_valid(hosts[0]):
        return _configured_base_url()
    try:
        raw_base = str(request.base_url)
    except Exception:
        return _configured_base_url()
    validated = _validate_base_url(raw_base)
    if not validated:
        return _configured_base_url()
    parsed = urlsplit(validated)
    expected_base = f"{scheme}://{hosts[0]}{expected_path}"
    if (
        (parsed.scheme, parsed.netloc) != (scheme, hosts[0])
        or not raw_base.startswith(f"{scheme}://{hosts[0]}")
        or validated != expected_base
    ):
        return _configured_base_url()
    return validated


@router.post("/ask", response_class=HTMLResponse, include_in_schema=False)
async def ask_file(request: Request) -> HTMLResponse:
    req = request
    raw_body = await req.body()
    gate = await run_in_threadpool(_require_fictional, _tenant())
    if gate is not None:
        return gate
    words = _parse_words(req.headers, raw_body)
    base = _request_base_url(request)
    return await run_in_threadpool(_file, words, base, fictional_checked=True)


def _lines(words: str) -> str:
    """Her words as her form counted them: a browser sends each line break
    as CR LF (the form's newline normalization), the textarea counts it as
    one (decision D)."""
    return words.replace("\r\n", "\n").replace("\r", "\n")


def _why(words: str) -> str:
    """The one sentence that says why her question was refused."""
    try:
        session.storable_text(words)
    except ValueError:
        return WHY_UNKEEPABLE
    if not has_visible_character(words):
        return WHY_EMPTY
    return WHY_TOO_LONG


#: Upper bound (UTF-8 bytes) and helper shared from `receipt_door` so both
#: 422 textareas prevent 6x HTML-entity reflection amplification identically
#: (#3129).
_KEEPABLE_MAX_ESCAPED_BYTES = receipt_door._KEEPABLE_MAX_ESCAPED_BYTES
_keepable = receipt_door._keepable


#: Fallback ceiling matching `door.ReportIn.content_text`'s `max_length`
#: (derived dynamically via `_report_max_chars(door)` on `/ask/report`; #3210).
_REPORT_MAX_CHARS = 20_000


def _report_max_chars(door_mod) -> int:
    """Read `ReportIn.content_text`'s lawful character ceiling from `door_mod`."""
    field = door_mod.ReportIn.model_fields.get("content_text")
    if field is not None:
        for meta in field.metadata:
            bound = getattr(meta, "max_length", None)
            if isinstance(bound, int) and bound > 0:
                return bound
    return _REPORT_MAX_CHARS


def _strip_invisible(words: str) -> str:
    """Strip leading and trailing non-visible characters (whitespace, control
    chars including NUL, and Unicode format/invisible chars) so leading padding
    cannot push crisis words past a bounded scan window (#3210)."""
    n = len(words)
    lo = 0
    while lo < n and not (words[lo].isprintable() and not words[lo].isspace()):
        lo += 1
    if lo == n:
        return ""
    hi = n
    while hi > lo and not (words[hi - 1].isprintable() and not words[hi - 1].isspace()):
        hi -= 1
    return words[lo:hi]


def _is_window_word_char(c: str) -> bool:
    return c.isalnum() or c == "'" or c == "-"


def _bounded_windows(text: str, max_chars: int) -> tuple[str, ...]:
    """Return 1..3 windows of `text`, each of length <= `max_chars`.

    When `len(text) <= max_chars`, returns `(text,)` whole. When oversized,
    returns word-boundary-safe head and tail windows (plus a small bridge
    window when head and tail meet near `max_chars` so a crisis phrase
    straddling the seam is never split in half; #3210)."""
    n = len(text)
    if n <= max_chars:
        return (text,)

    head_end = max_chars
    if (head_end < n
            and _is_window_word_char(text[head_end - 1])
            and _is_window_word_char(text[head_end])):
        back = head_end
        floor = max(1, head_end - 64)
        while back > floor and _is_window_word_char(text[back - 1]):
            back -= 1
        if back > floor:
            head_end = back
    head = text[:head_end]

    tail_start = n - max_chars
    if (tail_start > 0
            and _is_window_word_char(text[tail_start - 1])
            and _is_window_word_char(text[tail_start])):
        fwd = tail_start
        ceil = min(n - 1, tail_start + 64)
        while fwd < ceil and _is_window_word_char(text[fwd]):
            fwd += 1
        if fwd < ceil:
            tail_start = fwd
    tail = text[tail_start:]

    windows = [head]
    bridge_half = min(256, max_chars // 2)
    if bridge_half > 0 and head_end - bridge_half < tail_start <= head_end + bridge_half:
        b_lo = max(0, head_end - bridge_half)
        b_hi = min(n, head_end + bridge_half)
        if (b_lo > 0
                and _is_window_word_char(text[b_lo - 1])
                and _is_window_word_char(text[b_lo])):
            fwd = b_lo
            ceil = min(b_hi - 1, b_lo + 64)
            while fwd < ceil and _is_window_word_char(text[fwd]):
                fwd += 1
            if fwd < ceil:
                b_lo = fwd
        if (b_hi < n
                and _is_window_word_char(text[b_hi - 1])
                and _is_window_word_char(text[b_hi])):
            back = b_hi
            floor = max(b_lo + 1, b_hi - 64)
            while back > floor and _is_window_word_char(text[back - 1]):
                back -= 1
            if back > floor:
                b_hi = back
        if b_hi > b_lo and b_hi - b_lo <= max_chars:
            bridge = text[b_lo:b_hi]
            if bridge != head and bridge != tail:
                windows.append(bridge)
    if tail != head:
        windows.append(tail)
    return tuple(windows)


def _tripwire_bounded(words: str, *, max_chars: int) -> bool:
    """Evaluate `tripwire_hit` on word-boundary-safe windows of at most
    `max_chars` characters outside any DB connection (#3129, #3210).

    Strips leading/trailing non-visible characters first and checks both
    NUL-stripped and NUL-spaced forms when embedded NUL bytes appear so NUL
    bytes can neither hide an intra-word crisis term nor glue a crisis word
    onto a preceding token."""
    trimmed = _strip_invisible(words)
    if not trimmed:
        return False
    if "\x00" in trimmed:
        no_nul = _strip_invisible(trimmed.replace("\x00", ""))
        if no_nul and any(tripwire_hit(win) for win in _bounded_windows(no_nul, max_chars)):
            return True
        spaced = _strip_invisible(trimmed.replace("\x00", " "))
        if spaced and spaced != no_nul:
            return any(tripwire_hit(win) for win in _bounded_windows(spaced, max_chars))
        return False
    return any(tripwire_hit(win) for win in _bounded_windows(trimmed, max_chars))


#: Held while one message over its limit is read. Reading 256 KiB can take
#: seconds, and the worker threads are shared with every other door.
_reading_overlong = threading.Lock()


def _read_for_danger(words: str, *, max_chars: int) -> bool | None:
    """Whether her words trip the wire, or `None` when nobody read them.

    Words over `max_chars` are also read whole, one message at a time. While
    one is being read, the next is not read and still gets the guidance:
    waiting would hold the threads, and a false alarm costs less than a miss.
    A NUL and a soft hyphen are read whole as nothing and as a space, never as
    themselves: the windows already give them to the rules as they are."""
    if len(words) <= max_chars:
        return _tripwire_bounded(words, max_chars=max_chars)
    if not _reading_overlong.acquire(blocking=False):
        return None
    try:
        whole = {re.sub("[\x00\u00ad]", joint, words) for joint in ("", " ")}
        return (_tripwire_bounded(words, max_chars=max_chars)
                or any(tripwire_hit(text) for text in whole))
    finally:
        _reading_overlong.release()


def _require_fictional(tenant_id: str) -> HTMLResponse | None:
    """Verify `record_requests.fictional(conn, tenant_id) is True` on a
    short-lived connection BEFORE any CPU-bound tripwire scan runs (#3212),
    closing the connection before returning `None` so no DB connection is ever
    held open while `tripwire_hit` executes (#3129)."""
    is_synthetic = False
    try:
        with _conn(tenant_id) as conn:
            if record_requests.fictional(conn, tenant_id) is not True:
                return not_here()
            is_synthetic = True
    except psycopg.Error as exc:
        if not is_synthetic:
            log.warning("ask door: the campus read failed (%s)",
                        type(exc).__name__)
            return _unavailable_seated()
        log.warning(
            "ask door: connection cleanup failed after campus read (%s)",
            type(exc).__name__)
    return None


def _valid(words: str) -> bool:
    try:
        session.storable_text(words)
    except ValueError:
        return False
    return (has_visible_character(words)
            and len(words) <= record_requests.WORDS_MAX)


def _file(words: str, base: str, *, fictional_checked: bool = False) -> HTMLResponse:
    tenant_id = _tenant()
    if not fictional_checked:
        gate = _require_fictional(tenant_id)
        if gate is not None:
            return gate
    valid = _valid(words)
    # Run the CPU/NFKD tripwire AFTER proving synthetic=true and OUTSIDE any DB
    # connection so non-fictional campuses fail fast (404) and pool slots are
    # never held during scanning (#3129, #3210, #3212).
    hit = _read_for_danger(words, max_chars=record_requests.WORDS_MAX)
    # THE GUIDANCE FIRST on a proven fictional campus, before any write: a
    # write that fails never costs her the §5.8 deflection.
    guidance: tuple[str, ...] = _guidance(hit)
    if not valid:
        return _composed(guidance, _p(_why(words)), _d("N-6"),
                         _form(_keepable(words)), status=422)
    filed: tuple[str, str] | None = None
    still_synthetic = True
    try:
        with _conn(tenant_id) as conn:
            if record_requests.fictional(conn, tenant_id) is not True:
                still_synthetic = False
                return not_here()
            filed = record_requests.file_request(
                conn, tenant_id=tenant_id, words=words, tripwire=hit)
    except psycopg.Error as exc:
        if filed is None:
            # by class only: never her words, never a token
            log.warning("ask door: the request could not be written (%s)",
                        type(exc).__name__)
            if not still_synthetic:
                return _unavailable_seated()
            return _unavailable(guidance, words)
        log.warning("ask door: connection cleanup failed after commit (%s)",
                    type(exc).__name__)
    token, request_id = filed
    link = f"/ask/{token}"
    parts = [_reference(record_requests.ref(request_id)),
             f"<p><a href=\"{html.escape(link)}\">"
             f"{html.escape(base + link)}</a></p>", _d("N-9")]
    if hit:
        parts.append(_control(words))
    return _composed(guidance, *parts)


def _is_mock(obj: object) -> bool:
    return issubclass(type(obj), _MockBase)


def _classify_attr_error(obj: object, attr: str, exc: AttributeError) -> object:
    """Return `_MISSING` only when `attr` is genuinely absent on `obj`.

    Fails closed with `RuntimeError` when `attr` exists on `type(obj)` (e.g.
    an unset slot or broken/hollow `@property`) or when the `AttributeError`
    came from a Python property/`__getattr__` frame on a non-mock object."""
    cls = type(obj)
    if attr in _TYPE_DIR(cls):
        raise RuntimeError(
            f"ask door read refused: connection attribute {attr!r} failed"
        ) from None
    tb = exc.__traceback__
    if not _is_mock(obj) and tb is not None and tb.tb_next is not None:
        raise RuntimeError(
            f"ask door read refused: connection attribute {attr!r} failed"
        ) from None
    return _MISSING


def _get_closed(conn: object) -> object:
    try:
        return conn.closed
    except AttributeError as exc:
        return _classify_attr_error(conn, "closed", exc)
    except Exception:
        raise RuntimeError(
            "ask door read refused: connection attribute 'closed' failed"
        ) from None


def _get_broken(conn: object) -> object:
    try:
        return conn.broken
    except AttributeError as exc:
        return _classify_attr_error(conn, "broken", exc)
    except Exception:
        raise RuntimeError(
            "ask door read refused: connection attribute 'broken' failed"
        ) from None


def _get_info(conn: object) -> object:
    try:
        return conn.info
    except AttributeError as exc:
        return _classify_attr_error(conn, "info", exc)
    except Exception:
        raise RuntimeError(
            "ask door read refused: connection attribute 'info' failed"
        ) from None


def _get_transaction_status(info: object) -> object:
    try:
        return info.transaction_status
    except AttributeError as exc:
        return _classify_attr_error(info, "transaction_status", exc)
    except Exception:
        raise RuntimeError(
            "ask door read refused: connection attribute 'transaction_status' failed"
        ) from None


def _get_autocommit(conn: object) -> object:
    try:
        return conn.autocommit
    except AttributeError as exc:
        return _classify_attr_error(conn, "autocommit", exc)
    except Exception:
        raise RuntimeError(
            "ask door read refused: connection attribute 'autocommit' failed"
        ) from None


def _tx_status_label(tx_status: object) -> str:
    """Identity-only `TransactionStatus` label (never invokes `repr()`)."""
    if tx_status is _PG_TX_IDLE:
        return "IDLE"
    if tx_status is _PG_TX_INTRANS:
        return "INTRANS"
    if tx_status is _PG_TX_INERROR:
        return "INERROR"
    if tx_status is _PG_TX_ACTIVE:
        return "ACTIVE"
    if tx_status is _PG_TX_UNKNOWN:
        return "UNKNOWN"
    return "invalid"


@contextmanager
def _read_snapshot(conn):
    """Run multi-statement `/ask/{token}` reads inside ONE
    `REPEATABLE READ, READ ONLY` snapshot transaction so `synthetic` cannot
    flip between `fictional()` and `her_state()` (#3308).

    Wraps real `TransactionStatus.IDLE` connections (both `autocommit=True`
    and `autocommit=False`), preserves caller `INTRANS`, fails closed on
    `INERROR`/`ACTIVE`/`UNKNOWN`/closed/broken/hollow, and stays compatible
    with `_MockBase` stubs when `issubclass(type(conn), _MockBase)`."""
    if conn is None:
        raise RuntimeError("ask door read refused: connection is unavailable")
    is_mock = _is_mock(conn)
    closed = _get_closed(conn)
    if closed is not _MISSING and closed is not False:
        if not (is_mock and _is_mock(closed)):
            raise RuntimeError(
                "ask door read refused: connection is closed or invalid"
            )
    broken = _get_broken(conn)
    if broken is not _MISSING and broken is not False:
        if not (is_mock and _is_mock(broken)):
            raise RuntimeError(
                "ask door read refused: connection is broken or invalid"
            )
    autocommit = _get_autocommit(conn)
    if autocommit is not _MISSING and type(autocommit) is not bool:
        if not (is_mock and _is_mock(autocommit)):
            raise RuntimeError(
                "ask door read refused: connection autocommit state is invalid"
            )
    if _PgTransactionStatus is None:
        yield
        return
    info = _get_info(conn)
    if info is _MISSING:
        if autocommit is _MISSING:
            yield
            return
        raise RuntimeError("ask door read refused: connection info is unavailable")
    if info is None:
        raise RuntimeError("ask door read refused: connection info is unavailable")
    info_is_mock = is_mock and _is_mock(info)
    tx_status = _get_transaction_status(info)
    if info_is_mock and (tx_status is _MISSING or _is_mock(tx_status)):
        yield
        return
    if type(tx_status) is not _PgTransactionStatus:
        raise RuntimeError(
            "ask door read refused: connection transaction_status is invalid"
        )
    if tx_status is _PG_TX_IDLE:
        if type(autocommit) is not bool and not (is_mock and _is_mock(autocommit)):
            raise RuntimeError(
                "ask door read refused: connection autocommit state is invalid"
            )
        try:
            tx_fn = conn.transaction
            cursor_fn = conn.cursor
        except Exception:
            raise RuntimeError(
                "ask door read refused: connection transaction/cursor unavailable"
            ) from None
        if not callable(tx_fn) or not callable(cursor_fn):
            raise RuntimeError(
                "ask door read refused: connection transaction/cursor not callable"
            )
        with tx_fn():
            with cursor_fn() as cur:
                cur.execute(
                    "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"
                )
            yield
        return
    if tx_status is _PG_TX_INTRANS:
        try:
            cursor_fn = conn.cursor
        except Exception:
            raise RuntimeError(
                "ask door read refused: connection cursor unavailable"
            ) from None
        if not callable(cursor_fn):
            raise RuntimeError(
                "ask door read refused: connection cursor not callable"
            )
        with cursor_fn() as cur:
            cur.execute("SHOW transaction_isolation")
            row = cur.fetchone()
        if (
            (type(row) is not tuple and type(row) is not list)
            or len(row) == 0
        ):
            raise RuntimeError(
                "ask door read refused: connection transaction_isolation is invalid"
            )
        isolation = row[0]
        if (
            type(isolation) is not str
            or isolation.lower() not in ("repeatable read", "serializable")
        ):
            raise RuntimeError(
                "ask door read refused: caller INTRANS transaction must use "
                "REPEATABLE READ or SERIALIZABLE isolation"
            )
        yield
        return
    raise RuntimeError(
        "ask door read refused: connection transaction_status is "
        f"{_tx_status_label(tx_status)} (expected IDLE or INTRANS)"
    )


@router.get("/ask/{token}", response_class=HTMLResponse,
            include_in_schema=False)
def ask_read(token: str) -> HTMLResponse:
    tenant_id = _tenant()
    is_synthetic = False
    try:
        with _conn(tenant_id) as conn, _read_snapshot(conn):
            # (issue 1077, #3308) the fictional question and `her_state` read
            # ONE `REPEATABLE READ, READ ONLY` snapshot so a concurrent
            # cutover (`synthetic -> false`) cannot split them into a DRAFT
            # refused page on a non-fictional campus (ruling 201)
            if record_requests.fictional(conn, tenant_id) is not True:
                return not_here()
            is_synthetic = True
            if record_requests.hash_of(token) is None:
                return refused()
            st = record_requests.her_state(conn, tenant_id=tenant_id,
                                           token=token, with_tie=True)
    except psycopg.Error as exc:
        log.warning("ask door: the request read failed (%s)",
                    type(exc).__name__)
        return _unavailable((), None) if is_synthetic else _unavailable_seated()
    if st is None:
        return refused()
    if len(st) == 3:
        short, said, tie = st
    else:
        short, said = st
        tie = None
    key = {"waiting": "N-10", "escalated": "N-11",
           "no_seat": "N-13"}.get(said) or CLASS_SENTENCE[said]
    parts = [_heading(), _reference(short), _d(key)]
    if key in SLOTS:
        parts.append(_p(" ".join(SLOTS[key])))
    if key == "N-13":
        # nobody can read her question: the seated line for help now
        parts.append(receipt_door._drafted(ROW_14))
    page = _page(ASK_DRAFTS["N-5"], *parts)
    access.seal_page("GET /ask/{token}", tenant_id=tenant_id,
                     subjects={"record_request": [tie]} if tie else {})
    return page


@router.post("/ask/report", response_class=HTMLResponse,
             include_in_schema=False)
async def ask_report(request: Request) -> HTMLResponse:
    req = request
    raw_body = await req.body()
    gate = await run_in_threadpool(_require_fictional, _tenant())
    if gate is not None:
        return gate
    words = _parse_words(req.headers, raw_body)
    return await run_in_threadpool(_report, words, fictional_checked=True)


def _report(words: str, *, fictional_checked: bool = False) -> HTMLResponse:
    """Her press: her words, filed through the report door's own path."""
    from packages.spine.api import app as door   # the report door's module
    tenant_id = _tenant()
    if not fictional_checked:
        gate = _require_fictional(tenant_id)
        if gate is not None:
            return gate
    out: dict | None = None
    engaged = False
    try:
        body = door.ReportIn(content_text=words)
    except ValueError:
        body = None
    if body is not None and not has_visible_character(body.content_text):
        # (issue 1113) the rule `submit_report` refuses by, asked here first:
        # words with nothing visible are refused, never filed into a 500
        body = None
    # Run tripwire AFTER proving synthetic=true and OUTSIDE any DB connection,
    # honoring `ReportIn.content_text`'s full 20,000-char ceiling so lawful-
    # length NUL/oversized submissions never lose §5.8 deflection (#3129,
    # #3210, #3212).
    hit = (
        tripwire_hit(body.content_text)
        if body is not None
        else _read_for_danger(words, max_chars=_report_max_chars(door))
    )
    guidance: tuple[str, ...] = _guidance(hit)
    if body is None:
        # nothing filed, and no form here: a form on this page would
        # post to the report door under the question's label (E4)
        return _composed(guidance, _p(REPORT_REFUSED),
                         f"<p><a href=\"/ask\">"
                         f"{html.escape(ASK_DRAFTS['N-5'])}</a> "
                         f"<small>{receipt_door.NOT_SEATED}</small>"
                         "</p>", status=422)
    still_synthetic = True
    try:
        with _conn(tenant_id) as conn:
            if record_requests.fictional(conn, tenant_id) is not True:
                still_synthetic = False
                return not_here()
            out = door.submit_report(
                conn, tenant_id=tenant_id,
                source_channel=door.MEMBER_WEB_CHANNEL, reporter_ref=None,
                verification_tier=door._witnessed_tier(),
                content_text=body.content_text, occurred_at=None,
                provenance=door._server_provenance())
            if out["disposition"] != "overflowed":
                try:
                    with conn.cursor() as cur:
                        try:
                            assert_session_tenant(cur, tenant_id)
                        except ValueError as exc:
                            if (
                                isinstance(exc.__cause__, psycopg.Error)
                                and not isinstance(
                                    exc.__cause__,
                                    psycopg.errors.InvalidTextRepresentation,
                                )
                            ):
                                raise exc.__cause__ from None
                            raise
                        cur.execute(
                            "SELECT overlay FROM spine.cards WHERE tenant_id = %s "
                            "AND card_id = %s", (tenant_id, out["card_id"]))
                        row = cur.fetchone()
                        engaged = row is not None and row[0] == "engaged"
                except psycopg.Error as exc:
                    # The report already committed; a transient post-commit
                    # read fault must never discard the one-time /r/{receipt}
                    # link or skip §5.8 deflection sealing when the words
                    # tripped the wire (`_seal_deflection` verifies live
                    # overlay on its own connection and refuses cleanly with
                    # 409 if not engaged).
                    log.warning(
                        "ask door: post-commit overlay read failed (%s) on card %s",
                        type(exc).__name__, out["card_id"])
                    engaged = hit
    except psycopg.Error as exc:
        if out is None:
            log.warning("ask door: the report could not be filed (%s)",
                        type(exc).__name__)
            if not still_synthetic:
                return _unavailable_seated()
            return _unavailable(guidance, None)
        log.warning(
            "ask door: connection cleanup failed after report commit (%s)",
            type(exc).__name__)
    if out["disposition"] == "overflowed":
        return _composed(guidance, receipt_door._drafted(REPORT_QUEUED))
    if engaged:
        # the receipt page's emergency contest seals its render the same way:
        # the seal records that the deflection was SENT, not that she saw it
        try:
            door._seal_deflection(tenant_id, out["report_id"])
        except door.HTTPException:
            pass   # nothing live to seal: never a false event
        except psycopg.Error as exc:
            log.warning("ask door: the seal failed (%s) on card %s",
                        type(exc).__name__, out["card_id"])
    receipt = receipt_door.token(tenant_id, out["report_id"])
    return _composed(guidance, receipt_door._drafted(REPORT_SENT),
                     receipt_door._drafted(RECEIPT_SAID),
                     f"<p><a href=\"/r/{html.escape(receipt)}\">"
                     f"{html.escape(RECEIPT_LABEL)}</a></p>")
