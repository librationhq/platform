"""M-4 · ESSENTIAL JOURNEY 1 — A MEMBER REPORTS A PROBLEM, walked as one story.

**THE UNIT (M-4, journey rehearsal 1 of 5).** Essential journey 1 from the
member's side: someone says something is wrong, by web or by text, and is
told it was received; a frightened person is sent to 911 first and the card
is HELD until a named human confirms the handoff; a report the machine cannot
place waits for a person instead of a guess; a member who lost her page can
only report again, and loses nothing when she does; a report the campus turned
away by mistake comes back to triage, and its reporter's read says so. ONE
fictional evening on
the living loop's campus (Loop Hall), ONE method, and the whole of it ends in
the route's export verified by the published verifier IN ITS OWN PROCESS
with the CA and the head pinned — and refused there once her report is
re-attributed to someone else.

**ONE METHOD, ON PURPOSE** (the full-loop rehearsal's reason): every beat is
campus-wide, so a leg split into its own test would be walked by another
test's beat, and the stranger's export at the end must carry every leg.

**WHICH SIDE OF THE LINE EACH ACT IS ON** (the living loop's rule, kept):
after the fixture this file calls no organ. Every member act and every human
act is an HTTP route; every machine act is `worker.beat`; everything else is
a read (a row, the route table) or a refusal probe that writes nothing.

| leg | act | who |
|---|---|---|
| ① receipt, web | `POST /api/reports` | the MEMBER |
| ② receipt, SMS | `POST /webhooks/sms/inbound` | a member and a visitor |
| ③ distress, Spanish | `POST /webhooks/sms/inbound` | the MEMBER |
| ④ interrupted | `POST /api/reports`, again | the MEMBER |
| — | **BEAT 1** understands, routes, drafts | the WORKER |
| — | every session-less route the route census classifies, pinned; its GETs asked with her ids | ANYONE |
| ⑤ ambiguity | report · **BEAT 2** · `POST …/ratify` · **BEAT 3** | member · worker · NAMED HUMAN · worker |
| ⑥ distress, English | report · `POST /api/reports/{id}/deflection-rendered` · **BEAT 4** · `…/handoff-confirmed` · `…/ratify` · `…/not-campus` | member · surface · worker · NAMED HUMAN |
| ⑥b the outsider re-enters | `…/reopen` · **BEAT** with the pinned authority · ~~`GET /api/reports/{id}`~~ `GET /r/{receipt}` · `…/ratify` · **BEAT** | NAMED HUMAN · worker · the MEMBER · NAMED HUMAN · worker |
| ⑦ appeals | ~~reads, and one refused TRUNCATE~~ `POST /api/reports` with ~~her receipt's id~~ her receipt, by a stranger and by her · ~~`GET /api/reports/{id}`~~ `GET /r/{receipt}` · `POST /api/console/appeals/{id}/answer` · `POST /api/reports` with no object · `GET /r/{receipt}` of her own appeal · one refused TRUNCATE (ruling 252, 2026-10-11; round 5b, 2026-10-12) | a stranger · the MEMBER · NAMED HUMAN · a resident |
| ⑧ the stranger | **BEAT 5** · `GET …/export` · `verifier/verify_libration_export.py` | worker · named human · ANOTHER PROCESS |

**REFUSAL-FIRST, LEG BY LEG** (the property, then the refusal that proves it):
① a receipt that names this report — and a client-asserted tier refused with a
fixed sentence that echoes nothing; ② a receipt by SMS carrying the standing
911 line — and the same text to a stranger's number, so the reply is no
directory; a malformed message refused flat; ③ the tripwire in Spanish leads
the reply with 911 and puts the card first on the desk's queue; ④ a second
report is a second card and the first is untouched — and the member surface,
`/api/reports`, has ~~one read, ⑥b's, which answers her report exactly as it
answers an id that names no report, so nothing reads her report back~~ no
read: her report's status opens only at the receipt's door, `/r/{receipt}`,
for whoever kept the link, on another device too, and her report id there is
refused exactly as a link that opens nothing — so a member who lost the link
before keeping it can only report again (corrected 2026-09-30, words only, by
maker 4766 under ruling 144 — the receipt's door, MB-1); ⑦, since ruling 252:
once she appeals it, her status page tells her the contest and the answer's
outcome — never her words, nor a reason a seat typed). THE
CENSUS'S REACH, SAID ONCE FOR EVERY CLAIM HERE THAT RESTS ON IT:
`test_console_route_guard._resolved()` classifies the app's routes by method
and path; its `verbs()` drops HEAD and OPTIONS beside another method
(a Starlette `Route`, as FastAPI's schema pages are, adds HEAD beside GET)
and keeps them where they are all a route has (door 4550's A15, cured in
the shared census) — so a HEAD- or OPTIONS-only route is seen here, while a
HEAD or OPTIONS added to a route that has another method is counted under
that method's row, never its own; it lists opaque mounts apart, and this
module requires none but the console build's `/assets`, whose
contents it cannot see; and the SPA shell's key, `GET /{spa_path:path}`, is
counted against the build (once with one, never without) and otherwise set
aside by name. Within that reach, after BEAT 1, every session-less route the
census classifies is pinned by method and path, so a new one of a classified
method turns this module red. The GETs among them are asked with her ids and
serve what is pinned: ~~the console's aggregate reads are open by declared
posture (Q-13), so the queue — which needs no ids — serves every card's words
beside its card and report ids, the evidence serves the mind's claims on her
card, the notices serve the draft about it (docketed open), no other GET
serves her words,~~ since ruling 213 (2026-10-01, landed with #534) every
console read needs a witnessed seat, so NO session-less GET serves her words
or either of her ids, and the queue, the evidence and the notices are read by
the seat, signed in; no GET names a reporter's contact; the ledger (gated
2026-08-27 on the R3 and C2-3 precedent) and the export (C2-3) refuse a caller
with no session. The session-less POSTs are the member's two doors and the
render seal, whose answers ①–⑥ pin (the SMS reply and the render answers
whole, the web receipt by its disposition, redirect flag and ids), and the
seat's sign-in and sign-out, the mail provider's callback, the email
opt-out's act (ruling 116; its GET, asked with her ids above, is refused
flat) and, since 2026-09-30 (U-RP), the reporter's answer to the
ride-back ask (`POST /n/{token}/{word}`), and, since 2026-10-13 (ruling
261), the contest her receipt page files (`POST /r/{receipt}`, its answers
pinned in `test_appeals.py`), which are not probed for what
they return: for those ~~four~~ ~~five~~ six the pin
sees a new or removed route, never a changed answer; since 2026-11-25
(issue #528) the ask door's four, whose GETs the drive asks with her ids
and whose `POST /ask` is posted once, after the drive, so `GET /ask/{token}`
is asked with a link of its own (her words, her ids and the link absent from
both pages), while `POST /ask/report` is not probed; ⑤ an ambiguous card is not routed on a guess —
and only a witnessed seat may ratify it, after which the worker carries it on;
⑥ the deflection seal only for a card that has one, once — the handoff only
after the render, only by a session — and no terminal while the hold is live;
⑥b ~~her read tells her nothing — the same flat 404 as an id that names no
report — until her card is back in triage, and then says so in words~~ her
status page says where her report is at each step — with the campus while it
waits in triage, turned away as not the campus's, opened again, back in
triage in the hand's words; the
ratification the wrong verdict followed is disowned, so the beat that returns
the card routes nothing, and only a fresh one carries it on, after which ~~the
read again has nothing to say that it can stand behind~~ her page says the
report was given to the role that owns it, at the place it was about
(corrected 2026-09-30, words only, by maker 4766 under ruling 144 — the
receipt's door, MB-1);
~~⑦ nothing produced an appeal, and the table refuses its own removal;~~
⑦ (ruling 252, 2026-10-11) a stranger's appeal on her receipt is refused
exactly as ~~the receipt refuses an id that names nothing~~ her receipt's door
refuses a link that opens nothing (round 5b, 2026-10-12), and writes nothing;
hers is sealed on her card, routed to the campus's named on-call, and ~~her
read says so~~ her status page leads with it — and says the answer's outcome
once a witnessed seat gives it, then (since ruling 263, 2026-10-13) that
outcome's seated why-not sentence, and her page carries the contest form
(ruling 261) (an unwitnessed caller is refused, and a body
naming the human is refused); a resident's appeal with no object births its
own card and is answered the same way, on the page of the receipt her own
appeal was handed; the table still refuses its own removal; ⑧ GREEN
with the head pinned — and RED on a re-attributed report.

**LEGS NOT WALKED — the tree cannot walk them, so they are absent, not
stubbed** (rows of `exchange/CAPABILITY_LEDGER.md`):
  * ~~**J-1.appeals**: no producer — no route, no organ, no member door. ⑦
    witnesses only the empty container that cannot be removed.~~ —
    corrected 2026-10-11 (ruling 252, maker 4976): ⑦ walks the appeal
    through the report door (`packages/spine/appeal.py`). Not walked here,
    and not built: the SMS door (its receipt carries no id to anchor on),
    an appeal's own escalation clock, the departed member's non-SSO door,
    and the correction that should-have-been promises (the named human's
    own reopen and correction routes, walked in ⑥b, are that path). The
    burst collapse, the four answers, the foreign campus and the
    unconfigured campus are witnessed in `test_appeals.py`.
  * **J-1.distress, the missing half**: ~~the SMS deflection seal,~~ the retry
    ladder, the ten lanes and SEC-5. ③'s card keeps `engaged`: ~~only the web
    surface's render moves an overlay past it~~ the web surface's render, or a
    named human's recorded attempt on a texted card, moves an overlay past it,
    and the handoff moves only from `contact_attempted`, ~~so under 0003's
    `overlay_blocks_terminals` an SMS tripwire card reaches no terminal by any
    lawful path — the journeys map's "SMS: dead end"
    (`evidence/maps/journeys-2026-09-24.md`), named here, not asserted~~ so an
    SMS tripwire card reaches a terminal only through that attempt and then
    the handoff; the journeys map's "SMS: dead end"
    (`evidence/maps/journeys-2026-09-24.md`) was true when it was written.
    The submitting page confirms web rendering with its purpose-specific
    capability. ~~Not a lawful path, and not driven here: the render route is
    session-less and keyed by `report_id` alone, which the open queue serves,
    so anyone could advance an SMS card by it and seal a false
    `surface: member_web` deflection.~~
    (Corrected 2026-10-01, words only, by EM-1: the founder's
    ruling 126 chose a named human's own recorded attempt
    (`POST /api/console/cards/{card_id}/contact-attempted`) over an SMS
    deflection seal, so that seal is no longer a missing half; this journey
    does not walk the attempt, and ③'s card keeps `engaged` here; since PR-79
    (2026-09-29) the render route refuses every report that is not from the
    web, so nobody can advance an SMS card by it. Re-bound under ruling 123.)
  * **J-1.interrupted's cure** (G-A13-a): ~~no member session and no status
    door; ④ walks the one path there is~~ its returning half is built — the
    receipt's door (MB-1) opens her status on any device, any day, to
    whoever kept the link, and ④ opens it on another client; its other half
    is not: there is no member session, so a link lost before it was kept
    still leaves only a new report, which ④ walks (MB-2's code door is the
    later cure). (Corrected 2026-09-30, words only, by maker 4766 under
    ruling 144 — the receipt's door, MB-1.)
  * The breaker's elevation of the 911 line (§5.1a(iii)) and the manual
    route door (`POST …/route`, only from `routing_exception`) are built and
    witnessed elsewhere; no card of this evening reaches either.
  * Walkable and not walked here: a U3 step that ABSTAINS (J-1.ambiguity's
    other half; ⑤ walks only the ambiguity gap), the SMS reserved words
    (`EMERGENCY`/`911`/`URGENT`/`SOS`: ~~the reply's redirect, and no hold —
    the map's "reply-only"~~ a text made of reserved words alone, or with
    911 or SOS standing apart, gets the reply's redirect AND the hold, and
    is paged as an SMS tripwire card is: ruling 127, witnessed in
    `test_sms_inbound`, not walked here. Corrected 2026-09-30, words only,
    by maker 4759 — door 4738's A13 — and re-bound under ruling 123), and a
    web tripwire report the damper QUEUES (the
    map's "Web, queued: dead end").

**WHAT THIS CANNOT DO.** The model is a stub — the living loop's
`_confident`, and two answers derived from it — so every `ai_run` sealed here
is a seal of a stub. The campus window is a stub too (`WINDOW`, standing
for `window.py::assemble_window`, 0119's row). Nothing is approved or sent:
the member's journey ends at drafts no human has signed, and the fake wire
carries nothing. ⑥b's words are the hand's, drafted under ruling 100 in the
register of the seated reporter's return
(`exchange/SEATED_SENTENCES_2026-09-24.md` §3) and his to strike or amend; ~~no
screen links to that read and no text or email carries it, so a reporter
learns of it only by asking with the report id her receipt gave her~~ her
status page's other words are his seated sentences of that table where
their slots fill, and the hand's drafts, each marked "DRAFT — not seated",
where they do not or where none is seated; the refusal page is the hand's
too, and every page carries "DRAFT, not locked" until his member design
round; the web receipt links the page, and no text or email carries it yet
(MB-1s). (Corrected 2026-09-30, words only, by maker 4766 under ruling 144 —
the receipt's door, MB-1.) The
anchoring authority is the local test-TSA; doors 4506 and 4510 could not
verify the verifier's OpenSSL path on CI's OpenSSL 3.0.x, and this file
drives that same path. The export is the WHOLE tenant chain
(`proof/export.py`): the stranger holding one member's card reads every card
on the campus — which is why the route answers only a witnessed seat.
"""
import html
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from html.parser import HTMLParser

from packages.spine.tests import stranger_capture as capture
from datetime import timedelta

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import appeal, ride_back, worker  # noqa: E402
from packages.spine.ride_back import DRAFT_MARK  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_living_loop as living  # noqa: E402
from packages.spine.tests.test_console_route_guard import (  # noqa: E402
    _is_gated, _resolved)
from packages.spine.tests.test_third_party_verifier import (  # noqa: E402
    VERIFIER)
from packages.spine.understand.health_store import (  # noqa: E402
    DbProviderHealth)

T1 = db_util.TENANT
#: The living loop's campus, clock and seat (`test_living_loop.py`).
HALL, ANNEX, DESK, NOW, SEAT = (living.HALL, living.ANNEX, living.DESK,
                                living.NOW, living.SEAT)
#: (2026-11-22, issue #651) the seat that holds her contest: the fictional
#: registry's campus-wide on-call role (R. Okafor), reached because SEAT, the
#: campus's on-call, acted on the card she contests
HOLDER = "r-okafor"
#: (issue #635, part two) the store's refusal of "the handling stands" on a
#: report reopened for correction or found a verdict error
#: (`appeal.HANDLING_CORRECTED`), written out here
HANDLING_CORRECTED = (
    "her report was reopened for correction, or its verdict was found to be "
    "the error, so its handling is not answered as right")
#: The evening's reporters: two residents who write, two who text, and a
#: visitor whose number is on no roster. All fictional.
OKAFOR = "okafor@example.edu"
WREN = "wren@example.edu"
TAM = living.EP[living.TAM]
NADIA = living.EP[living.NADIA]
VISITOR = "+12015550159"
WINDOW = lambda now: "business_hours"  # noqa: E731 — the seam, as a stub
#: Every session-less route the route census classifies, by method and path
#: (`_resolved()`'s rows — HEAD and OPTIONS only where they are all a route
#: has — that `_is_gated` calls ungated), measured at `9cda4210`; the same
#: set at `23cf69b7` under the cured census (door 4550's A15); grown by the
#: email opt-out's two (ruling 116; G-J1-b2), and by the ride-back answer's
#: one (2026-09-30, U-RP). The GETs: the console's
#: declared-open reads (`test_console_route_guard`'s RATIFIED_PUBLIC and
#: DOCKETED_OPEN), ~~the member's one read (⑥b's, J-1.outsider)~~ the
#: receipt's door (her status page, ④, ⑥ and ⑥b's), the intake
#: posture, the notice page, the email opt-out's confirmation, the liveness
#: probe and FastAPI's own schema pages. The POSTs: the member's two doors and
#: the render seal, the seat's sign-in and sign-out, the two provider
#: webhooks, the email opt-out's act, and the reporter's answer to the
#: ride-back ask (2026-09-30). (Corrected 2026-09-30, words only, by maker
#: 4766 under ruling 144 — the receipt's door, MB-1.)
SESSIONLESS = {
    #: 2026-09-30 (the receipt's door, MB-1; maker 4766; ruling 144): the
    #: receipt's door replaces the member's one read, one for one, so the
    #: set stays 23 — ~~`GET /api/reports/{report_id}`~~, keyed by a report
    #: id the open queue serves to anyone, gives way to `GET /r/{receipt}`,
    #: keyed by the capability only her receipt carries. It gives a holder
    #: of her ids nothing: her report id there is refused exactly as a link
    #: that opens nothing (④), and her receipt opens that one report's
    #: status and nothing else — no words of hers, no id, no person.
    "GET /r/{receipt}",
    #: 2026-10-13 (the appeals' round 7; the founder's ruling 261,
    #: exchange/RULINGS_2026-10-13.md:11, "Yes to both": the receipt proves
    #: the contest, and her link may file one; re-bound under
    #: ruling 123): her receipt page's contest. It gives a holder of her ids
    #: nothing: without her receipt it is the receipt door's one refusal,
    #: and with it, it files a contest in her name, which is what the
    #: receipt is for. The set grows 23 → 24.
    "POST /r/{receipt}",
    "POST /api/reports", "POST /api/reports/{report_id}/deflection-rendered",
    "POST /webhooks/sms/inbound", "POST /webhooks/email/events",
    "POST /api/console/session/login", "POST /api/console/session/logout",
    #: ~~"GET /api/console/queue", "GET /api/console/cards/{card_id}/
    #: evidence", "GET /api/console/cards/{card_id}/notices",
    #: "GET /api/console/send-posture"~~ — 2026-11-24 (#534): ruling 213
    #: gates every console read, so the four left this set; what they give
    #: her ids is now asked by the seat, below.
    "GET /api/console/session/oidc/start",
    "GET /api/console/session/oidc/callback", "GET /api/intake/safety-posture",
    "GET /n/{token}", "GET /healthz", "GET /openapi.json", "GET /docs",
    #: 2026-09-30 (the ride-back ask, U-RP; maker 4718; re-bound under
    #: ruling 123): the reporter's answer to the ride-back ask. It takes a
    #: per-ask token and one of the words `yes`, `no` or `unsure`; it gives
    #: a holder of a member's ids nothing — ~~every refusal is the unknown
    #: token's 404 bytes~~ every refusal made with a UUID-shaped token —
    #: one naming no live ask, a spent or expired one, or a word outside
    #: the three — is the unknown token's 404 bytes, and a token that is not
    #: UUID-shaped is refused 422 by the route's type before any read; it
    #: answers only a live ask on a fictional campus, and ~~returns only the
    #: seated thank-you~~ its success page carries the seated safety line,
    #: the thank-you and the mark. (Corrected 2026-09-30, words only, by
    #: maker 4721 — doors 4720 A4 and 4722 A4 — and re-bound again under
    #: ruling 123.)
    "POST /n/{token}/{word}",
    "GET /docs/oauth2-redirect", "GET /redoc",
    "GET /stop-email/{token}", "POST /stop-email/{token}",
    #: 2026-11-25 (issue #528, slice 0 of #504: anyone can ask a named
    #: human, `api/ask_door.py`): the four routes of the ask door, a person
    #: with no account asking what the campus holds or did about her. The
    #: set grows 24 → 28. What each gives a holder of a member's ids:
    #:   `GET /ask`: nothing of anyone. The one form; it reads only whether
    #:   the campus is fictional. The drive below asks it.
    #:   `POST /ask`: nothing. It takes one field, `words`, reads no id,
    #:   writes a NEW request and serves that request's link once, with its
    #:   short reference; it opens nothing that already exists. The leg
    #:   after the drive posts it once, for her own link.
    #:   `GET /ask/{token}`: nothing. It is keyed by a capability only the
    #:   asker's answer page carries (its sha256 is stored, never it). Asked
    #:   with her ids, as the drive below asks it (her report id as the
    #:   token), it is the one refused page; with an asker's own link it
    #:   says only waiting, passed on, or the answer's class, beside the
    #:   short reference: never her words, an id or a seat. The drive's map
    #:   cannot hand it a real link (`{token}` is her report id for every
    #:   route), so the leg after the drive asks with one.
    #:   `POST /ask/report`: nothing. Her press of "Send this as a report
    #:   now": it takes `words` alone and files them as a NEW web report
    #:   through the report door, answering with that report's receipt
    #:   link; like `POST /api/reports` it reads no id. Not probed, as the
    #:   other POSTs are not.
    "GET /ask", "POST /ask", "GET /ask/{token}", "POST /ask/report"}
#: What the three open reads that know her card give back, field by field.
QUEUE_ROW = ["assist_state", "base", "card_created_at", "card_id",
             "content_shredded", "content_text", "content_withheld",
             "floored", "intake_priority", "intake_rank", "occurred_at",
             "overlay", "protect", "received_at", "report_count", "report_id",
             "resolve", "source_channel", "stale_pending", "verification_tier"]
EVIDENCE_ROW = ["claim", "confidence", "created_at", "evidence_withheld",
                "latency_ms", "model_id", "model_version", "prompt_hash",
                "step"]
NOTICE = ["approval", "confession", "deliveries", "expiry", "harm_correction",
          "notice_id", "owner_ref", "recipient_count", "state", "urgency",
          "words"]


class _PageTexts(HTMLParser):
    def __init__(self):
        super().__init__()
        self.texts, self._open = [], None

    def handle_starttag(self, tag, attrs):
        if tag in ("p", "h1"):
            self.end()
            self._open = []

    def handle_endtag(self, tag):
        if tag in ("p", "h1"):
            self.end()

    def handle_data(self, data):
        if self._open is not None:
            self._open.append(data)

    def end(self):
        if self._open is not None:
            self.texts.append(" ".join(" ".join(self._open).split()))
            self._open = None


def _page_texts(page):
    """Extract paragraph/heading text for the positive wording assertions.
    This includes only `<p>` and `<h1>` text, in order, with whitespace
    joined and entities unescaped; it excludes other elements, attributes
    and comments. It cannot establish raw HTML non-disclosure. A JSON body
    or the SPA shell reads as `[]` (MB-1; door 4740's A5)."""
    reader = _PageTexts()
    reader.feed(page)
    reader.close()
    reader.end()
    return reader.texts


def _page_html(texts):
    """Her status page's exact bytes for `texts`, the list `_page_texts`
    reads: the safety line, the title, each sentence (a draft's mark as
    `receipt_door` prints it), and the shell's own mark. Built here, not by
    `receipt_door.render`, so a change inside the renderer cannot move the
    expectation with it; compared byte for byte, it refuses anything the
    page adds beyond its words, in any element or attribute (MB-1 round 2;
    door 5088's B1, door 4819's alternative cure). None for fewer than
    three texts (a JSON body or the SPA shell), which no page equals.
    ponytail: the shell is `ride_back._html`'s, shared with the ride-back
    pages, so a change inside the shell moves both sides; a literal shell
    here if that ever needs its own witness."""
    from packages.spine.api import receipt_door as door
    if len(texts) < 3:
        return None
    mark = " " + door.NOT_SEATED

    def para(text):
        if text.endswith(mark):
            return (f"<p>{html.escape(text[:-len(mark)])} "
                    f"<small>{door.NOT_SEATED}</small></p>")
        return f"<p>{html.escape(text)}</p>"
    safety, title, *said, _ = texts
    # 2026-10-13 (the appeals' round 7; ruling 261,
    # exchange/RULINGS_2026-10-13.md:11, "Yes to both": her link may file
    # one): her report's page carries the contest form right after D12,
    # the sentence that says the link may contest. Its markup is written out
    # here, never taken from the renderer, so a change there cannot move it.
    form = ("<form method=post><label for=why>What is wrong with how this "
            "was handled?</label> <small>DRAFT — not seated</small><br>"
            "<textarea id=why name=why required maxlength=20000 rows=3>"
            "</textarea><br><button type=submit>Say this is wrong</button>"
            "</form>")
    d12 = f"{door.ANYONE_WITH_THE_LINK}{mark}"
    parts = []
    for s in said:
        parts.append(para(s))
        if s == d12:
            parts.append(form)
    return ride_back._html(title, para(safety),
                           f"<h1>{html.escape(title)}</h1>", *parts)


def _page_headers(api, body):
    """The page's whole header set, sorted: the route's three page headers,
    its type and its length, and nothing else (door 5087's A2)."""
    return sorted([(k.lower(), v) for k, v in api._PAGE_HEADERS.items()]
                  + [("content-length", str(len(body.encode("utf-8")))),
                     ("content-type", "text/html; charset=utf-8")])


def _ambiguous(step):
    """The confident answer, except U3 cannot tell the hall from the
    annex: a top-1/top-2 gap under §5.1's floor."""
    answer = living._confident(step)
    if step == "u3":
        answer["candidates"] = [
            {"entity_ref": HALL, "rank": 1, "score": 0.55},
            {"entity_ref": ANNEX, "rank": 2, "score": 0.50}]
    return answer


def _off_campus(step):
    """The confident answer, except U1 reads the smoke as across the
    street: emergency-like, and not the campus's."""
    answer = living._confident(step)
    if step == "u1":
        answer.update(campus_relevant=False, emergency_like=True)
    return answer


class JourneyOne(unittest.TestCase):
    # Reused whole from the living loop: its sign-in, its local authority
    # (a real RFC-3161 signer and the CA a stranger pins) and its skeptic
    # (the route's export, verified by the CLI in another process).
    _sign_in = living.LivingLoop._sign_in
    _authority = living.LivingLoop._authority
    _skeptic = living.LivingLoop._skeptic

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient

        from packages.spine.api import app as api
        cls.api = api
        cls.client = TestClient(api.app)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        # THE CAMPUS — lifted from `test_living_loop.py`'s setUpClass: its
        # release, hall, annex and desk, and its four residents with their
        # SMS numbers, so `living._confident` names places that exist.
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (C2-1)',"
                "'2026-08-13','the living-loop campus')", (living.RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, living.RELEASE, ontology,
                 '{"source":"synthetic fixture","ingestion_run":"m4-j1"}'))
            for node, kind, label in ((HALL, "space", "Loop Hall"),
                                      (ANNEX, "space", "Loop Annex"),
                                      (DESK, "duty_seat", "Loop Facilities")):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,%s,%s,'asserted_fact',"
                    "'{\"source_document\":\"plan.pdf\"}')",
                    (T1, living.RELEASE, ontology, node, kind, label))
            cur.execute(
                "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                "ontology_release, edge_type, src_node, dst_node, "
                "epistemic_class, provenance, attrs) VALUES "
                "(%s,%s,%s,'route_to',%s,%s,'asserted_fact',"
                "'{\"source_document\":\"plan.pdf\"}',"
                "'{\"issue_class\":\"utility.electric_power\"}')",
                (T1, living.RELEASE, ontology, HALL, DESK))
            for ref, endpoint in living.EP.items():
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
                    "'sis.housing',%s,%s)",
                    (T1, ref, HALL, NOW - timedelta(days=30),
                     NOW - timedelta(hours=1), NOW))
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, "
                    "member_ref, channel, endpoint, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,'sms',%s,'sis.contacts',"
                    "%s,%s)",
                    (T1, ref, endpoint, NOW - timedelta(hours=1), NOW))
            # the campus's named on-call (0120), so an appeal has a named
            # human to hold it (⑦, ruling 252). The window stub keeps the
            # page lane's after-hours arms closed, so it pages nobody here.
            cur.execute("INSERT INTO spine.oncall_contacts (tenant_id, "
                        "contact_ref) VALUES (%s, %s)", (T1, SEAT))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    # ── the member's two doors, and the worker's clock ──────────────────
    def _report(self, reporter, text):
        r = self.client.post("/api/reports", json={"reporter_ref": reporter,
                                                   "content_text": text})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "admitted", r.text)
        return r.json()

    def _text(self, number, body):
        r = self.client.post("/webhooks/sms/inbound",
                             json={"from_number": number, "body": body})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "admitted", r.text)
        with self.conn.cursor() as cur:
            cur.execute("SELECT card_id::text FROM spine.reports WHERE "
                        "tenant_id = %s AND source_channel = 'member_sms' "
                        "AND reporter_ref = %s ORDER BY received_at DESC "
                        "LIMIT 1", (T1, number))
            return r.json(), cur.fetchone()[0]

    def _beat(self, answers=None, ca=None):
        """ONE beat of the real worker: the stub model (when the story
        has a card to understand), the fake wire, the local authority and
        the campus window — the seams `worker.beat` takes as arguments —
        and, given `ca`, the pinned authority the terminal organ verifies
        against (⑥b's beat; every other beat leaves that organ
        unconfigured)."""
        mind = answers and worker.Understanding(
            call=lambda step, prompt, on_progress: answers(step),
            prompts_for=living._scripted_prompt,
            model_for=lambda step: ("stub-model", "v0"),
            taxonomy_release="issue-taxonomy/v0", window_at=WINDOW,
            health=DbProviderHealth(
                lambda: psycopg.connect(db_util.DSN, autocommit=True)))
        out = worker.beat(self.conn, tenant_id=T1,
                          adapter=living.FakeWire(), understanding=mind,
                          sign=self.sign, window_at=WINDOW, now=NOW,
                          trusted_ca_pem=ca)
        self.assertEqual(out["errors"], {}, out)
        return out

    def _card(self, card_id):
        with self.conn.cursor() as cur:
            cur.execute("SELECT base, overlay FROM spine.cards WHERE "
                        "tenant_id = %s AND card_id = %s", (T1, card_id))
            return cur.fetchone()

    def _staged(self, card_id, literal):
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE "
                        "tenant_id = %s AND card_id = %s AND literal = %s",
                        (T1, card_id, literal))
            return cur.fetchone()[0]

    def _reports(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.reports WHERE "
                        "tenant_id = %s", (T1,))
            return cur.fetchone()[0]

    # ── THE EVENING ─────────────────────────────────────────────────────
    # ponytail: one method, so the first red leg hides every leg after it;
    # split per leg-group, each on its own tenant with its own final export,
    # if a red ever needs the later legs measured in the same run.
    def test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG(self):
        self.sign, ca, ca_path = self._authority()

        # ── ① THE WEB RECEIPT. The route is the channel and the tier is
        # what the server witnessed: a body claiming a tier is refused, in
        # one fixed sentence that carries nothing the member sent.
        forged = self.client.post(
            "/api/reports", json={"reporter_ref": OKAFOR,
                                  "content_text": "the lounge is dark",
                                  "verification_tier": "operator"})
        self.assertEqual((forged.status_code, forged.json()),
                         (422, {"detail": "Invalid report input."}))
        self.assertEqual(self._reports(), 0, "a refused report was written")
        receipt = self._report(OKAFOR, "The Loop Hall lounge lights are out "
                                       "and every outlet is dead.")
        # …and the receipt carries the key to her report's status, which
        # opens that one report's status and nothing else (ruling 144).
        self.assertIsNotNone(receipt.get("receipt"),
                             "the web receipt carries no key to her report's "
                             "status (the receipt's door, ruling 144)")
        from fastapi.testclient import TestClient

        from packages.spine.api import receipt_door as door

        def page(*said):
            # her status page as she reads it: the standing safety line,
            # the title, what it says of her report, and the page's mark
            return [ride_back.SAFETY, door.TITLE, *said, ride_back.DRAFT_MARK]

        def drafted(words):
            return f"{words} {door.NOT_SEATED}"

        still = drafted(door.NO_NEED_TO_REPORT_AGAIN)
        private = drafted(door.ANYONE_WITH_THE_LINK)
        received = page(drafted(door.DRAFTS["received"]), still, private)
        first = receipt["card_id"]
        self.assertFalse(receipt["emergency_redirect"])
        self.assertEqual(self._card(first), ("received", "none"))
        with self.conn.cursor() as cur:
            cur.execute("SELECT card_id::text, source_channel, "
                        "verification_tier FROM spine.reports WHERE "
                        "tenant_id = %s AND report_id = %s",
                        (T1, receipt["report_id"]))
            self.assertEqual(cur.fetchone(),
                             (first, "member_web", "unverified"),
                             "the receipt names a report the record does "
                             "not hold, or one it holds under a false tier")

        # ── ② THE SMS RECEIPT. The reply IS the receipt, and it carries the
        # standing 911 line. A stranger's number gets the SAME words: a
        # reply that varied would be a directory for anyone with a phone.
        malformed = self.client.post(
            "/webhooks/sms/inbound",
            json={"from_number": TAM, "body": "the lounge is dark",
                  "verification_tier": "operator"})
        self.assertEqual((malformed.status_code, malformed.json()),
                         (400, {"detail": "Invalid inbound message."}))
        self.assertEqual(self._reports(), 1, "a refused message was written")
        member, tam_card = self._text(TAM, "No power in the Loop Hall lounge "
                                           "since nine tonight.")
        stranger, visitor_card = self._text(
            VISITOR, "Visiting a friend at Loop Hall and the lounge is dark.")
        self.assertEqual(member["reply"], "Your report was received. "
                         + self.api.SMS_SAFETY_LINE)
        self.assertEqual(stranger, member,
                         "the reply told a stranger's number apart from a "
                         "resident's — the receipt is a directory oracle")
        with self.conn.cursor() as cur:
            cur.execute("SELECT provenance->>'chain', "
                        "provenance->'endpoint_matched', verification_tier "
                        "FROM spine.reports WHERE tenant_id = %s AND "
                        "card_id = ANY(%s::uuid[]) ORDER BY received_at",
                        (T1, [tam_card, visitor_card]))
            self.assertEqual(cur.fetchall(),
                             [("relay", True, "unverified"),
                              ("relay", False, "unverified")],
                             "the phone match became more than provenance")

        # ── ③ DISTRESS, IN SPANISH, BY TEXT. The tripwire runs before any
        # model: the reply's first words are the 911 redirect, the report
        # is still received, and the desk meets this card first.
        alarm, nadia_card = self._text(
            NADIA, "Se fue la luz en Loop Hall y huele a humo en el pasillo.")
        self.assertTrue(alarm["emergency_redirect"])
        self.assertTrue(alarm["reply"].startswith(
            self.api.SMS_EMERGENCY_REDIRECT), alarm["reply"])
        self.assertEqual(self._card(nadia_card), ("received", "engaged"))

        # ── ④ THE INTERRUPTED MEMBER. She lost the page before reading her
        # receipt. There is no member session, and ~~the member surface's one
        # read (⑥b's) tells only a report that went back to triage: asked
        # about hers, it answers exactly as it answers an id that names no
        # report~~ the member surface has no read: her status opens only at
        # the receipt's door, for whoever kept the link — on another client
        # too, as below — and her report id there is refused exactly as a
        # link that opens nothing (corrected 2026-09-30, words only, by maker
        # 4766 under ruling 144 — the receipt's door, MB-1). So she can only
        # report again, and that second report is a
        # second card with the first untouched. (What the console's open
        # reads give anyone holding her ids is pinned after BEAT 1, once
        # there is something to read; the census's reach is the
        # docstring's.)
        served = sorted(verb_path for verb_path, _, _ in _resolved()[0])
        self.assertEqual([v for v in served if " /api/reports" in v],
                         ["POST /api/reports", "POST /api/reports/"
                          "{report_id}/deflection-rendered"],
                         "the census finds a new route on the member "
                         "surface: a read-back door for a report, with no "
                         "member session behind it")
        nowhere = self.client.get("/r/" + "A" * 43)
        self.assertEqual(nowhere.status_code, 404, nowhere.text)
        returning = TestClient(self.api.app)
        self.addCleanup(returning.close)
        opened = returning.get(f"/r/{receipt['receipt']}")
        # 2026-10-12 (the appeals' round 6; doors 5064 A6 and 5063 A5): her
        # receipt is checked absent FIRST, and not through `assertNotIn`, so
        # no failure below prints it (it left the loop that follows)
        self.assertFalse(receipt["receipt"] in opened.text,
                         "her receipt page carries her receipt")
        self.assertEqual((opened.status_code, _page_texts(opened.text)),
                         (200, received),
                         "her receipt's link did not open her report's "
                         "status on another client")
        for kept in (OKAFOR, SEAT, HALL, "outlet", first,
                     receipt["report_id"]):
            self.assertNotIn(kept, opened.text,
                             "her receipt page discloses fixture data")
        # MB-1 round 2 (door 5088's B1): the whole page, byte for byte, and
        # its whole header set, so no id in any spelling, element or header
        # rides along beside her words.
        self.assertEqual(opened.text, _page_html(received),
                         "her receipt page carries bytes beyond its words")
        self.assertEqual(sorted(opened.headers.multi_items()),
                         _page_headers(self.api, _page_html(received)),
                         "her receipt page carries a header beyond its own")
        by_id = self.client.get(f"/r/{receipt['report_id']}")
        self.assertEqual((by_id.status_code, by_id.text),
                         (nowhere.status_code, nowhere.text),
                         "her report id, which a seat's queue serves (and "
                         "served anyone until ruling 213), opened what only "
                         "her receipt may")
        again = self._report(OKAFOR, "Reporting again: the Loop Hall lounge "
                                     "is still dark and I lost my receipt.")
        self.assertNotEqual(again["card_id"], first)
        self.assertNotEqual(again["report_id"], receipt["report_id"])
        with self.conn.cursor() as cur:
            cur.execute("SELECT card_id::text, content_text FROM "
                        "spine.reports WHERE tenant_id = %s AND "
                        "reporter_ref = %s ORDER BY received_at",
                        (T1, OKAFOR))
            self.assertEqual(
                cur.fetchall(),
                [(first, "The Loop Hall lounge lights are out and every "
                         "outlet is dead."),
                 (again["card_id"], "Reporting again: the Loop Hall lounge "
                                    "is still dark and I lost my receipt.")],
                "the second report merged into, replaced or lost the first")

        # ── BEAT 1 — the worker understands all five, routes each to the
        # hall's desk and drafts; it approves nothing.
        evening = [first, tam_card, visitor_card, nadia_card, again["card_id"]]
        b1 = self._beat(living._confident)
        self.assertEqual((b1["understanding"]["understood"],
                          b1["understanding"]["drafted"]), (5, 5), b1)
        with self.conn.cursor() as cur:
            cur.execute("SELECT card_id::text, state, owner_ref FROM "
                        "spine.notices WHERE tenant_id = %s", (T1,))
            self.assertEqual(sorted(cur.fetchall()),
                             sorted((c, "draft", DESK) for c in evening),
                             "a report reached no named owner, or the "
                             "machine signed its own draft")
        # ── WHAT ANYONE REACHES WITH NO SESSION, WITHIN THE CENSUS'S REACH
        # (the docstring's: HEAD and OPTIONS only where they are all a route
        # has; no opaque mount but the build's `/assets`; the SPA key
        # counted against the build). Every session-less route the census
        # classifies is pinned
        # by method and path, so a new one turns this red by membership
        # alone. The GETs
        # among them are asked with her card and report ids: ~~the console's
        # aggregate reads are open by declared posture (Q-13), so the queue
        # serves her words beside both ids, the evidence the mind's claims
        # on her card, the notices the draft about it (docketed open); no
        # other GET serves her words~~ (ruling 213, #534: every console read
        # needs a seat) NO session-less GET serves her words or her ids; the
        # seat signs in and reads the queue, the evidence and the notices;
        # none names a reporter; the ledger
        # (2026-08-27, on the R3 and C2-3 precedent) and the export (C2-3)
        # refuse. The POSTs are not probed here (see the docstring).
        self.client.cookies.clear()
        rows, opaque = _resolved()
        build = self.api.CONSOLE_DIST.is_dir()
        self.assertEqual([path for path, _ in opaque],
                         ["/assets"] if build else [],
                         "an opaque mount the census cannot see into")
        sessionless = [v for v, dep, _ in rows if not _is_gated(dep)]
        # the console build's SPA shell, mounted only when `web/dist` is on
        # disk: HTML only, and a flat 404 under /api and /webhooks (app.py).
        self.assertEqual(sessionless.count("GET /{spa_path:path}"),
                         int(build), "a route under the SPA shell's key "
                                     "that the console build did not mount")
        sessionless = set(sessionless) - {"GET /{spa_path:path}"}
        self.assertEqual(sessionless, SESSIONLESS,
                         "a session-less route the census classifies was "
                         "added or removed — say what it gives a holder of "
                         "a member's ids")
        words = ("The Loop Hall lounge lights are out and every outlet is "
                 "dead.")
        ids = {"card_id": first, "report_id": receipt["report_id"],
               "token": receipt["report_id"], "receipt": receipt["receipt"]}
        with_words, with_ids = set(), set()
        for read in sorted(v for v in sessionless if v.startswith("GET ")):
            body = self.client.get(
                re.sub(r"\{(\w+)\}", lambda m: ids[m.group(1)], read[4:]),
                follow_redirects=False).text
            for contact in (OKAFOR, TAM, VISITOR, NADIA):
                self.assertNotIn(contact, body, f"{read} names a reporter")
            if words in body:
                with_words.add(read)
            if first in body or receipt["report_id"] in body:
                with_ids.add(read)
        # ~~{"GET /api/console/queue"}~~ and ~~{"GET /api/console/queue",
        # "GET /api/console/cards/{card_id}/notices"}~~ — ruling 213 (#534).
        self.assertEqual(with_words, set(),
                         "a session-less read serves her words")
        self.assertEqual(with_ids, set(),
                         "a session-less read serves her card or report id")
        # THE SEAT reads what the open reads used to serve anyone.
        self._sign_in()
        queue = self.client.get("/api/console/queue").json()["rows"]
        self.assertEqual(queue[0]["card_id"], nadia_card,
                         "the tripwire card is not what the desk meets first")
        mine = {row["card_id"]: row for row in queue}
        self.assertLessEqual(set(evening), set(mine))
        self.assertEqual(sorted(mine[first]), QUEUE_ROW)
        self.assertEqual(
            (mine[first]["report_id"], mine[first]["source_channel"],
             mine[first]["content_withheld"], mine[first]["content_text"]),
            (receipt["report_id"], "member_web", False, words))
        evidence = self.client.get(f"/api/console/cards/{first}/evidence")
        self.assertEqual([sorted(row) for row in evidence.json()],
                         [EVIDENCE_ROW] * len(evidence.json()))
        self.assertEqual([row["step"] for row in evidence.json()],
                         [f"u{n}" for n in range(1, 9)])
        [draft] = self.client.get(
            f"/api/console/cards/{first}/notices").json()["notices"]
        self.assertEqual(sorted(draft), NOTICE)
        self.assertEqual((draft["state"], draft["owner_ref"],
                          draft["recipient_count"], draft["approval"]),
                         ("draft", DESK, 4, None))
        self.client.cookies.clear()
        for gated in ("ledger", "export"):
            self.assertEqual(self.client.get(
                f"/api/console/cards/{first}/{gated}").status_code, 401,
                f"the {gated}, which names reporters, answered no session")
        # ── THE ASK DOOR, WITH A LINK OF ITS OWN (issue #528). The drive
        # asked `GET /ask/{token}` with her report id, and got the refused
        # page; this asks it with the one link the ask door hands out. She
        # asks with no cookie, naming her address and her report's words.
        # The answer carries her link once; her link opens a page carrying
        # none of her words, no id of hers, no contact and not the link
        # itself. (Booleans only, so no failure prints the link.)
        self.client.cookies.clear()
        question = (f"What does the campus hold about my report? I wrote: "
                    f"{words} Write to me at {OKAFOR}.")
        asked = self.client.post("/ask", data={"words": question})
        self.assertEqual(asked.status_code, 200, "her question was refused")
        links = re.findall(r'href="/ask/([A-Za-z0-9_-]{43})"', asked.text)
        self.assertEqual(len(links), 1,
                         "the ask's answer does not carry one link")
        for kept in (question, words, OKAFOR, first, receipt["report_id"]):
            self.assertFalse(kept in asked.text,
                             "the ask's answer serves her words or an id")
        hers = self.client.get(f"/ask/{links[0]}")
        self.assertEqual(hers.status_code, 200, "her link opened nothing")
        for kept in (question, words, OKAFOR, first, receipt["report_id"],
                     links[0]):
            self.assertFalse(kept in hers.text,
                             "her ask's page serves her words, an id of "
                             "hers, a contact or its own link")

        # ── ⑤ AMBIGUITY. The machine cannot tell the hall from the annex,
        # so it routes nothing and hands the card to a person; only a
        # witnessed seat may ratify; the next beat carries it on.
        wren = self._report(WREN, "The lights are out in Loop Hall and in the "
                                  "Loop Annex next door.")["card_id"]
        b2 = self._beat(_ambiguous)
        self.assertEqual(b2["understanding"]["to_a_human"], 1, b2)
        self.assertEqual(self._card(wren), ("triage_review", "none"))
        self.assertEqual(self._staged(wren, "route.resolved"), 0,
                         "an ambiguous card was routed on a guess")
        claims = {"issue_class": "utility.electric_power", "entity_ref": HALL,
                  "urgency": "elevated", "safety_adjacent": False,
                  "reason": "the annex has its own feed; this is the hall"}
        self.client.cookies.clear()
        self.assertEqual(self.client.post(
            f"/api/console/cards/{wren}/ratify", json=claims).status_code,
            401, "an unwitnessed caller ratified a card")
        self._sign_in()
        self.assertEqual(self.client.post(
            f"/api/console/cards/{wren}/ratify",
            json={**claims, "actor_ref": "somebody-else"}).status_code, 422,
            "a body named the human who ratified")
        ratified = self.client.post(f"/api/console/cards/{wren}/ratify",
                                    json=claims)
        self.assertEqual(ratified.status_code, 200, ratified.text)
        self.assertEqual(self._card(wren), ("triaged", "none"))
        b3 = self._beat()
        self.assertEqual(b3["ratified"], {"routed": 1, "drafted": 1,
                                          "unclaimed": 0, "failures": []})
        self.assertEqual(self._card(wren), ("active", "none"))

        # ── ⑥ DISTRESS, IN ENGLISH, ON THE WEB — smoke across the street.
        # The deflection is sealed only for a card that has one, and once;
        # the handoff only after the render, and only by a session; and no
        # terminal while the hold is live.
        smoke = self._report(OKAFOR, "There is smoke pouring out of the "
                                     "building across the street from Loop "
                                     "Hall.")
        fire = smoke["card_id"]
        mine = f"/r/{smoke['receipt']}"

        def shown(when, texts):
            # Check exact paragraph/heading words and known raw exclusions
            # at every step opened with this receipt.
            r = self.client.get(mine)
            # 2026-10-12 (round 6; doors 5064 A6 and 5063 A5): her receipt
            # checked absent first, so no failure below prints it
            self.assertFalse(smoke["receipt"] in r.text,
                             f"her status page {when} carries her receipt")
            self.assertEqual((r.status_code, _page_texts(r.text)),
                             (200, texts),
                             f"her status page {when} does not say where her "
                             "report is in its paragraph/heading words")
            for kept in (OKAFOR, SEAT, "boiler", "smoke", fire, HALL,
                         smoke["report_id"]):
                self.assertNotIn(kept, r.text,
                                 f"her status page {when} discloses fixture data")
            # MB-1 round 2 (door 5088's B1): the whole page, byte for byte,
            # and its whole header set — what main's whole-answer `untold`
            # and `told` refused, refused again.
            self.assertEqual(r.text, _page_html(texts),
                             f"her status page {when} carries bytes beyond "
                             "its words")
            self.assertEqual(sorted(r.headers.multi_items()),
                             _page_headers(self.api, _page_html(texts)),
                             f"her status page {when} carries a header "
                             "beyond its own")
            return r

        self.assertTrue(smoke["emergency_redirect"])
        self.assertEqual(self._card(fire), ("received", "engaged"))
        handoff = f"/api/console/cards/{fire}/handoff-confirmed"
        why = {"reason": "called her back; she is on the line with 911"}
        self.client.cookies.clear()
        self.assertEqual(self.client.post(handoff, json=why).status_code, 401)
        self._sign_in()
        early = self.client.post(handoff, json=why)
        self.assertEqual(early.status_code, 409,
                         "a handoff was confirmed before the deflection was "
                         "ever shown to her")
        rendered = "/api/reports/{}/deflection-rendered"
        self.assertEqual(self.client.post(
            rendered.format(receipt["report_id"]),
            json={"render_token": receipt["render_token"]}).status_code, 409,
            "a deflection was sealed for a card that never had one")
        self.assertEqual(self._staged(first, "redirect.deflection_sealed"), 0)
        self.assertEqual(self.client.post(
            rendered.format(smoke["report_id"]),
            json={"render_token": smoke["render_token"]}).json(),
            {"sealed": True, "already_sealed": False})
        self.assertEqual(self.client.post(
            rendered.format(smoke["report_id"]),
            json={"render_token": smoke["render_token"]}).json(),
            {"sealed": True, "already_sealed": True})
        self.assertEqual(self._staged(fire, "redirect.deflection_sealed"), 1)
        self.assertEqual(self._card(fire), ("received", "contact_attempted"))
        b4 = self._beat(_off_campus)
        self.assertEqual(b4["understanding"]["to_a_human"], 1, b4)
        self.assertEqual(self._card(fire),
                         ("triage_review", "contact_attempted"))
        dispose = f"/api/console/cards/{fire}/not-campus"
        verdict = {"reason": "the smoke is the city's building, not ours"}
        held = self.client.post(dispose, json=verdict)
        self.assertEqual(held.status_code, 409, held.text)
        self.assertIn("emergency overlay is still live", held.json()["detail"])
        self.assertEqual(self._card(fire),
                         ("triage_review", "contact_attempted"),
                         "the card closed over a live emergency hold")
        released = self.client.post(handoff, json=why)
        self.assertEqual(released.status_code, 200, released.text)
        self.assertEqual(released.json()["by"], SEAT)
        # …the desk first takes the smoke for the hall's own and ratifies it
        # so; before any beat routes it, a second look calls it the city's.
        # This is the ratification ⑥b's verdict error disowns.
        taken = self.client.post(f"/api/console/cards/{fire}/ratify", json={
            "issue_class": "condition.environmental", "entity_ref": HALL,
            "urgency": "urgent", "safety_adjacent": True,
            "reason": "smoke beside the hall; taken as the hall's own"})
        self.assertEqual(taken.status_code, 200, taken.text)
        self.assertEqual(self._card(fire), ("triaged", "handoff_confirmed"))
        shown("while her card is in triage the first time", received)
        closed = self.client.post(dispose, json=verdict)
        self.assertEqual(closed.status_code, 200, closed.text)
        self.assertEqual(self._card(fire),
                         ("closed_not_campus", "handoff_confirmed"))

        # ── ⑥b THE OUTSIDER RE-ENTERS TRIAGE (J-1.outsider, ruling 117).
        # The verdict was the error: the smoke was the hall's own. A named
        # human reopens the closed card; no notice was ever dispatched on
        # it, so the next beat with the pinned authority returns it to
        # `triaged` by the statespec's own `reopen_verdict_error` and
        # disowns the ratification the wrong verdict followed — that beat
        # routes nothing, and only a fresh ratification carries the card on.
        # ~~Her read says nothing until the card is back in triage (the same
        # answer as an id that names no report), then says so in words, and
        # says nothing again once the card has left triage for an owner.~~
        # Her status page says where her report is at each step: turned
        # away, opened again, back in triage in the hand's words, then given
        # to the role that owns it. (Corrected 2026-09-30, words only, by
        # maker 4766 under ruling 144 — the receipt's door, MB-1.)
        shown("of her closed report",
              page(door.SEATED["not_campus"],
                   drafted(door.DRAFTS["not_campus"]), private))
        again_ours = self.client.post(
            f"/api/console/cards/{fire}/reopen",
            json={"reason": "the smoke was the hall's own boiler vent; "
                            "the not-campus verdict was wrong"})
        self.assertEqual(again_ours.status_code, 200, again_ours.text)
        self.assertEqual(self._card(fire),
                         ("reopened_for_correction", "handoff_confirmed"))
        shown("before her card is back in triage",
              page(drafted(door.DRAFTS["reopened"]), still, private))
        b6 = self._beat(ca=ca)
        self.assertEqual(b6["terminal"],
                         {"resolved": 0, "returned": 1, "held": []})
        self.assertEqual(self._card(fire), ("triaged", "handoff_confirmed"),
                         "a reopened not-campus card with no dispatched "
                         "audience did not re-enter triage")
        self.assertEqual(b6["ratified"], {"routed": 0, "drafted": 0,
                                          "unclaimed": 1, "failures": []},
                         "the beat routed the card on — or held the window "
                         "with — the ratification its verdict error "
                         "disowned")
        shown("once her card is back in triage",
              page(door.REENTERED_TRIAGE, private))
        fresh = self.client.post(f"/api/console/cards/{fire}/ratify", json={
            "issue_class": "utility.electric_power", "entity_ref": HALL,
            "urgency": "urgent", "safety_adjacent": True,
            "reason": "the smoke was the hall's electrical room venting"})
        self.assertEqual(fresh.status_code, 200, fresh.text)
        b7 = self._beat()
        self.assertEqual(b7["ratified"], {"routed": 1, "drafted": 1,
                                          "unclaimed": 0, "failures": []})
        self.assertEqual(self._card(fire), ("active", "handoff_confirmed"))
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload->>'issue_class' FROM "
                        "spine.event_staging WHERE tenant_id = %s AND "
                        "card_id = %s AND literal = 'route.resolved'",
                        (T1, fire))
            self.assertEqual(cur.fetchall(), [("utility.electric_power",)],
                             "the card was routed on the claim its verdict "
                             "error disowned")
        shown("once her card has an owner",
              page(door.SEATED["routed"].replace("{place}", "Loop Hall")
                   .replace("{owner role}", "Loop Facilities"),
                   still, private))

        # ── ⑦ APPEALS (ruling 252, 2026-10-11; ~~"A verdict went against
        # her report, and nothing produced an appeal: no route in the census
        # offers one and the table is empty."~~). A verdict went against her
        # smoke report, and she says it was wrong through the door she
        # reported through, with ~~the id her receipt gave her~~ her
        # receipt (round 5b, 2026-10-12: MB-1's, the one capability her
        # report has — the founder's batch, the addendum to item 38). A
        # stranger ~~holding that id is refused exactly as her read refuses
        # an id that names nothing~~ holding her report id, which the open
        # queue serves, or a receipt another campus's key signed over it, is
        # refused exactly as her receipt's door refuses a link that opens
        # nothing, and nothing is written. Hers is sealed on her card and
        # routed to the campus's named on-call; ~~her read says so, then the
        # answer a witnessed seat gives~~ her status page leads with it, then
        # with the outcome a witnessed seat gives — never the seat's typed
        # reason (ruling 144's SR-5). A resident who was told nothing asks
        # with no object at all; her appeal births its own card and is
        # handed its own receipt, whose page tells her the outcome. The
        # census's appeal routes are the seat's two, both gated.
        resolved = _resolved()[0]
        # (2026-11-22, issue #651: ~~the seat's two~~ three: another seat
        # takes an appeal over by its own recorded act, gated as the others)
        self.assertEqual([v for v in served if "appeal" in v],
                         ["GET /api/console/appeals",
                          "POST /api/console/appeals/{appeal_id}/answer",
                          "POST /api/console/appeals/{appeal_id}/take-over"])
        self.assertTrue(all(_is_gated(dep) for v, dep, _ in resolved
                            if "appeal" in v), "an appeal route is open")
        # ~~contest = {"reporter_ref": OKAFOR, …}; the stranger was `{**contest,
        # "reporter_ref": WREN}`~~ — door 5011's B1 (2026-10-11): a guessed
        # ref opened her appeal. ~~The receipt's token proves the contest
        # now~~ Her receipt proves the contest (round 5b), and the body names
        # nobody. ~~The stranger's two probes were her report id with no
        # token, and with her first report's token; each answered as
        # `nowhere.json()`.~~ — the token is gone, so the probes are her
        # report id where the receipt goes (no capability) and a receipt
        # another campus's key signed over her report (another capability),
        # each answered as `nowhere` is: status, page and every header.
        contest = {"content_text": "The smoke was the hall's own; the first "
                                   "answer was wrong.",
                   "appeal": {"receipt": smoke["receipt"]}}
        for guess in (smoke["report_id"],
                      door.token("00000000-0000-4000-8000-0000000000ff",
                                 smoke["report_id"])):
            strange = self.client.post("/api/reports", json={
                **contest, "appeal": {"receipt": guess}})
            self.assertEqual(
                (strange.status_code, strange.text,
                 sorted(strange.headers.multi_items())),
                (404, nowhere.text, sorted(nowhere.headers.multi_items())),
                "a stranger contested her report, or learned that it exists")
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.appeals WHERE "
                        "tenant_id = %s", (T1,))
            self.assertEqual(cur.fetchone()[0], 0,
                             "a refused appeal was written")
        appealed = self.client.post("/api/reports", json=contest)
        self.assertEqual(appealed.status_code, 200, appealed.text)
        # ~~held = appeal.HELD.format(who=SEAT)~~ — the interim of door
        # 5013's A1 (ruling 215; his batch item 26 pending): the member's
        # words name no handle, and carry the DRAFT mark on the reply too.
        held = appeal.HELD
        # round 6 (door 5064's A6): the receipt is checked apart, by
        # `assertTrue`, so a failure never prints one
        self.assertEqual(
            {k: appealed.json()[k] for k in ("disposition", "card_id",
                                             "report_id", "words", "mark")},
            {"disposition": "appealed", "card_id": fire,
             "report_id": smoke["report_id"], "words": held,
             "mark": DRAFT_MARK})
        self.assertTrue(appealed.json()["receipt"] is None,
                        "her contest's reply was handed a receipt")
        # ~~contested = self.client.get(mine); contested.json() ==
        # {"state": "contested", "words": held, "mark": DRAFT_MARK}~~ — round
        # 5b: her status page leads with the contest, then the row it had
        routed = (door.SEATED["routed"].replace("{place}", "Loop Hall")
                  .replace("{owner role}", "Loop Facilities"))
        contested = shown("once she has contested it",
                          page(drafted(held), routed, still, private))
        for kept in (OKAFOR, SEAT, "the first answer was wrong"):
            self.assertNotIn(kept, contested.text,
                             "her read says more than the contest")
        answer = f"/api/console/appeals/{appealed.json()['appeal_id']}/answer"
        # (issue #635, part two: ~~"should_have_been"~~: every refusal below
        # is driven with the answer the holder gives)
        why = {"outcome": "handling_was_wrong",
               "reason": "The smoke was the hall's own; the desk has it "
                         "again."}
        self.client.cookies.clear()
        self.assertEqual(self.client.post(answer, json=why).status_code, 401,
                         "an unwitnessed caller answered an appeal")
        # (2026-11-22, issue #651; decision #626: ~~SEAT answers her
        # contest~~. SEAT is the on-call, ratified her card, closed it as not
        # the campus's and reopened it: every one is an act she contests, so
        # her contest went past SEAT to the registry's campus-wide on-call,
        # R. Okafor, and SEAT is refused with its own answer, writing
        # nothing; the seat that holds it answers.)
        self._sign_in()
        self.assertEqual(self.client.post(
            answer, json={**why, "by": "somebody-else"}).status_code, 422,
            "a body named the human who answered")
        refused = self.client.post(answer, json=why)
        self.assertEqual((refused.status_code, refused.json()["detail"]
                          ["code"]), (403, "contested"),
                         "the seat whose acts she contests answered her")
        shown("after the seat she contests was refused",
              page(drafted(held), routed, still, private))
        self._sign_in(HOLDER)
        # (2026-12-01, issue #635, part two: ~~the holder answers
        # "should_have_been"~~, an answer about a notice she never asked
        # about. Her contest is of the not-campus close, which ⑥b found to be
        # the verdict error and corrected. So the holder's "the handling
        # stands" is refused on her corrected card, 409 with the store's
        # sentence, and nothing is written; then "the handling was wrong" is
        # the answer, and her page says so in the hand's two DRAFT sentences,
        # written out here.)
        aid = appealed.json()["appeal_id"]

        def written():
            # her appeal's whole row and every act staged on the campus
            with self.conn.cursor() as cur:
                cur.execute("SELECT to_jsonb(a) FROM spine.appeals a WHERE "
                            "tenant_id = %s AND appeal_id = %s", (T1, aid))
                row = cur.fetchone()[0]
                cur.execute("SELECT count(*) FROM spine.event_staging "
                            "WHERE tenant_id = %s", (T1,))
                return row, cur.fetchone()[0]
        before = written()
        stands = self.client.post(answer, json={**why,
                                                "outcome": "handling_stands"})
        self.assertEqual((stands.status_code, stands.json()),
                         (409, {"detail": HANDLING_CORRECTED}),
                         "the holder answered that the handling of a report "
                         "found a verdict error stands")
        self.assertEqual(written(), before,
                         "a refused answer to her contest was written")
        shown("after the holder's 'the handling stands' was refused",
              page(drafted(held), routed, still, private))
        answered = self.client.post(answer, json=why)
        self.assertEqual((answered.status_code, answered.json()),
                         (200, {"appeal_id": aid,
                                "outcome": "handling_was_wrong",
                                "answered_by": HOLDER}), answered.text)
        # ~~self.client.get(mine).json() == {"state": "answered", "words":
        # held + " Answered: you should have been covered, and a correction
        # follows. " + why["reason"], "mark": DRAFT_MARK}~~ — round 5b: the
        # outcome in the hand's words; the seat's typed reason stays sealed
        # round 7 (ruling 263): then the outcome's seated why-not sentence,
        # written out here; the page also carries the contest form after
        # D12, which `_page_html` writes out (ruling 261)
        # (issue #635, part two: ~~" Answered: you should have been
        # covered, and a correction follows. The person who checked found
        # that you should have been told, and that we did not tell you."~~)
        told = shown("once her contest is answered", page(
            drafted(held + " Answered: the way your report was handled was "
                           "wrong. The person who checked what you said "
                           "found that your report had been handled "
                           "wrongly."), routed, still, private))
        self.assertNotIn(why["reason"], told.text,
                         "her page shows the reason a seat typed")
        uncovered = self.client.post("/api/reports", json={
            "reporter_ref": WREN,
            "content_text": "Nobody told me the Loop Annex lost power.",
            "appeal": {"where": "Loop Annex", "when": "Tuesday evening"}})
        self.assertEqual(uncovered.status_code, 200, uncovered.text)
        bare = uncovered.json()["card_id"]
        self.assertNotIn(bare, evening + [wren, fire])
        self.assertEqual((uncovered.json()["report_id"],
                          uncovered.json()["words"], self._card(bare)),
                         (None, held, ("received", "none")))
        # (issue #651: a question with no object is routed to the on-call,
        # SEAT, who answers it naming the cards it was checked against:
        # none, the campus has none for that place and time)
        self._sign_in()
        answered = self.client.post(
            f"/api/console/appeals/{uncovered.json()['appeal_id']}/answer",
            json={"outcome": "correctly_not_covered",
                  "reason": "No notice went to the annex; its wing was "
                            "empty that night.",
                  "checked_cards": []})
        self.assertEqual(answered.status_code, 200, answered.text)
        # ~~self.client.get(f"/api/reports/{uncovered.json()['appeal_id']}")
        # .json()["state"] == "answered"~~ — round 5b: her own appeal's
        # receipt opens its page, byte for byte, with its whole header set
        hers = returning.get(f"/r/{uncovered.json()['receipt']}")
        self.assertFalse(uncovered.json()["receipt"] in hers.text,
                         "her appeal's page carries its receipt")
        # ~~annex = page(drafted(held + " Answered: you were correctly not
        # covered."), private)~~ — round 7: the outcome's why-not sentence
        # (ruling 263), and D12's first words, since an appeal's own page
        # has no form and its link contests nothing (ruling 261)
        annex = page(drafted(held + " Answered: you were correctly not "
                                    "covered. The person who checked found "
                                    "the problem was not where you were, so "
                                    "no notice went to you."),
                     drafted(door.ANYONE_WITH_THE_APPEAL_LINK))
        self.assertEqual((hers.status_code, hers.text),
                         (200, _page_html(annex)),
                         "her appeal's receipt did not open her answer")
        self.assertEqual(sorted(hers.headers.multi_items()),
                         _page_headers(self.api, _page_html(annex)))
        for kept in (WREN, SEAT, "annex; its wing", "Loop Annex",
                     uncovered.json()["appeal_id"]):
            self.assertNotIn(kept, hers.text,
                             "her appeal's page discloses fixture data")
        # The container is real — it refuses its own removal (0112).
        with self.conn.cursor() as cur:
            with self.assertRaises(psycopg.errors.RaiseException) as kept:
                cur.execute("TRUNCATE spine.appeals")
        self.assertIn("none can remove it", str(kept.exception))

        # ── ⑧ THE STRANGER. One beat folds and anchors the evening; the
        # route's export of her first card is verified by the published CLI
        # in its own process, the CA and the head pinned.
        self._beat()
        events = self._skeptic(first, ca_path)
        by_card = {}
        for e in events:
            by_card.setdefault(e["card_id"], []).append(
                (e["literal"], e["actor_type"], e["actor_ref"]))
        self.assertLessEqual(set(evening) | {wren, fire, bare},
                             set(by_card),
                             "a card of the evening is missing from the "
                             "stranger's verified chain")
        for card in evening + [wren, fire]:
            self.assertEqual(by_card[card][0][0], "report.received", card)
        self.assertEqual(by_card[first][0],
                         ("report.received", "human", OKAFOR),
                         "the verified chain does not say who reported")
        for card, story in (
                (wren, ["report.received", "claim.ratified",
                        "route.resolved", "notice.drafted"]),
                (fire, ["report.received", "redirect.deflection_sealed",
                        "redirect.contact_attempted",
                        "redirect.handoff_confirmed", "claim.ratified",
                        "report.dispositioned", "card.reopened",
                        "card.reterminalized", "claim.reratified",
                        "route.resolved", "appeal.opened", "appeal.routed",
                        "appeal.answered"])):
            rest = [lit for lit, _, _ in by_card[card]]
            for literal in story:
                self.assertIn(literal, rest, f"{card} is missing {literal!r} "
                              f"after the acts before it ({by_card[card]})")
                rest = rest[rest.index(literal) + 1:]
        self.assertIn(("claim.ratified", "human", SEAT), by_card[wren])
        self.assertIn(("redirect.handoff_confirmed", "human", SEAT),
                      by_card[fire])
        for act in (("card.reopened", "human", SEAT),
                    ("card.reterminalized", "system_job", "worker.terminal"),
                    ("claim.reratified", "human", SEAT),
                    ("appeal.opened", "human",
                     f"reporter-of:{smoke['report_id']}"),
                    ("appeal.routed", "system_job", "appeal.route"),
                    # ~~("appeal.answered", "human", SEAT)~~ (issue #651)
                    ("appeal.answered", "human", HOLDER)):
            self.assertIn(act, by_card[fire])
        self.assertNotIn(("appeal.answered", "human", SEAT), by_card[fire],
                         "the seat she contests answered her contest")
        # (issue #635, part two) the stranger finds what her page said: one
        # answer to her contest, the holder's, "the handling was wrong"
        self.assertEqual(
            [(e["actor_type"], e["actor_ref"], e["payload"]) for e in events
             if e["card_id"] == fire and e["literal"] == "appeal.answered"],
            [("human", HOLDER, {"appeal_id": aid,
                                "outcome": "handling_was_wrong",
                                "reason": why["reason"]})],
            "the stranger's verified chain does not carry, once, the answer "
            "her page shows")
        self.assertEqual(by_card[bare],
                         [("appeal.opened", "human", WREN),
                          ("appeal.routed", "system_job", "appeal.route"),
                          ("appeal.answered", "human", SEAT)],
                         "the un-anchored appeal's card is not the three "
                         "seals of its appeal, in order")

        # …and the same stranger refuses her report re-attributed after the
        # fact: one changed field, the same pins, another process.
        with self.conn.cursor() as cur:
            cur.execute("SELECT head_seq, head_hash FROM spine.chain_state "
                        "WHERE tenant_id = %s", (T1,))
            head_seq, head_hash = cur.fetchone()
        capture_before = capture.before_response(self, T1)
        captured_response = self.client.get(f"/api/console/cards/{first}/export")
        capture.response(self, "secondary", captured_response, ca_path, capture_before)
        bundle = captured_response.json()
        [mine] = [e for e in bundle["events"] if e["card_id"] == first
                  and e["literal"] == "report.received"]
        mine["actor_ref"] = WREN
        d = tempfile.mkdtemp(prefix="libration-journey-1-")
        self.addCleanup(shutil.rmtree, d, True)
        forged_path = os.path.join(d, "re-attributed.json")
        with open(forged_path, "w", encoding="utf-8") as f:
            json.dump(bundle, f)
        capture.before_invocation(self, "rewrite", [sys.executable, VERIFIER, forged_path, '--ca', ca_path, '--head', f'{head_seq}:{bytes(head_hash).hex()}'])
        refused = subprocess.run(
            [sys.executable, VERIFIER, forged_path, "--ca", ca_path,
             "--head", f"{head_seq}:{bytes(head_hash).hex()}"],
            capture_output=True, text=True, timeout=600)
        capture.invocation(self, "rewrite", refused)
        self.assertEqual(refused.returncode, 1,
                         refused.stdout + refused.stderr)
        self.assertTrue(refused.stdout.startswith("RED [canonical]"),
                        refused.stdout)


if __name__ == "__main__":
    unittest.main()
