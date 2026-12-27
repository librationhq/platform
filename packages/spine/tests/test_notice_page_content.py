"""#833 NP-1, slice one: the page a notice's link opens shows the words a
named human signed, and says something true when it cannot.

**WHO THIS IS FOR.** A person in harm's way gets a notice whose signed words
end "Open the link in this message for what is known". Before this slice the
page that link opens said "The notice's own content is not published here
yet." on every notice. Now it shows the signed words, after the same three
checks the wire runs before it sends (`notify/send.py::verified_signed_words`).
When it cannot show them it says so, in a draft that renders only on a
fictional campus beside ruling 69's mark (the receipt door's mechanism,
`api/receipt_door.py:144-190`).

**THE WAYS IT CAN FAIL** are named in the slice's failure-mode list; each
test below names the ones it kills (F1-F17 and the attacker's A1, A2, A3,
A6, A10).

**THE PUBLIC ENTRIES.** Every notice here is the living loop's campus
(`test_living_loop.prepare_living_campus`): a member's report (`POST
/api/reports`), the worker's beat drafts it, a signed-in seat approves it
through `POST /api/console/notices/{id}/approve`, the worker's beat
dispatches it to a fake wire, and the page is `GET /n/{token}` with no
session, for a token read off the fake phone's own message. Every
correction is `POST /api/console/cards/{card}/corrections`, every confession
`POST .../confessions`, every resolution `POST /api/console/notices/{id}/
resolve`. Three shapes no route can produce are HAND-MINTED, and each says
so where it is built: a seal whose bytes do not match (an INSERT-only store
holds a tamper only as an inserted row: `test_send_worker.py:737-827`), a
legacy seal without signed words, and a quarantined correction.

**WHAT A STRANGER CAN CHECK.** The words in the page's quotation equal, byte
for byte, the words the fake phone received before its link, and those
equal the stored approval's `rendered_body`. The phone's message is the
reference: it is what the wire actually carried (`send.py:1065`).

**EVERY PAGE THIS MODULE FETCHES IS ALSO CHECKED WHOLE** (`_page`): every
paragraph outside the quotation is one of the page's remaining words or one
of the four drafts beside its mark; the drafts appear only on a fictional
campus; the old sentence never; the banner's second clause only beside the
words; the structure and order are the ones #833 decided.

Fictional data only: the campus is "Meridian Ridge University (synthetic)",
the residents and numbers are the living loop's own.
"""
import html.parser
import json
import logging
import os
import re
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock
from urllib.parse import urlsplit

import psycopg

from packages.spine.tests import db_util
from packages.spine.tests import test_journey_3_recipient_guided as j3
from packages.spine.tests import test_living_loop as loop

T1, SEAT = loop.T1, loop.SEAT
EP, MAIL = loop.EP, loop.MAIL
WREN, OKAFOR, NADIA, TAM = loop.WREN, loop.OKAFOR, loop.NADIA, loop.TAM

# ── THE WORDS, HELD BY THIS MODULE (never read from the product) ─────────
# A test that compared the page with the product's own constant would pass
# whatever the constant said. These are this module's copies; a changed
# draft fails here until the copy changes with it (the walk's rule,
# `walk_case.py:76-82`).
MARK = "DRAFT — not seated"
LABEL = "The words of this notice:"
CORRECTED = "This notice was corrected. Its words are not shown here."
CANNOT = "This notice's words cannot be shown here."
WHAT_CHANGED = "What changed is not shown on this page."
DRAFTS = (LABEL, CORRECTED, CANNOT, WHAT_CHANGED)
#: the sentence this slice retires from every state.
OLD = "The notice's own content is not published here yet."
#: the banner's second clause: true only beside the words.
CLAUSE = "It is shown so the record of what you were told does not vanish."
#: THE ALLOWED SET: the page's remaining words, as patterns over each
#: paragraph's text (`api/app.py::_notice_html`); the values (names, dates)
#: vary. Every paragraph a page serves outside its quotation is one of
#: these, a banner below, or a draft beside its mark: a SUBSET of this set,
#: never an exact list of what one state serves.
TODAY = [re.compile(p + r"\Z") for p in (
    r"Owner: .+\.",
    r"Approved by .+ on .+\.",
    r"This page's notice carries no recorded approval, which should not "
    r"happen; nothing was sent on its authority\.",
    r"No expiry was recorded for this notice\.",
    r"Its recorded expiry was .+\.",
    r"This notice was valid until .+\.",
    r"This notice is valid until .+\.",
    r"Opening this page was counted as a page fetch on this notice's "
    r"delivery record\. A fetch is not a claim that anyone read it\. "
    r"Nothing about your device or location is added to that record\.",
    r"Opening this page was not added to this notice's delivery record\. "
    r"Nothing about your device or location is added to that record\.",
    r"If this is an emergency, call 911\.",
)]
#: THE READING ORDER: where each of TODAY's lines stands (owner, approval,
#: validity, the fetch line, 911), after the heading, the banner, the label,
#: the words and the "what changed" draft.
TODAY_PLACE = (3, 4, 4, 5, 5, 5, 5, 6, 6, 7)
#: the banners' first sentences (`app.py:966-975`, `:1566-1568`).
BANNERS = [re.compile(p) for p in (
    r"This notice has been resolved\.",
    r"This notice has expired\.",
    r"This notice has expired — it expired on [^.]+\.\d+\+00:00\."
    r"|This notice has expired — it expired on [^ ]+ [^ ]+\.",
    r"This notice was withdrawn before it was ever approved, and a message "
    r"should not have gone out for it\.",
    r"This notice was not approved, and a message should not have gone out "
    r"for it\.",
    r"The status of this notice could not be determined, so this page does "
    r"not say whether it is still in effect\.",
)]
#: today's three headers (`test_notice_page.py:283-289`) and the slice's.
HEADERS_KEPT = {"referrer-policy": "no-referrer",
                "x-content-type-options": "nosniff",
                "cache-control": "no-store"}
HEADERS_ADDED = {
    "content-security-policy": ("default-src 'none'; style-src "
                                "'unsafe-inline'; base-uri 'none'; "
                                "form-action 'none'; frame-ancestors 'none'"),
    "x-frame-options": "DENY",
    "x-robots-tag": "noindex, nofollow, noarchive"}
#: the unknown token's response at the tip, measured before this slice
#: (`[probes]/out/today_unknown.*`: 32 bytes, sha256 8fb39dcd…ff32).
UNKNOWN_BODY = b'{"detail":"no such notice page"}'
#: the tags a notice page may carry (no script, link, image, frame, form).
TAGS = {"html", "meta", "title", "body", "main", "h1", "p", "strong",
        "small", "span", "blockquote"}
APP_LOG = "packages.spine.api.app"


class _Rows(dict):
    """A notice's delivery rows by resident: a resident with no row is a
    failure that names the notice and who has rows, never a KeyError."""

    def __init__(self, notice, rows):
        super().__init__(rows)
        self.notice = notice

    def __missing__(self, who):
        raise AssertionError(f"notice {self.notice} made no row for {who}; "
                             f"it made rows for {sorted(self)}")


class Page(html.parser.HTMLParser):
    """The served page as a reader meets it, in document order: `units` is
    each heading, paragraph and quotation outside the quotation, with its
    text and attributes; the quotation's text is unescaped exactly once by
    the parser, so it is compared with the signed bytes as they are."""

    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.units, self.tags, self.lang = [], [], None
        self._open, self._depth = None, 0
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.append((tag, a))
        if tag == "html":
            self.lang = a.get("lang")
        if tag == "blockquote":
            self._depth += 1
            self._open = ("quote", [], a, [])
        elif self._depth:
            self._open[3].append((tag, a))
        elif tag in ("p", "h1"):
            self._open = (tag, [], a, [])

    def handle_endtag(self, tag):
        if self._open is None:
            if tag in ("p", "h1", "blockquote"):
                # a paragraph or quotation closed with none open: the
                # served bytes carried markup of their own (escaping
                # failed). Recorded, so the structure check names it,
                # never a parser crash.
                self.tags.append((f"/{tag} (unopened)", {}))
            return
        if tag == "blockquote":
            self._depth -= 1
            kind, parts, a, inner = self._open
            self.units.append((kind, "".join(parts), a, inner))
            self._open = None
        elif not self._depth and tag in ("p", "h1") and self._open:
            kind, parts, a, inner = self._open
            self.units.append((kind, "".join(parts), a, inner))
            self._open = None

    def handle_data(self, data):
        if self._open is not None:
            self._open[1].append(data)

    @property
    def quote(self):
        q = [u for u in self.units if u[0] == "quote"]
        return q[0] if q else None

    @property
    def said(self):
        """Every paragraph's text outside the quotation, in order."""
        return [t for k, t, _, _ in self.units if k == "p"]


def _style(attrs):
    return {k.strip(): v.strip() for k, v in
            (d.split(":", 1) for d in (attrs.get("style") or "").split(";")
             if ":" in d)}


class _Witness:
    """The acts and the reads both classes below use. BORROWED WHOLE from
    the living loop, never inherited (journey 3's and journey 5's pattern:
    a subclass would run every LivingLoop test again)."""
    _understanding = loop.LivingLoop._understanding
    _beat = loop.LivingLoop._beat
    _report = loop.LivingLoop._report
    _notice_of = loop.LivingLoop._notice_of
    _sign_in = loop.LivingLoop._sign_in
    _authority = loop.LivingLoop._authority

    # ── the acts ────────────────────────────────────────────────────────
    def _ok_beat(self, wire=None, mail=None):
        out = self._beat(wire=wire, mail=mail, sign=self.sign)
        self.assertEqual(out["errors"], {}, out)
        return out

    def _drafted(self, what):
        """A fresh card and its draft: each witness owns its own notice."""
        card = self._report(f"{what}: the east stair of Loop Hall is dark "
                            f"and its exit sign is out ({uuid.uuid4().hex[:6]}).")
        self._ok_beat()
        notice, state = self._notice_of(card)
        self.assertEqual(state, "draft")
        return card, notice

    def _approve(self, notice, line=None):
        self._sign_in()
        if line is not None:
            r = self.client.post(f"/api/console/notices/{notice}/instruction",
                                 json={"line": line})
            self.assertEqual(r.status_code, 200, r.text)
        with self.conn.cursor() as cur:
            cur.execute("SELECT card_id::text FROM spine.notices "
                        "WHERE tenant_id = %s AND notice_id = %s",
                        (T1, notice))
            (card,) = cur.fetchone()
        digest = next(
            n["rendering_hash"]
            for n in self.client.get(
                f"/api/console/cards/{card}/notices").json()["notices"]
            if n["notice_id"] == str(notice)
        )
        r = self.client.post(f"/api/console/notices/{notice}/approve",
                             json={"reason": "every Loop Hall resident must "
                                             "know the stair is dark",
                                   "rendering_hash": digest})
        self.assertEqual(r.status_code, 200, r.text)

    def _send(self, notice):
        """Dispatch through the beat to a fake wire that refuses Wren's
        number (so her row is `failed` and never accepted: a fetch of it is
        counted at once, with no wait on the ruled prefetch window)."""
        phones = j3.Phones(refuse={EP[WREN]})
        self._ok_beat(phones)
        return phones, self._tokens(notice)

    def _tokens(self, notice, channel="sms"):
        with self.conn.cursor() as cur:
            cur.execute("SELECT recipient_ref, page_token::text, "
                        "delivery_id::text, state FROM "
                        "spine.delivery_projections WHERE tenant_id = %s AND "
                        "notice_id = %s AND channel = %s",
                        (T1, notice, channel))
            return _Rows(notice, {m: (t, d, s)
                                  for m, t, d, s in cur.fetchall()})

    def _said_to(self, phones, who):
        """The words a resident's fake phone got before her link, or a
        failure that names who got nothing (never a KeyError)."""
        self.assertIn(EP[who], phones.got, f"{who}'s phone got no message; "
                      f"the wire carried messages to {sorted(phones.got)}")
        return phones.got[EP[who]].rsplit("\n", 1)

    def _banner(self, page):
        """The paragraph after the heading (where an ending banner goes),
        or a failure that names what the page carried."""
        self.assertGreater(len(page.units), 1, f"the page carries only "
                           f"{page.units!r}")
        return page.units[1][1]

    def _sent(self, what, line=None):
        """A fresh notice, approved through the console and sent through the
        beat. Returns (card, notice, the words Okafor's phone got, Okafor's
        token, every row)."""
        card, notice = self._drafted(what)
        self._approve(notice, line)
        phones, rows = self._send(notice)
        said, link = self._said_to(phones, OKAFOR)
        self.assertEqual(urlsplit(link).path, f"/n/{rows[OKAFOR][0]}",
                         "her message carried a link that is not her own")
        return card, notice, said, rows[OKAFOR][0], rows

    def _signed(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT a.artifact->>'rendered_body', a.reason "
                        "FROM spine.notices n JOIN spine.approvals a ON "
                        "a.approval_id = n.approval_id WHERE n.tenant_id = "
                        "%s AND n.notice_id = %s", (T1, notice))
            return cur.fetchone()

    def _event(self, card, literal, **where):
        with self.conn.cursor() as cur:
            cur.execute("SELECT event_id::text, payload FROM spine.events "
                        "WHERE tenant_id = %s AND card_id = %s AND literal "
                        "= %s ORDER BY seq", (T1, card, literal))
            for eid, payload in cur.fetchall():
                if all(payload.get(k) == v for k, v in where.items()):
                    return eid
        self.fail(f"no {literal} {where} on card {card}")

    def _correct(self, card, notice=None, corrects=None, harmed=()):
        self._sign_in()
        body = {"reason": "the notice sent residents down the east stair, "
                          "which was dark",
                "corrects_event_id": corrects or self._event(
                    card, "notice.approved"),
                "harmed_recipients": list(harmed)}
        if notice is not None:
            body["corrects_notice_id"] = notice
        r = self.client.post(f"/api/console/cards/{card}/corrections",
                             json=body)
        self.assertEqual(r.status_code, 200, r.text)

    def _fictional(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT synthetic FROM spine.tenants WHERE "
                        "tenant_id = %s", (T1,))
            return cur.fetchone()[0] is True

    def _page(self, token, *, approval_withheld=False):
        """`GET /n/{token}` with no session, checked whole (W6, the
        structure, the headers) for every state this module serves.
        `approval_withheld`: the notice's approval could not be read or
        verified, so its page has no approval line."""
        self.client.cookies.clear()
        r = self.client.get(f"/n/{token}")
        self.assertEqual(r.status_code, 200, r.text)
        page = Page(r.text)
        fictional = self._fictional()
        # W6: every paragraph outside the quotation is today's remaining
        # words, a banner, or a draft beside its mark (F13).
        shown = page.quote is not None
        for said in page.said:
            if said.endswith(" " + MARK):
                self.assertTrue(fictional, f"a draft on a campus that is "
                                f"not fictional: {said!r}")
                self.assertIn(said[:-len(MARK) - 1], DRAFTS, said)
                continue
            self.assertNotIn(MARK, said)
            if any(p.match(said) for p in TODAY):
                continue
            banner = next((b for b in BANNERS if b.match(said)), None)
            self.assertIsNotNone(banner, f"a sentence this page never had: "
                                         f"{said!r}")
            rest = said[banner.match(said).end():]
            self.assertIn(rest, ("", " " + CLAUSE), said)
            self.assertEqual(rest == " " + CLAUSE, shown,
                             "the banner's clause says the record is shown, "
                             "and it is not (A2)" if not shown else
                             "the words are shown and the banner left off "
                             "its clause")
        self.assertNotIn(OLD, r.text, "the retired sentence (A2)")
        if not fictional:
            for d in DRAFTS:
                self.assertNotIn(d, r.text, "a draft rendered on a campus "
                                            "that is not fictional")
            self.assertNotIn(MARK, r.text)
        # the structure (W-a11y): one language, one heading, no tag a
        # notice page has no use for (F11, F12).
        self.assertEqual(page.lang, "en")
        self.assertEqual(sum(1 for t, _ in page.tags if t == "h1"), 1)
        self.assertEqual({t for t, _ in page.tags} - TAGS, set(),
                         "a tag a notice page has no use for")
        self.assertIn(("main", {}), page.tags)
        # THE PROPERTY, not today's values: the text follows her own text
        # size (a relative unit, never px) and keeps off the screen's edge
        # (a side gutter that is not zero).
        body = _style(dict(page.tags)["body"])
        self.assertRegex(body.get("font", ""),
                         r"^\d*\.?\d+(rem|em|%)(/|\s)",
                         "the text size does not follow hers")
        pad = (body.get("padding") or "").split()
        self.assertTrue(len(pad) in (2, 3, 4) and
                        re.match(r"^\d*\.?\d+(rem|em)$", pad[1]) and
                        float(re.match(r"\d*\.?\d+", pad[1]).group()) > 0,
                        f"no side gutter: padding {body.get('padding')!r}")
        # THE READING ORDER (W-a11y): heading, banner, label, words, the
        # "what changed" draft, then owner, approval, validity, the fetch
        # line, 911; a withheld page's draft stands where the words would.
        place = []
        for kind, text, _, _ in page.units:
            if kind == "h1":
                place.append(0)
            elif kind == "quote":
                place.append(2)
            elif text == f"{WHAT_CHANGED} {MARK}":
                place.append(2.5)
            elif text.endswith(" " + MARK):
                place.append(2)
            else:
                at = [i for i, p in enumerate(TODAY) if p.match(text)]
                place.append(TODAY_PLACE[at[0]] if at else 1)
        self.assertEqual(place, sorted(place),
                         f"the page is not in its reading order: {place}")
        self.assertEqual(place[:1], [0], "the heading does not lead")
        # THE PAGE'S OWN LINES ARE ALL THERE, ONCE EACH, ON EVERY PAGE: who
        # owns the notice, who approved it, until when it holds, the fetch
        # line and 911. Without this a withheld page that dropped the first
        # three passed every test in the tree (the reviewer's round two).
        self.assertEqual([p for p in place if p >= 3],
                         [3, 5, 6, 7] if approval_withheld
                         else [3, 4, 5, 6, 7],
                         "the page lost one of its own lines")
        self.assertNotIn("color", r.text.lower(),
                         "information carried by colour")
        self.assertNotRegex(r.text, r"(?<![-\w])width:\s*\d+px",
                            "a fixed width a 320-pixel phone scrolls past")
        # the headers: today's three kept, and the slice's three added
        # (F14), on every 200 the notice page serves.
        for k, v in {**HEADERS_KEPT, **HEADERS_ADDED}.items():
            self.assertEqual(r.headers.get(k), v, f"header {k}")
        return r, page

    def _shown(self, r, page, words, *, correction=False):
        """The words are on the page: the label (fictional), the quotation,
        then the owner; for a correction, the "what changed" draft beneath.
        Returns nothing; fails on the first difference."""
        fictional = self._fictional()
        kinds = [k for k, _, _, _ in page.units]
        self.assertIn("quote", kinds, "the words are not on the page")
        q = kinds.index("quote")
        kind, text, attrs, inner = page.units[q]
        self.assertEqual(text, words, "the page's words are not the signed "
                                      "bytes the phone got (F1)")
        # everything before the quotation is the heading, the banner and the
        # label: no owner, approval or validity line comes first.
        before = [t for k, t, _, _ in page.units[1:q]]
        for t in before:
            self.assertFalse(any(p.match(t) for p in TODAY),
                             f"{t!r} precedes the words")
        if fictional:
            self.assertEqual(before[-1:], [f"{LABEL} {MARK}"],
                             "the label does not lead the quotation")
            self.assertEqual(attrs.get("aria-labelledby"), "words")
            self.assertIn(("span", {"id": "words"}), page.tags)
        else:
            self.assertNotIn("aria-labelledby", attrs)
        after = [t for k, t, _, _ in page.units[q + 1:]]
        if correction and fictional:
            self.assertEqual(after[0], f"{WHAT_CHANGED} {MARK}",
                             "a correction's page looks complete (A3)")
        else:
            self.assertNotIn(f"{WHAT_CHANGED} {MARK}", after)
        self.assertTrue(after[1 if correction and fictional else 0]
                        .startswith("Owner: "), after)
        # the block: clipped, no default inline margins, wrapping a long
        # word, keeping the bytes' spaces (F11).
        block = _style(attrs)
        self.assertEqual(block.get("overflow"), "hidden")
        self.assertRegex(block.get("margin", ""), r"^\S+ 0$")
        self.assertEqual(len(inner), 1)
        self.assertEqual(inner[0][0], "p")
        para = _style(inner[0][1])
        self.assertEqual((para.get("white-space"), para.get("overflow-wrap")),
                         ("pre-wrap", "anywhere"))

    def _withheld(self, r, page, draft):
        """No words: no quotation, and in their place the draft on a
        fictional campus and nothing on any other."""
        self.assertIsNone(page.quote, "the words are shown")
        drafts = [s for s in page.said if s.endswith(" " + MARK)]
        self.assertEqual(drafts, [f"{draft} {MARK}"] if self._fictional()
                         else [])

    def _hand_mint(self, card, notice, mutate):
        """HAND-MINTED approval: the INSERT-only store holds a tampered or
        legacy seal only as an inserted row (`test_send_worker.py:737-767`).
        `mutate(artifact)` returns (artifact, rendering_hash or None for the
        artifact's own hash)."""
        from packages.spine.notify.compose import (
            NEWEST_SNAPSHOT, artifact_hash, rendering_artifact)
        from packages.spine.notify.token import snapshot_commitment
        with self.conn.cursor() as cur:
            cur.execute(NEWEST_SNAPSHOT, (T1, card, False))
            snap = str(cur.fetchone()[0])
        art, digest = mutate(rendering_artifact(
            self.conn, tenant_id=T1, snapshot_id=snap, notice_id=notice))
        if digest is None:
            digest = artifact_hash(art)
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, "
                "approver_ref, reason, rendering_hash, artifact, "
                "snapshot_digest) VALUES (%s,%s,%s,'hand-minted seal "
                "(witness)',%s,%s,%s) RETURNING approval_id",
                (T1, card, SEAT, digest, json.dumps(art),
                 snapshot_commitment(self.conn, tenant_id=T1,
                                     snapshot_id=snap)))
            approval = cur.fetchone()[0]
            cur.execute("UPDATE spine.notices SET state = 'approved', "
                        "approval_id = %s WHERE tenant_id = %s AND "
                        "notice_id = %s AND state = 'draft'",
                        (approval, T1, notice))
            self.assertEqual(cur.rowcount, 1)


class NoticePageContent(_Witness, unittest.TestCase):
    """Every witness but W2, on one campus database."""
    tearDownClass = loop.LivingLoop.__dict__["tearDownClass"]

    @classmethod
    def setUpClass(cls):
        # the living loop's own two lines, spelled here so the class
        # visibly builds its own database (`test_suite_integrity`).
        db_util.start_db()
        loop.prepare_living_campus(cls)

    def setUp(self):
        self.sign, _, _ = self._authority()

    # ── W1: the signed words, through the console and the wire ──────────
    def test_W1_the_page_shows_the_SIGNED_WORDS_her_phone_got(self):
        """F1, F4, F14 · done-when 1. The words in the quotation are the
        bytes her phone got and the approval stores; the approval's reason,
        another resident's ref, number or link, and her own are not on it."""
        line = "Use the west stair until the east stair is lit."
        card, notice, said, token, rows = self._sent("w1", line)
        body, reason = self._signed(notice)
        self.assertEqual(said, body, "the wire did not carry the signed "
                                     "bytes; this witness's reference moved")
        self.assertIn(line, body, "precondition: the typed line is in the "
                      "signed bytes (the v2 ordinary bodies declare "
                      "{instruction}, 0106)")
        r, page = self._page(token)
        self._shown(r, page, said)
        self.assertNotIn(reason, r.text, "the approval's reason (F4)")
        for other in (WREN, TAM, NADIA):
            for nowhere in (other, EP[other], MAIL[other], rows[other][0]):
                self.assertNotIn(nowhere, r.text, "another resident (F4)")
        for mine in (OKAFOR, EP[OKAFOR], MAIL[OKAFOR]):
            self.assertNotIn(mine, r.text, "her own ref or number")

    def test_W1_through_the_APPLICATIONS_OWN_LOGIN(self):
        """A10. The page reads the approval, the staged corrections and the
        campus's flag as the application's own login, `spine_app` (no
        superuser, no row-security bypass), the way production connects.
        The login is made the way `test_appeal_clock.py:1232-1245` makes it
        (`db/apply_harness.py`'s Gate-A rehearsal: LOGIN and a scratch
        password on this test database only, taken away at the end)."""
        _, notice, said, token, _ = self._sent("w1-app")
        with self.conn.cursor() as cur:
            cur.execute("ALTER ROLE spine_app LOGIN PASSWORD 'np1-app-login'")
        self.addCleanup(self.conn.execute,
                        "ALTER ROLE spine_app NOLOGIN PASSWORD NULL")
        dsn = (f"postgresql://spine_app:np1-app-login@127.0.0.1:"
               f"{db_util.PORT}/postgres")
        with psycopg.connect(dsn, autocommit=True) as app:
            self.assertEqual(app.execute(
                "SELECT current_user, r.rolsuper, r.rolbypassrls FROM "
                "pg_roles r WHERE r.rolname = current_user").fetchone(),
                ("spine_app", False, False))
        before = os.environ["SPINE_DATABASE_URL"]
        os.environ["SPINE_DATABASE_URL"] = dsn
        try:
            r, page = self._page(token)
        finally:
            os.environ["SPINE_DATABASE_URL"] = before
        self._shown(r, page, said)

    def test_W1b_the_words_come_from_the_ARTIFACT_never_a_re_render(self):
        """F1. HAND-MINTED, because no route can produce it: a seal whose
        `rendered_body` is not what `render_body` would compose from the
        notice's columns, its hash recomputed and its four content fields
        intact. The wire sends the artifact's bytes (`send.py:972`), so a
        page that re-rendered would show her different words than her
        phone got."""
        card, notice = self._drafted("w1b")

        def mint(art):
            art["rendered_body"] = art["rendered_body"].replace(
                "Campus notice about", "Campus notice (sealed as signed) "
                "about")
            return art, None
        self._hand_mint(card, notice, mint)
        phones, rows = self._send(notice)
        said = self._said_to(phones, OKAFOR)[0]
        self.assertIn("(sealed as signed)", said)
        from packages.spine.notify.templates import render_body
        self.assertNotEqual(said, render_body(self.conn, tenant_id=T1,
                                              notice_id=notice),
                            "precondition: the fixture must differ from a "
                            "re-render, or this witness cannot fail")
        r, page = self._page(rows[OKAFOR][0])
        self._shown(r, page, said)

    # ── W3: a correction withholds only the notice it names ─────────────
    def _corrected(self, r, page, words):
        self._withheld(r, page, CORRECTED)
        self.assertNotIn(words, r.text, "the corrected words (F5)")

    def test_W3_a_correction_naming_the_notice_withholds_it_while_STAGED(
            self):
        """F5, F6, A2, A6 · done-when 3 (the old link). Read before the
        beat folds it: the staged row alone withholds."""
        card, notice, said, token, _ = self._sent("w3-staged")
        self._shown(*self._page(token), said)
        self._correct(card, notice, harmed=[OKAFOR])
        self._corrected(*self._page(token), said)

    def test_W3_a_correction_naming_the_notice_withholds_it_once_FOLDED(self):
        """F5, F6, A6. After the fold seals it into the chain."""
        card, notice, said, token, _ = self._sent("w3-folded")
        self._shown(*self._page(token), said)
        self._correct(card, notice, harmed=[OKAFOR])
        self._ok_beat()
        self._event(card, "correction.issued", corrects_notice_id=notice)
        self._corrected(*self._page(token), said)

    def test_W3_CONFESSED_the_old_link_withholds_and_the_CORRECTIONS_OWN_page_says_what_is_missing(  # noqa: E501
            self):
        """F5, F16, A3 · done-when 3 (NOT met by this slice: the page cannot
        say what changed; #537 and #859 carry it). The confession is sent;
        the old link stays withheld; the confession's own link shows its
        signed words and, beneath them, the "what changed" draft."""
        card, notice, said, token, _ = self._sent("w3-confessed")
        self._shown(*self._page(token), said)
        self._correct(card, notice, harmed=[OKAFOR])
        self._ok_beat()
        first = self._event(card, "correction.issued",
                            corrects_notice_id=notice)
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{card}/confessions", json={
            "correction_event_id": first,
            "expiry": (datetime.now(timezone.utc)
                       + timedelta(days=2)).isoformat()})
        self.assertEqual(r.status_code, 200, r.text)
        apology, _ = self._notice_of(card, harm=True)
        phones, mail = j3.Phones(), j3.Mailbox()
        self._ok_beat(phones, mail)
        own = self._tokens(apology)
        self.assertIn(OKAFOR, own, "the confession made no row for her")
        apology_said = self._said_to(phones, OKAFOR)[0]
        self.assertEqual(apology_said, self._signed(apology)[0])
        self._corrected(*self._page(token), said)
        r, page = self._page(own[OKAFOR][0])
        self._shown(r, page, apology_said, correction=True)
        self.assertNotIn(self._signed(apology)[1], r.text,
                         "the correction's internal reason (F4)")

    def test_W3_a_QUARANTINED_correction_naming_the_notice_withholds_it(self):
        """F6, A6. HAND-MINTED, because no route can produce it: the
        corrections route always declares the session's human (`_actor`),
        so the fold never quarantines what it stages. This row names the
        notice and declares no human, so the fold refuses it ("human-act
        literal without its human", `store/fold.py:466-476`); the staged row
        stays, marked folded (`fold.py:528-541`), and still withholds."""
        card, notice, said, token, _ = self._sent("w3-quarantined")
        self._shown(*self._page(token), said)
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s,%s,'correction.issued',%s) "
                "RETURNING staging_id::text",
                (T1, card, json.dumps({
                    "corrects_event_id": self._event(card,
                                                     "notice.approved"),
                    "corrects_notice_id": notice,
                    "reason": "a correction nobody signed",
                    "harmed_recipients": []})))
            staged = cur.fetchone()[0]
        self._ok_beat()
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.staging_quarantine WHERE "
                        "tenant_id = %s AND staging_row->>'staging_id' = %s",
                        (T1, staged))
            self.assertEqual(cur.fetchone()[0], 1,
                             "precondition: the fold quarantined the row")
        self._corrected(*self._page(token), said)

    def test_W3_a_correction_that_names_NO_NOTICE_leaves_the_words(self):
        """A1 (the attacker's refutation 1), negative, each on its own
        notice: a correction of the card's report, and a record correction
        of one of this notice's own delivery events (it carries the
        notice's id in its payload) naming no notice. Neither says this
        notice's guidance was wrong, so neither withholds."""
        card, notice, said, token, _ = self._sent("w3-report")
        self._correct(card, corrects=self._event(card, "report.received"))
        self._ok_beat()
        self._shown(*self._page(token), said)

        card, notice, said, token, _ = self._sent("w3-delivery")
        self._ok_beat()
        suppressed = self._event(card, "delivery.endpoint_suppressed",
                                 notice_id=notice)
        self._correct(card, corrects=suppressed)
        self._shown(*self._page(token), said)
        self._ok_beat()
        self._shown(*self._page(token), said)

    def test_W3_a_MALFORMED_correction_payload_cannot_raise(self):
        """F3. HAND-MINTED staged rows on the notice's card whose payloads
        are not objects, or name the notice as a number or an object: the
        read is guarded, nothing raises, and none of them names this
        notice."""
        card, notice, said, token, _ = self._sent("w3-malformed")
        with self.conn.cursor() as cur:
            for payload in ('["x"]', '"x"', '5',
                            '{"corrects_notice_id": 5}',
                            '{"corrects_notice_id": {"id": "x"}}'):
                cur.execute("INSERT INTO spine.event_staging (tenant_id, "
                            "card_id, literal, payload) VALUES "
                            "(%s,%s,'correction.issued',%s::jsonb)",
                            (T1, card, payload))
        self._shown(*self._page(token), said)

    # ── W4: an ended notice keeps its words under its banner ────────────
    def test_W4_a_RESOLVED_notice_shows_its_banner_then_its_words(self):
        """F7 · done-when 4."""
        _, notice, said, token, _ = self._sent("w4-resolved")
        self._sign_in()
        r = self.client.post(f"/api/console/notices/{notice}/resolve",
                             json={"reason": "the stair is lit again"})
        self.assertEqual(r.status_code, 200, r.text)
        r, page = self._page(token)
        self.assertEqual(self._banner(page), "This notice has been resolved. "
                         + CLAUSE)
        self._shown(r, page, said)

    def test_W4_a_corrected_notice_that_ENDS_keeps_the_first_sentence_alone(
            self):
        """A2. Corrected (a record correction naming it, nobody harmed),
        then resolved: the banner's clause would say the record is shown
        beside nothing, so the banner keeps its first sentence alone."""
        card, notice, said, token, _ = self._sent("w4-corrected")
        self._correct(card, notice)
        self._sign_in()
        r = self.client.post(f"/api/console/notices/{notice}/resolve",
                             json={"reason": "the stair is lit again"})
        self.assertEqual(r.status_code, 200, r.text)
        r, page = self._page(token)
        self.assertEqual(self._banner(page), "This notice has been resolved.")
        self._corrected(r, page, said)

    def test_W4_an_EXPIRED_correction_keeps_its_words_by_CLOCK_then_by_STATE(
            self):
        """F7 · done-when 4. A confession is sent with a two-day expiry;
        once it is sent, its clock is set to a minute ago (as
        `test_notice_page.py` sets an expiry: the state is held by
        construction, never by how fast this machine reaches the beat). The
        page says it expired, then shows its words; once the worker's beat
        ends it on that clock (`expire_due_notices`, Q-35) the state banner
        leads instead."""
        card, notice, _, _, _ = self._sent("w4-expired")
        self._correct(card, notice, harmed=[OKAFOR])
        self._ok_beat()
        first = self._event(card, "correction.issued",
                            corrects_notice_id=notice)
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{card}/confessions", json={
            "correction_event_id": first,
            "expiry": (datetime.now(timezone.utc)
                       + timedelta(days=2)).isoformat()})
        self.assertEqual(r.status_code, 200, r.text)
        apology, _ = self._notice_of(card, harm=True)
        phones, mail = j3.Phones(), j3.Mailbox()
        self._ok_beat(phones, mail)
        said = self._said_to(phones, OKAFOR)[0]
        token = self._tokens(apology)[OKAFOR][0]
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET expiry = now() - interval "
                        "'1 minute' WHERE tenant_id = %s AND notice_id = %s "
                        "AND state = 'notice_active'", (T1, apology))
            self.assertEqual(cur.rowcount, 1, "precondition: the confession "
                             "was sent and is live")
        r, page = self._page(token)
        banner = self._banner(page)
        self.assertTrue(banner.startswith(
            "This notice has expired — it expired on "), banner)
        self.assertTrue(banner.endswith(CLAUSE), banner)
        self._shown(r, page, said, correction=True)
        out = loop.worker.beat(self.conn, tenant_id=T1, adapter=None,
                               email_adapter=None, understanding=None,
                               sign=self.sign, now=datetime.now(timezone.utc))
        self.assertEqual(out["errors"], {}, out)
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE notice_id = "
                        "%s", (apology,))
            self.assertEqual(cur.fetchone()[0], "expired")
        r, page = self._page(token)
        self.assertEqual(self._banner(page), "This notice has expired. "
                         + CLAUSE)
        self._shown(r, page, said, correction=True)

    # ── W5: the miss and the record ─────────────────────────────────────
    def test_W5_an_UNKNOWN_token_is_todays_bytes_and_does_no_new_work(self):
        """F9. THE PROPERTIES: every miss answers the same bytes, and they
        are the base's answer (`UNKNOWN_BODY`, recorded from the base by the
        design's probe, sha256 8fb39dcd…ff32), with none of the notice
        page's headers; and no statement runs on a miss beyond the row's own
        lookup and the ride-back page's own reads (`ride_back.page`, counted
        here by calling it with the same token)."""
        real = psycopg.Cursor.execute

        def counted(fetch):
            seen = []

            def counting(cur, query, *a, **k):
                seen.append(str(query))
                return real(cur, query, *a, **k)
            with mock.patch.object(psycopg.Cursor, "execute", counting):
                out = fetch()
            return out, seen

        self.client.cookies.clear()
        token = str(uuid.uuid4())
        r, seen = counted(lambda: self.client.get(f"/n/{token}"))
        other = self.client.get(f"/n/{uuid.uuid4()}")
        answer = lambda x: (x.status_code, x.content, dict(x.headers))  # noqa: E731
        self.assertEqual(answer(r), answer(other),
                         "two misses answer differently")
        self.assertEqual(r.status_code, 404)
        self.assertEqual(r.content, UNKNOWN_BODY, "not the base's body")
        self.assertEqual(r.headers.get("content-length"), str(len(r.content)))
        self.assertEqual(r.headers.get("content-type"), "application/json")
        for k in {**HEADERS_KEPT, **HEADERS_ADDED}:
            self.assertNotIn(k, r.headers, "the miss carries the page's "
                                           "headers")
        from packages.spine import ride_back
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (T1,))
            asked, own = counted(lambda: ride_back.page(
                conn, tenant_id=T1, token=token))
        self.assertIsNone(asked, "precondition: the token is no ask's")
        self.assertEqual(len(seen), 2 + len(own),
                         f"the miss runs statements beyond its lookup and "
                         f"the ride-back page's own: {seen}")
        self.assertIn("set_config", seen[0])
        self.assertIn("FROM spine.delivery_projections d", seen[1])
        self.assertEqual(seen[2:], own,
                         "the miss path's reads after the lookup are not "
                         "the ride-back page's own")

    def test_W5_a_real_fetch_is_still_COUNTED_beside_the_words(self):
        """F10 · done-when 5. Wren's number was refused, so her row never
        reached an accept and the ruled prefetch window does not apply: the
        fetch is counted at once, and the page still shows the words."""
        _, notice, said, _, rows = self._sent("w5-counted")
        token, delivery, state = rows[WREN]
        self.assertEqual(state, "failed")
        r, page = self._page(token)
        self._shown(r, page, said)
        self.assertIn("Opening this page was counted", r.text)
        with self.conn.cursor() as cur:
            cur.execute("SELECT fetch_count FROM spine.delivery_projections "
                        "WHERE delivery_id = %s", (delivery,))
            self.assertEqual(cur.fetchone()[0], 1)

    def test_W5_a_FAILED_campus_flag_read_logs_its_class_never_its_text(
            self):
        """F4 (the log). The campus's flag cannot be read: the page is 200
        with its words and no draft, and the one ERROR line about the flag
        names the delivery and the failure's TYPE. A database error's text
        can quote a statement or a value, so neither its text nor a
        traceback is logged (#870 round one, point 9a). The failure is
        INJECTED, and its text carries a fictional address so a line that
        logged the text would be seen to."""
        _, notice, said, token, rows = self._sent("w5-flag")
        real = psycopg.Cursor.execute
        leak = "permission denied near wren@example.edu"

        def lost(cur, query, *a, **k):
            if "synthetic FROM spine.tenants" in str(query):
                raise psycopg.errors.InsufficientPrivilege(leak)
            return real(cur, query, *a, **k)
        self.client.cookies.clear()
        with mock.patch.object(psycopg.Cursor, "execute", lost), \
                self.assertLogs(APP_LOG, "ERROR") as logged:
            r = self.client.get(f"/n/{token}")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(Page(r.text).quote[1], said)
        self.assertNotIn(MARK, r.text)
        flag = [rec for rec in logged.records
                if "fictional flag" in rec.getMessage()]
        self.assertEqual(len(flag), 1, logged.output)
        line = flag[0].getMessage()
        self.assertIn(rows[OKAFOR][1], line, "the line names no delivery")
        self.assertIn("(InsufficientPrivilege)", line)
        self.assertNotIn("wren@example.edu", line)
        self.assertIsNone(flag[0].exc_info, "a traceback was logged")

    # ── W6: on a campus that is not fictional, no draft renders ─────────
    def test_W6_a_campus_that_is_NOT_FICTIONAL_serves_no_draft(self):
        """F13. The tree's way to make a campus not fictional in a test is
        to clear `spine.tenants.synthetic` for the test and put it back
        (`test_appeals.py:381-392`). The words still show (they are the
        founder's seated bodies with a named human's line); no label, no
        mark, no draft; a withheld page shows nothing in the draft's place
        (`_page` checks every page this way when the flag is clear)."""
        card, notice, said, token, _ = self._sent("w6")
        card2, notice2, said2, token2, _ = self._sent("w6-corrected")
        self._correct(card2, notice2)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.tenants SET synthetic = false WHERE "
                        "tenant_id = %s", (T1,))
        self.addCleanup(self.conn.execute, "UPDATE spine.tenants SET "
                        "synthetic = true WHERE tenant_id = %s", (T1,))
        r, page = self._page(token)
        self._shown(r, page, said)
        r, page = self._page(token2)
        self._corrected(r, page, said2)
        # THE PROPERTY: nothing stands in the words' place. After the
        # heading come only the page's own lines (`_page` holds them to
        # their reading order): no quotation, no draft, no banner.
        rest = [t for k, t, _, _ in page.units[1:]]
        self.assertTrue(rest, "the withheld page lost its own lines")
        for t in rest:
            self.assertTrue(any(p.match(t) for p in TODAY),
                            f"{t!r} stands in the withheld words' place")


class HostileLines(_Witness, unittest.TestCase):
    """W-hostile on its OWN campus database: its four notices are four
    reports, and the intake damper throttles a campus that files more than
    the law allows in its window, so these do not share the other class's
    campus (the attack module's `EveryTemplate` splits for the same
    reason)."""
    tearDownClass = loop.LivingLoop.__dict__["tearDownClass"]

    @classmethod
    def setUpClass(cls):
        # the living loop's own two lines, spelled here so the class
        # visibly builds its own database (`test_suite_integrity`).
        db_util.start_db()
        loop.prepare_living_campus(cls)

    def setUp(self):
        self.sign, _, _ = self._authority()

    # ── W-hostile: what the typed line may lawfully carry ───────────────
    def test_W_hostile_lines_round_trip_as_TEXT_in_a_CLIPPED_block(self):
        """F11, F12, F17. Each line is accepted by the console's instruction
        route (the only lawful hostile source: no public route writes graph
        labels or campus names), signed, sent, and shown: the quotation's
        text equals the signed bytes exactly, it is one paragraph, the
        markup is text, the address is not a link, and the block clips."""
        for name, line in (
                ("markup", 'Use the <b>west</b> stair & say "hi" to \'Desk\''
                           ' &amp; see https://example.edu/a?b=1&c=2 '
                           '</blockquote><h1>Fake</h1><script>x()</script>'),
                ("marks", "U" + "́" * 300 + "se the west stair."),
                ("zero-width", "Use the west​ stair‏ now⁠."),
                ("long-word", "W" * 500)):
            with self.subTest(line=name):
                _, notice, said, token, _ = self._sent(f"hostile-{name}",
                                                       line)
                self.assertIn(line, said, "precondition: the line is in the "
                              "signed bytes")
                r, page = self._page(token)
                self._shown(r, page, said)
                self.assertNotIn("<b>", r.text)
                self.assertNotIn("<script>", r.text)


class SealRefused(_Witness, unittest.TestCase):
    """W2 on its OWN campus database: a notice whose seal does not hold is
    refused by the wire on every later beat (the drive is resumed), so the
    three seals share one beat here and poison no other witness's beat.
    Each seal is still its own fresh notice. HAND-MINTED, because no route
    can produce them: the approve route always computes the hash over the
    bytes it seals, and an INSERT-only store holds a tamper only as an
    inserted row (`test_send_worker.py:737-827`)."""
    tearDownClass = loop.LivingLoop.__dict__["tearDownClass"]

    @classmethod
    def setUpClass(cls):
        # the living loop's own two lines, spelled here so the class
        # visibly builds its own database (`test_suite_integrity`).
        db_util.start_db()
        loop.prepare_living_campus(cls)

    def setUp(self):
        self.sign, _, _ = self._authority()

    def test_W2_a_seal_that_does_not_hold_shows_NOTHING_and_says_so(self):
        """F2, F3, F10, F15 · done-when 2. Hash over other bytes (`seal`);
        another notice's content under a valid hash, the belt (`belt`,
        `send.py:956-971`); a seal from before D-086 piece 2 with no
        content keys (`legacy`, `send.py:823-827`). For each: the wire sent
        nothing, the page is 200 with no words and the "cannot be shown"
        draft, the ERROR line names the class and the notice and no value,
        and the fetch is still recorded."""
        from packages.spine.notify.compose import artifact_hash

        def other_bytes(art):
            return art, artifact_hash(
                {**art, "rendered_body": "the words that WERE signed"})

        def re_pointed(art):
            art["instruction"] = "A line this notice never carried."
            return art, None

        keep = ("snapshot_id", "recipient_count", "criteria_version",
                "criteria_trace", "sample", "sample_suppressed",
                "k_threshold")

        def legacy(art):
            return {k: art[k] for k in keep}, b"\x00" * 32

        cases = [("seal", other_bytes), ("belt", re_pointed),
                 ("legacy", legacy)]
        drafted = [(cls, mutate, *self._drafted(f"w2-{cls}"))
                   for cls, mutate in cases]
        for cls, mutate, card, notice in drafted:
            self._hand_mint(card, notice, mutate)
        phones = j3.Phones()
        self._beat(wire=phones, sign=self.sign)
        self.assertEqual(phones.sent, [], "bytes left under a seal that "
                                          "does not hold")
        for cls, _, _, notice in drafted:
            with self.subTest(seal=cls):
                rows = self._tokens(notice)
                self.assertEqual(rows[OKAFOR][2], "queued",
                                 "precondition: the mint made her row and "
                                 "the drive refused it")
                token, delivery = rows[OKAFOR][0], rows[OKAFOR][1]
                with self.assertLogs(APP_LOG, "ERROR") as logged:
                    r, page = self._page(token, approval_withheld=True)
                self._withheld(r, page, CANNOT)
                [line] = [m for m in logged.output if notice in m]
                self.assertIn(f"({cls})", line,
                              "the log does not name the class")
                for nowhere in ("Campus notice about", OKAFOR, EP[OKAFOR],
                                "hand-minted"):
                    self.assertNotIn(nowhere, line, "the log carries a "
                                                    "value")
                with self.conn.cursor() as cur:
                    cur.execute("SELECT fetch_count FROM "
                                "spine.delivery_projections WHERE "
                                "delivery_id = %s", (delivery,))
                    self.assertEqual(cur.fetchone()[0], 1,
                                     "the fetch was not recorded on a "
                                     "withheld page (F10)")


if __name__ == "__main__":
    unittest.main()
