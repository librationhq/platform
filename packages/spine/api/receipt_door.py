"""THE RECEIPT'S DOOR — a receipt opens that one report's status and nothing
else (the founder's ruling 144 of 2026-09-30, `exchange/RULINGS_2026-09-30.md`).

**WHOSE, AND UNDER WHAT.** Investigator 4732's plan MB-1 (PLAN-V2 §1–§3), door
4740's re-check (SAFE) and the hand's adjudication of its advisories; the
witnesses are maker 4766's (`tests/test_member_door.py`, journey 1's legs, the
deflection and preflight teeth); built by maker 4795 (Claude Opus 5.5).

**WHAT HAPPENS.** `POST /api/reports` hands a web reporter on a fictional
campus a `token`: her report's id and an HMAC over (campus, report), 43
characters of base64url. `GET /r/{receipt}` (`api/app.py::report_read`) reads
it back with `read`, which touches no database, then asks `status` for her
report's state and `render`s it. A receipt that does not verify, a report
that does not exist, and a campus that is not fictional all get ONE page,
`refused_page()`, byte for byte; a database that cannot answer gets
`unavailable_page()`. Nothing here writes.

**WHAT THE PAGE NEVER SHOWS** (PLAN-V2 §2): any other report — a merged card
reads as a state this page cannot say (D10), never as a join that tells her
another report exists (door 4740's A1; D10m is the founder's to seat) — nor a
reporter, a contact, an operator's name, the raw `owner_ref`, her words, the
report or card id, an audience, a literal or a reason a human typed. Its only
filled slots are a place label through `templates._place`'s NAMEABLE gate and
a role-typed node's label, each through the person-data register and escaped.
The register checks addresses and telephone numbers, not names, so a
role-typed node labelled with a person's name prints that name: only the
graph's labels keep a person off this page (door 5087's A8; 2026-10-12).

**THE WORDS.** `SEATED` is the founder's §3 table
(`exchange/SEATED_SENTENCES_2026-09-24.md`), byte for byte, shown only where
its slots fill. `DRAFTS`, D11 and D12 are the hand's drafts, each shown with
`NOT_SEATED` (ruling 69) and only on a fictional campus. `TITLE`, `REFUSED`,
`UNAVAILABLE` are the hand's words under ruling 100, shown on any campus.
`REENTERED_TRIAGE` is shown only on a fictional campus's status page. These
words are his to strike or amend. Every page carries "DRAFT, not locked"
once, through `ride_back._html`, until his member design round (ruling 147).
The page is English (`lang=en`): a member's language on the record
(his decision of 2026-10-01) is another unit's.

**HER LINK MAY FILE ONE** (the founder's ruling 261 of 2026-10-13,
exchange/RULINGS_2026-10-13.md:11, "Yes to both"): the receipt proves the
contest, and her link may file one. Her
report's page ends with the contest form, after D12, and D12 says so: "see
this page and contest in your name". The form posts back to the page's own
address (`POST /r/{receipt}`, `api/app.py`), so the receipt never appears in
the page. The receipt proves the contest exactly as the report door's JSON
contest does. An appeal's own page has no form and keeps D12's first words.
~~ponytail: an emergency-worded contest filed here is answered with her
page … A rendered deflection on this route is the upgrade.~~ — round 8,
2026-10-13 (doors 5063 and 5064, B1): an emergency-worded contest filed here
is answered with the §5.8 deflection page (`deflection_page`). When the
contest engaged her card, the route seals that render as the member page's
callback does (`redirect.deflection_sealed`, the card to `contact_attempted`,
so the governed handoff's pass 1 takes it). When it is queued, the page says
honestly that what she said waits in line, and nothing is sealed, since
nothing is engaged yet; its card engages at the drain, as a queued emergency
report's does (ruling 246's lane).
The server seals as it composes the page: the seal records that the
deflection was SENT, not that she saw it, and no record may read it as "she
saw the guidance" (doors 5063 and 5064, round-7 A2; 2026-10-13).

**A CONTEST, FIRST** (the founder's ruling 252; the appeals' round 5b,
2026-10-12). When she has said through the report door that her report's
handling was wrong, her page leads with that contest, before any row below,
`returned` too: that a named human holds it, never which (ruling 215's
interim), then the answer's outcome, a record-expired one citing its policy
and never a date of the record (`appeal.receipt`). These are the hand's
drafts, each marked `NOT_SEATED`; the seat's typed reason is not shown,
as above. The contest is read only through this receipt: MB-1 deleted the
read keyed by an id.

**BEFORE ANY REAL CAMPUS** (PLAN-V2 §1.2, D-1, verbatim): "Before any real
campus: this receipt is keyed by the operator-session secret
`SPINE_SESSION_SECRET`, so rotating that secret voids every receipt a person
holds; a dedicated receipt key held as current-plus-previous, or a stored
per-report token, is owed first (PR-184)." Also owed then: an access log that
does not keep the request path, which today records the receipt as it records
`/n/{token}` (PLAN-V2 §1.8). The receipt carries the report id in clear; it
names nothing the open queue does not serve today (Q-13). Two more ceilings,
named (door 4818's A5; door 5087's A4; 2026-10-12): a receipt never expires
(PLAN-V2 F-6, his to set); and with `SPINE_SESSION_SECRET` unset each process
signs with its own ephemeral key (`session._secret`), so a receipt stops
opening after a restart and on another worker.

**COUPLED TO THE RIDE-BACK PAGE** (door 4740's A12): this page is
`ride_back._html`'s shell, `ride_back.SAFETY` and `DRAFT_MARK`, and
`ride_back._place_of`'s place rule; a change to any of them moves this page.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import html
import uuid
from typing import NamedTuple

from packages.spine import appeal, ride_back
from packages.spine.api import session
from packages.spine.pii import non_fictional_pii
from packages.spine.tenancy import assert_session_tenant
from packages.spine.understand.prompts import graph_release_in_force

# ── THE HAND'S WORDS, UNDER RULING 100 (his to strike or amend) ──
# TITLE/REFUSED/UNAVAILABLE: any campus; REENTERED_TRIAGE: fictional status only.
TITLE = "Report status"
REFUSED = ("This link does not open a report here. Check that the whole link "
           "was copied. To tell the campus about a problem, make a new "
           "report.")
UNAVAILABLE = "This page cannot be shown right now. Please try again later."
#: When the campus turned her report away and the verdict was the error
#: (J-1.outsider, ruling 117), in the register of the seated reporter's
#: return (§3, whose not-campus row this answers). What happened, who is
#: answerable (the campus), what is not known yet, and what she need not do;
#: it claims no telling that never happened. Moved from `api/app.py`.
REENTERED_TRIAGE = (
    "Your report was looked at again. The campus had decided it was not "
    "something the campus can act on, and that decision was wrong. It is "
    "back with the campus, and a person will look at it next. We do not "
    "know yet who will handle it. You do not need to report it again.")

# ── HIS SEATED WORDS (§3, 2026-09-24), byte for byte, slots unfilled ────────
SEATED = {
    "received": "We have your report about {place}. It is with the campus. "
                "This page will say what happens next.",
    "routed": "Your report about {place} has been given to {owner role}.",
    "done": "The work you reported at {place} has been recorded as done.",
    "closed_verified": "Your report about {place} is closed. The fix held.",
    "closed_unverified": "Your report about {place} is closed. We could not "
                         "confirm the fix with anyone. If it has not been put "
                         "right, tell us again.",
    # its first sentence only: the second promises an appeal that does not
    # exist until MB-4 (PLAN-V2 F-2), so DRAFTS["not_campus"] follows it.
    "not_campus": "Your report is not something the campus can act on.",
}

# ── THE HAND'S DRAFTS (ruling 69: marked, fictional campus only) ────────────
NOT_SEATED = "DRAFT — not seated"
DRAFTS = {
    "received": "We have your report. It is with the campus. This page will "
                "say what happens next.",
    "unrouted": "We have your report. The campus has not yet decided who will "
                "handle it. A person will look at it next.",
    "routed": "Your report has been given to the people responsible for it.",
    "done": "The work you reported has been recorded as done.",
    "closed_verified": "Your report is closed. The fix held.",
    "closed_unverified": "Your report is closed. We could not confirm the fix "
                         "with anyone. If it has not been put right, tell us "
                         "again.",
    "not_campus": "If you think that is wrong, report it again and say why.",
    "reopened": "Your report was opened again. We do not know yet what "
                "happens next.",
    "unknown": "The campus has your report, but this page cannot say where it "
               "is now.",
}
NO_NEED_TO_REPORT_AGAIN = "You do not need to report it again."
#: D12. ~~"Anyone with this link can see this page, so keep it to
#: yourself."~~ — the founder's ruling 261 (2026-10-13) widens it, on her
#: report's page, to say what the link can do now. DRAFT under the mark until
#: his weekly lock (`exchange/SHEET-DRAFTS.md`).
ANYONE_WITH_THE_LINK = ("Anyone with this link can see this page and contest "
                        "in your name, so keep it to yourself.")
#: D12's first words, kept for an un-anchored appeal's own page, which has no
#: form: its link can see the page and nothing more (round 7). DRAFT.
ANYONE_WITH_THE_APPEAL_LINK = ("Anyone with this link can see this page, so "
                               "keep it to yourself.")
#: The §5.8 deflection her receipt page answers an emergency contest with
#: (round 8). The heading and the first two sentences are the member
#: page's own deflection (`web/src/ReportPage.tsx`); the last is new. All are
#: the hand's words, DRAFT under the mark (`exchange/SHEET-DRAFTS.md`).
DEFLECTION_HEADING = "If someone may be in danger, call 911 now"
DEFLECTION_SAYS = (
    "Your words suggest this could be an emergency.",
    "Call 911, or Campus Safety at 555-0199 (demo) — a person answers, "
    "immediately.")
CONTEST_RECEIVED = "We received what you said, and the campus will see it too."
CONTEST_QUEUED = ("We saved what you said, but it is still waiting in line. "
                  "Do not wait for it.")
#: The contest form's words (ruling 261), the member page's own (DRAFT).
CONTEST_LABEL = "What is wrong with how this was handled?"
CONTEST_BUTTON = "Say this is wrong"
#: The states whose page adds D11 (PLAN-V2 §1.4).
_STILL_OPEN = {"received", "unrouted", "routed", "reopened"}

# ── THE STATE, READ OFF THE CARD'S TUPLE (PLAN-V2 §1.3) ─────────────────────
#: base → key; `None` means the resolve track decides.
BASE_KEY = {
    "received": "received", "understanding": "received",
    "triage_review": "received", "triaged": "received",
    "routing_exception": "unrouted",
    "active": None, "resolved_pending_proof": None,
    "resolved": "closed_verified",
    "closed_unverified": "closed_unverified",
    "closed_not_campus": "not_campus",
    "merged": "unknown",   # door 4740's A1: never "joined with another"
    "reopened_for_correction": "reopened",
}
RESOLVE_KEY = {
    "none": "unknown",
    "owner_assigned": "routed", "acknowledged": "routed",
    "in_progress": "routed",
    "work_done": "done", "verified_resolved": "done",   # D-6: done until proof
    "closed_unverified": "unknown",
}
#: The owner's node types whose label may fill `{owner role}` (D-7): a seat,
#: a team, a unit — never a person or any other node the route names.
ROLE_TYPES = ("duty_seat", "response_team", "org_unit")

# ── THE CAPABILITY (PLAN-V2 §1.2) ───────────────────────────────────────────
#: The MAC's own prefix: no other signature under the same key (the operator
#: session's, the email stop link's) can read as a receipt.
_DOMAIN = b"libration.receipt\x00"
#: An un-anchored appeal's own receipt (ruling 252; the appeals' round 5b,
#: 2026-10-12): the same shape over the appeal's id, under its own prefix,
#: so a report's receipt never reads as an appeal's, nor the reverse.
APPEAL_DOMAIN = b"libration.appeal\x00"
QUEUE_DOMAIN = b"libration.queue-receipt\x00"


def _mac(tenant_id: str, report: bytes, domain: bytes = _DOMAIN) -> bytes:
    # ponytail: one key, no keyring — the operator-session secret; the
    # upgrade is the module docstring's "Before any real campus" line.
    return hmac.new(session._secret(),
                    domain + uuid.UUID(str(tenant_id)).bytes + report,
                    hashlib.sha256).digest()[:16]


def token(tenant_id: str, report_id: str, domain: bytes = _DOMAIN) -> str:
    """Her receipt: the report's 16 bytes and 16 of their MAC, base64url
    without padding — 43 characters. (`domain=APPEAL_DOMAIN`: an
    un-anchored appeal's, over its id.)"""
    report = uuid.UUID(str(report_id)).bytes
    return base64.urlsafe_b64encode(
        report + _mac(tenant_id, report, domain)).rstrip(b"=").decode("ascii")


def read(receipt: str, tenant_id: str,
         domain: bytes = _DOMAIN) -> str | None:
    """The report id THIS campus's key signed, or None — touching no
    database. One spelling opens: the decoded bytes must re-encode to the
    receipt exactly, which refuses the sibling last characters, `+`, `/`
    and padding. (Not `session._b64d`: it is lenient.)"""
    if len(receipt) != 43:
        return None
    try:
        # a character outside ASCII raises ValueError here too
        raw = base64.b64decode(receipt + "=", altchars=b"-_", validate=True)
    except ValueError:  # binascii.Error is one
        return None
    if (len(raw) != 32
            or base64.urlsafe_b64encode(raw).rstrip(b"=").decode() != receipt
            or not hmac.compare_digest(raw[16:],
                                       _mac(tenant_id, raw[:16], domain))):
        return None
    return str(uuid.UUID(bytes=raw[:16]))


# ── THE STATUS (one statement, then the slots) ──────────────────────────────
class Status(NamedTuple):
    key: str
    card_id: str    # for a later answer keyed by the receipt; never rendered
    place: str | None
    role: str | None
    # ruling 252 (round 5b): her contest's words, shown first, or None
    contest: str | None = None
    emergency_guidance: bool = False
    watch_guidance: bool = True
    guidance_available: bool = True


_STATUS = (
    "SELECT r.card_id, c.base, c.resolve, EXISTS (SELECT 1 FROM "
    "spine.event_staging s WHERE s.tenant_id = c.tenant_id "
    "AND s.card_id = c.card_id AND s.literal = 'card.reterminalized' "
    "AND s.payload ? 'verdict_error'), (SELECT s.payload->>'owner_ref' FROM "
    "spine.event_staging s WHERE s.tenant_id = c.tenant_id "
    "AND s.card_id = c.card_id AND s.literal = 'route.resolved' "
    "ORDER BY s.created_at DESC, s.staging_seq DESC LIMIT 1), c.overlay "
    "FROM spine.reports r JOIN spine.cards c ON c.tenant_id = r.tenant_id "
    "AND c.card_id = r.card_id JOIN spine.tenants t "
    "ON t.tenant_id = r.tenant_id AND t.synthetic "
    "WHERE r.tenant_id = %s AND r.report_id = %s")


def _role(conn, owner_ref: str | None) -> str | None:
    """`{owner role}`: the owner's label, when the owner is a role-typed node
    of the release in force and the label is clean; None otherwise."""
    release = graph_release_in_force(conn)
    if owner_ref is None or release is None:
        return None
    with conn.cursor() as cur:
        cur.execute("SELECT label FROM graph.nodes WHERE release_id = %s "
                    "AND node_id = %s AND node_type = ANY(%s)",
                    (release, owner_ref, list(ROLE_TYPES)))
        row = cur.fetchone()
    return row[0] if row and not non_fictional_pii(row[0]) else None


def status(conn, tenant_id: str, report_id: str) -> Status | None:
    """Her report's status on this fictional campus, or None — no such
    report here, or a campus that is not fictional. The caller has set the
    session's tenant; this asserts it."""
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(_STATUS, (tenant_id, report_id))
        row = cur.fetchone()
    if row is None:
        return None
    card_id, base, resolve, returned, owner_ref, overlay = row
    if base == "triaged" and returned:
        key = "returned"
    else:
        key = BASE_KEY[base] or RESOLVE_KEY[resolve]
    place = role = None
    seated = SEATED.get(key, "")
    if "{place}" in seated:
        try:
            place = ride_back._place_of(conn, tenant_id, str(card_id))
        except ValueError:   # no lawful place: the draft says it instead
            place = None
    if "{owner role}" in seated:
        role = _role(conn, owner_ref)
    with conn.cursor() as cur:
        contest = appeal.receipt(cur, tenant_id=tenant_id, report_id=report_id)
    return Status(
        key, str(card_id), place, role, contest,
        emergency_guidance=(base != "merged" and overlay in
                            ("engaged", "contact_attempted")),
        watch_guidance=base not in ("resolved", "closed_unverified",
                                   "closed_not_campus", "merged"),
        guidance_available=base != "merged")


# Marked draft words for the already-authorized fictional receipt surface.
# A hold means guidance applies; it establishes neither danger nor contact.
GUIDANCE_WORDS = {
    "heading": "If someone may be in danger, call 911 now",
    "body": "If someone may be in danger, call 911 or Campus Safety at "
            "555-0199 (demo). Do not wait for this page.",
    "continuation": "Your report is still with the campus. This guidance "
                    "does not mean that anyone has been contacted.",
    "mark": NOT_SEATED,
}


def guidance_status(st: Status) -> dict:
    """Only presentation state for the report whose receipt was checked.

    No raw reason, run/card/report id, human identity or survivor relation.
    Finishing this watch is not a promise that a later reopened report can
    never change: the saved receipt remains the manual recovery path.
    """
    if not st.guidance_available:
        return {"available": False}
    return {"available": True, "emergency_guidance": st.emergency_guidance,
            "watch": st.watch_guidance,
            "words": dict(GUIDANCE_WORDS) if st.emergency_guidance else None}


# ── THE PAGE (D-3's server shape; the member design round replaces it) ──────
def _p(sentence: str) -> str:
    return f"<p>{html.escape(sentence)}</p>"


def _drafted(sentence: str) -> str:
    return f"<p>{html.escape(sentence)} <small>{NOT_SEATED}</small></p>"


def _filled(sentence: str, place: str | None, role: str | None) -> str | None:
    """The seated sentence with its slots filled, or None if one cannot."""
    for slot, value in (("{place}", place), ("{owner role}", role)):
        if slot in sentence:
            if value is None:
                return None
            sentence = sentence.replace(slot, value)
    return sentence


def _page(*said: str) -> str:
    return ride_back._html(TITLE, _p(ride_back.SAFETY),
                           f"<h1>{html.escape(TITLE)}</h1>", *said)


def _form() -> str:
    """The contest form (ruling 261). No `action`: it posts to the page's own
    address, so the receipt is never written into the page. No `<p>`: the
    page's sentences are its paragraphs."""
    return ("<form method=post><label for=why>"
            f"{html.escape(CONTEST_LABEL)}</label> <small>{NOT_SEATED}</small>"
            "<br><textarea id=why name=why required maxlength=20000 rows=3>"
            f"</textarea><br><button type=submit>{html.escape(CONTEST_BUTTON)}"
            "</button></form>")


def render(st: Status) -> str:
    """Her status page: the safety line, the title, what it says of her
    report, D11 while it is still open, D12, and the page's mark."""
    if st.key == "returned":
        said = [_p(REENTERED_TRIAGE)]
    else:
        seated = SEATED.get(st.key)
        filled = seated and _filled(seated, st.place, st.role)
        said = [_p(filled)] if filled else []
        if not filled or st.key == "not_campus":   # F-2: his first sentence,
            said.append(_drafted(DRAFTS[st.key]))  # then the draft's second
    if st.contest:   # ruling 252: her contest leads, before `returned` too
        said.insert(0, _drafted(st.contest))
    if st.key in _STILL_OPEN:
        said.append(_drafted(NO_NEED_TO_REPORT_AGAIN))
    said.append(_drafted(ANYONE_WITH_THE_LINK))
    said.append(_form())    # ruling 261: her link may file a contest
    # Every existing report page gets the same enhancement shell, including
    # its existing unknown/merged shape. Only the capability-checked JSON may
    # supply updates; merged is unavailable there and discloses no survivor.
    # Reads never seal a render. The contest/status and editable form survive.
    content = ""
    if st.emergency_guidance:
        content = (f'<h2 id="receipt-guidance-heading">'
                   f'{html.escape(GUIDANCE_WORDS["heading"])}</h2>'
                   + _drafted(GUIDANCE_WORDS["body"])
                   + _drafted(GUIDANCE_WORDS["continuation"]))
    block = ('<section id="report-guidance" data-report-guidance '
             'aria-live="assertive" aria-atomic="true">'
             + content + '</section>'
             '<div id="guidance-updates" role="status" aria-live="polite">'
             'Automatic guidance updates have not started. '
             '<a href="" target="_blank" rel="noreferrer">'
             'Open the latest status in another tab</a>. '
             f'<small>{NOT_SEATED}</small></div>'
             '<script type="module" src="/assets/receipt-guidance.js"></script>')
    # Safety/title lead, then the leading contest (R252), or the first status
    # sentence where there is no contest. No server-rendered form is replaced.
    said.insert(1, block)
    return _page(*said)


def render_queued(emergency: bool, *, said: str | None = None) -> str:
    """The queue receipt shows no payload, identity, count or quarantine reason."""
    guidance = ''
    if emergency:
        guidance = (f'<h2 id="receipt-guidance-heading">'
                    f'{html.escape(GUIDANCE_WORDS["heading"])}</h2>'
                    + _drafted(GUIDANCE_WORDS['body'])
                    + _drafted(GUIDANCE_WORDS['continuation']))
    return _page(
        _drafted(said if said is not None else
                 'Received, and waiting in line. Your submission is saved but has not yet been opened.'),
        '<section id="report-guidance" data-report-guidance aria-live="assertive" '
        'aria-atomic="true">' + guidance + '</section>',
        '<div id="guidance-updates" role="status" aria-live="polite">'
        'Automatic guidance updates have not started. '
        '<a href="" target="_blank" rel="noreferrer">Open the latest status in another tab</a>. '
        f'<small>{NOT_SEATED}</small></div>',
        _drafted(ANYONE_WITH_THE_APPEAL_LINK),
        '<script type="module" src="/assets/receipt-guidance.js"></script>')


def appeal_said(conn, tenant_id: str, appeal_id: str) -> str | None:
    """An un-anchored appeal's words for its own receipt's page, on a
    fictional campus only (as `status`); None otherwise. Its receipt is
    minted only for the person whose appeal opened (`api/app.py::_appeal`),
    so each reads her own appeal and never another's answer."""
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute("SELECT 1 FROM spine.tenants WHERE tenant_id = %s "
                    "AND synthetic", (tenant_id,))
        if cur.fetchone() is None:
            return None
        return appeal.receipt(cur, tenant_id=tenant_id, appeal_id=appeal_id)


def render_appeal(said: str) -> str:
    """An un-anchored appeal's page: the safety line, the title, what it
    says of her appeal, D12, and the page's mark."""
    return _page(_drafted(said), _drafted(ANYONE_WITH_THE_APPEAL_LINK))


def deflection_page(queued: bool) -> str:
    """The §5.8 deflection for an emergency contest from her receipt page:
    the safety line, the heading, the two deflection sentences, then that
    what she said was received, or, when queued, that it waits in line."""
    return ride_back._html(
        DEFLECTION_HEADING, _p(ride_back.SAFETY),
        f"<h1>{html.escape(DEFLECTION_HEADING)}</h1>",
        *(_drafted(s) for s in DEFLECTION_SAYS),
        _drafted(CONTEST_QUEUED if queued else CONTEST_RECEIVED))


def refused_page() -> str:
    """The one page for every link that opens nothing here."""
    return _page(_p(REFUSED))


def unavailable_page() -> str:
    """The page when the database cannot answer."""
    return _page(_p(UNAVAILABLE))
