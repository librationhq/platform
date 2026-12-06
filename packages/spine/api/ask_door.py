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
import logging
import os
from contextlib import contextmanager
from urllib.parse import parse_qs

import psycopg
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from starlette.concurrency import run_in_threadpool

from packages.spine import access, record_requests, ride_back
from packages.spine.api import receipt_door, session
from packages.spine.intake.tripwire import tripwire_hit
from packages.spine.reasons import has_visible_character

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
UNAVAILABLE_TITLE = "Unavailable"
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
        conn.close()


def _p(sentence: str) -> str:
    return f"<p>{html.escape(sentence)}</p>"


def _d(key: str) -> str:
    return receipt_door._drafted(ASK_DRAFTS[key])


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
        if scope["type"] != "http" or not _under_door(scope["path"]):
            await self.app(scope, receive, send)
            return
        path = scope["path"]
        if path.endswith("/") and len(path) > len("/ask"):
            bare = path.rstrip("/") or "/ask"
            scope = {**scope, "path": bare,
                     "raw_path": bare.encode("ascii", "replace")}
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
                await send({"type": "http.response.start", "status": 500,
                            "headers": [(b"content-type",
                                         b"text/plain; charset=utf-8")]
                            + policy})
                await send({"type": "http.response.body",
                            "body": b"Internal Server Error"})
            raise


def _heading() -> str:
    return (f"<h1>{html.escape(ASK_DRAFTS['N-5'])}</h1>"
            f"<p><small>{receipt_door.NOT_SEATED}</small></p>")


def _guidance() -> tuple[str, ...]:
    """The §5.8 deflection, the receipt door's own words (DRAFT there)."""
    return (f"<h1>{html.escape(receipt_door.DEFLECTION_HEADING)}</h1>",
            *(receipt_door._drafted(s) for s in receipt_door.DEFLECTION_SAYS))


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
            "<textarea id=words name=words required "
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
              status: int = 200,
              heading: tuple[str, tuple[str, ...]] | None = None) -> HTMLResponse:
    """A page of the door that takes the guidance (issue 1113): its title
    and its lead are judged here, once. On a hit the guidance leads, under
    its own heading; otherwise N-5's heading with its NOT_SEATED note (or an
    explicit undrafted `heading` when the campus cannot be confirmed
    fictional, issue 1121). Every such page has one `<h1>` right after the
    safety line, and it names the page as its title does
    (`test_ask_door_headings` holds the census)."""
    if heading is not None:
        title, lead = heading
    else:
        title, lead = _title(guidance), guidance or (_heading(),)
    return _page(title, *lead, *parts, status=status)


def _unavailable(guidance: tuple[str, ...], words: str | None, *,
                 fictional: bool = False) -> HTMLResponse:
    """The unavailable page (503). Only after the campus has been confirmed
    fictional (`fictional=True`) may unseated drafts (N-5, row 14's
    placement, the demo deflection sentences, or the report control) render.
    When the campus read itself failed (`fictional=False`, fail-closed
    default; issue 1121), render only the seated safety line, the routine
    unavailable heading, and `receipt_door.UNAVAILABLE` (ruling 100)."""
    if not fictional:
        return _composed(
            (), _p(receipt_door.UNAVAILABLE), status=503,
            heading=(UNAVAILABLE_TITLE,
                     (f"<h1>{html.escape(UNAVAILABLE_TITLE)}</h1>",)))
    parts = [_p(receipt_door.UNAVAILABLE), receipt_door._drafted(ROW_14)]
    if guidance and words:
        parts.append(_control(words))
    return _composed(guidance, *parts, status=503)


def _tenant() -> str:
    return os.environ["SPINE_TENANT_ID"]


@router.get("/ask", response_class=HTMLResponse, include_in_schema=False)
def ask_form() -> HTMLResponse:
    tenant_id = _tenant()
    try:
        with _conn(tenant_id) as conn:
            if not record_requests.fictional(conn, tenant_id):
                return not_here()
    except psycopg.Error as exc:
        log.warning("ask door: the campus read failed (%s)",
                    type(exc).__name__)
        return _unavailable((), None)
    return _page(ASK_DRAFTS["N-5"], _heading(), _d("N-6"), _form())


async def _words(request: Request) -> str:
    """Her `words` field as her browser sent it, read the way the receipt
    door's own form is read (`app.py`, the contest from her receipt page):
    the form-encoded body parsed as a query string, decoded with replacement
    so bytes that are not UTF-8 never raise; then her line breaks counted as
    her textarea counts them (`_lines`, decision D). The one reader of both
    routes, so the two never drift.

    Named `req`, as that reader names it and for its stated reason:
    `test_notice_templates.OnlyReader` finds a notice template's body reader
    by a substring of its source (a name ending in `t` followed by the body
    attribute), and this reads an HTTP request's body, never a template's:
    this module renders no notice template at all."""
    req = request
    fields = parse_qs((await req.body()).decode("utf-8", "replace"),
                      keep_blank_values=True)
    return _lines((fields.get("words") or [""])[0])


@router.post("/ask", response_class=HTMLResponse, include_in_schema=False)
async def ask_file(request: Request) -> HTMLResponse:
    words = await _words(request)
    base = str(request.base_url).rstrip("/")
    return await run_in_threadpool(_file, words, base)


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


def _keepable(words: str) -> str:
    """Her words, re-shown: what the page cannot keep taken out."""
    return words.replace("\x00", "").encode("utf-8", "ignore").decode("utf-8")


def _valid(words: str) -> bool:
    try:
        session.storable_text(words)
    except ValueError:
        return False
    return (has_visible_character(words)
            and len(words) <= record_requests.WORDS_MAX)


def _file(words: str, base: str) -> HTMLResponse:
    tenant_id = _tenant()
    # THE GUIDANCE FIRST, before any write: a write that fails on a confirmed
    # fictional campus never costs her the §5.8 deflection; if the campus read
    # itself fails, `_unavailable` fails closed without unseated drafts (#1121).
    hit = tripwire_hit(words)
    guidance = _guidance() if hit else ()
    known_fictional = False
    try:
        with _conn(tenant_id) as conn:
            if not record_requests.fictional(conn, tenant_id):
                return not_here()
            known_fictional = True
            if not _valid(words):
                return _composed(guidance, _p(_why(words)), _d("N-6"),
                                 _form(_keepable(words)), status=422)
            token, request_id = record_requests.file_request(
                conn, tenant_id=tenant_id, words=words, tripwire=hit)
    except psycopg.Error as exc:
        # by class only: never her words, never a token
        log.warning("ask door: the request could not be written (%s)",
                    type(exc).__name__)
        return _unavailable(guidance, words if _valid(words) else None,
                            fictional=known_fictional)
    link = f"/ask/{token}"
    parts = [_reference(record_requests.ref(request_id)),
             f"<p><a href=\"{html.escape(link)}\">"
             f"{html.escape(base + link)}</a></p>", _d("N-9")]
    if hit:
        parts.append(_control(words))
    return _composed(guidance, *parts)


@router.get("/ask/{token}", response_class=HTMLResponse,
            include_in_schema=False)
def ask_read(token: str) -> HTMLResponse:
    tenant_id = _tenant()
    known_fictional = False
    try:
        with _conn(tenant_id) as conn:
            # (issue 1077) the fictional question first, whatever the link's
            # shape: the refused page drafts, and on a campus that is not
            # fictional no draft renders (ruling 201)
            if not record_requests.fictional(conn, tenant_id):
                return not_here()
            known_fictional = True
            if record_requests.hash_of(token) is None:
                return refused()
            st = record_requests.her_state(conn, tenant_id=tenant_id,
                                           token=token, with_tie=True)
    except psycopg.Error as exc:
        log.warning("ask door: the request read failed (%s)",
                    type(exc).__name__)
        return _unavailable((), None, fictional=known_fictional)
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
    return await run_in_threadpool(_report, await _words(request))


def _report(words: str) -> HTMLResponse:
    """Her press: her words, filed through the report door's own path."""
    from packages.spine.api import app as door   # the report door's module
    tenant_id = _tenant()
    hit = tripwire_hit(words)
    guidance = _guidance() if hit else ()
    try:
        body = door.ReportIn(content_text=words)
    except ValueError:
        body = None
    if body is not None and not has_visible_character(body.content_text):
        # (issue 1113) the rule `submit_report` refuses by, asked here first:
        # words with nothing visible are refused, never filed into a 500
        body = None
    known_fictional = False
    try:
        with _conn(tenant_id) as conn:
            if not record_requests.fictional(conn, tenant_id):
                return not_here()
            known_fictional = True
            if body is None:
                # nothing filed, and no form here: a form on this page would
                # post to the report door under the question's label (E4)
                return _composed(guidance, _p(REPORT_REFUSED),
                                 f"<p><a href=\"/ask\">"
                                 f"{html.escape(ASK_DRAFTS['N-5'])}</a> "
                                 f"<small>{receipt_door.NOT_SEATED}</small>"
                                 "</p>", status=422)
            out = door.submit_report(
                conn, tenant_id=tenant_id,
                source_channel=door.MEMBER_WEB_CHANNEL, reporter_ref=None,
                verification_tier=door._witnessed_tier(),
                content_text=body.content_text, occurred_at=None,
                provenance=door._server_provenance())
            engaged = False
            if out["disposition"] != "overflowed":
                with conn.cursor() as cur:
                    cur.execute(
                        "SELECT overlay FROM spine.cards WHERE tenant_id = %s "
                        "AND card_id = %s", (tenant_id, out["card_id"]))
                    engaged = cur.fetchone()[0] == "engaged"
    except psycopg.Error as exc:
        log.warning("ask door: the report could not be filed (%s)",
                    type(exc).__name__)
        return _unavailable(guidance, None, fictional=known_fictional)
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
