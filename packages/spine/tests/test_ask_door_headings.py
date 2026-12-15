"""EVERY PAGE OF THE ASK DOOR HAS ITS HEADING (issue 1113).

At `/ask` a person can send her words to the campus as a report
(`POST /ask/report`). When the campus's web intake queued that press instead
of filing it (the cap, a backlog, or the same words a third time within a
minute) and her words did not trip the danger wire, her page had no heading:
the safety line, one sentence saying her report waits in line, and the page's
mark. A person using a screen reader moves to a page's heading first. And a
press of words with nothing visible in them (only spaces, or only a
zero-width space) got no page at all: a plain-text 500.

THE RULE A TEST CAN FAIL ON (the charge's decision 2): on every page the door
renders on a fictional campus, the element right after the safety line's
paragraph is the page's only `<h1>`, and its text, entities decoded, equals
the page's `<title>`. Every page that takes the guidance gets its title and
its lead from ONE composer in `ask_door.py`; the four builders that do not
(`ask_form`, `refused`, `ask_read`, `not_here`) keep their own, and the census
below names exactly those five as the functions that build a page.

THE PROOF IS ONE TABLE. The door's routes are read from the app's own
resolved table (`test_console_route_guard._resolved`, each method and path
`ask_door._under_door` accepts), and each route declares its outcomes in
`OUTCOMES`: a route added later fails until someone decides its rows. Every
POST row runs with words that trip the wire and words that do not (each
fixture's verdict asserted first: issue 1068 is changing the danger list),
except the rows named in `NO_HIT_ONLY` and `HIT_ONLY`, each with its reason.
The exemptions are named rows too (`EXEMPT`): `not_here` keeps the safety
line alone; a handler's fault keeps the door policy's plain-text 500; what
the framework answers before any handler runs (another method, a deeper
path) answers as it answers anywhere else.

THE OVERFLOW ROWS FROM THE RECEIVING SIDE. They press through the public
door on the door's own connection (`ask_door._conn`, not patched), logged in
as the application's role `spine_app` (a login made as
`test_appeal_clock._app_login` makes one, taken away again so the role is as
before). The cap is shut and opened by the product's own settings
(`damper.ADMISSION`, `damper.BURST`), never by a clock or by filling a
window of real time; every other row runs with the cap open. Each row's
records are found by a fresh tag in its fictional words, never by counting a
table: a later press's opportunistic drain can land an earlier row's queued
report.

RED FIRST on main 39c5ad1a: the no-hit overflow rows (the cap, the cap on a
second campus, the trailing slash, the burst), the presses of words with
nothing visible in them, and the census. GUARDS (green on main, held so the
refactor moves nothing else): every other row.

`ANSWERS` keeps what each row answered (status, headers, body with link
tokens, receipts and short references masked), so the same table can be run
against main's `ask_door.py` and compared.

Every campus, word, number and seat here is fictional.
"""
import ast
import html
import os
import pathlib
import re
import sys
import unittest
import uuid
from contextlib import contextmanager
from html.parser import HTMLParser
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import record_requests, ride_back  # noqa: E402
from packages.spine.api import ask_door, receipt_door  # noqa: E402
from packages.spine.intake import damper  # noqa: E402
from packages.spine.intake.tripwire import tripwire_hit  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_ask_a_named_human as ask  # noqa: E402
from packages.spine.tests.test_console_route_guard import (  # noqa: E402
    _resolved)

T1, T2 = ask.T1, ask.T2
SAFETY = ride_back.SAFETY
NS = receipt_door.NOT_SEATED
DRAFTS = ask_door.ASK_DRAFTS
#: Words that do not trip the wire, and words that do (B1's gas leak).
CALM = "The fictional Loop Hall laundry door is stuck again"
DANGER = ask.GAS
APP_PASSWORD = "ask-door-headings-test"
#: Decision 5: the press's three sentences stay byte for byte as on main
#: 39c5ad1a, so each page asserts them whole, typed here and never read from
#: the module they pin (a sentence changed there fails here). They are DRAFT
#: and the founder's to seat; issue 1127 is filed for the words of the
#: press's pages, and the change that rewords them edits these three pins.
QUEUED = ("Your report is saved but still waiting in line — campus is "
          "receiving an unusual number of reports right now, so it has not "
          "been opened yet and has no reference number. Do not wait for it. "
          "Call the numbers above.")
SENT = ("Your report was not discarded — it continues on the normal path "
        "too, and the campus team will see it.")
REFUSED = ("Nothing was sent as a report: the words were empty or could not "
           "be kept.")

#: Every route of the door, and the outcomes it is driven through. A POST
#: outcome is driven with words that trip the wire and words that do not,
#: except where `NO_HIT_ONLY` or `HIT_ONLY` names it.
OUTCOMES = {
    "GET /ask": (
        "the form", "the form on a second fictional campus",
        "unavailable: the campus read fails", "not_here"),
    "POST /ask": (
        "refused: empty", "refused: over 2,000 characters",
        "refused: a character the page cannot keep", "filed",
        "unavailable: the campus read fails", "unavailable: the write fails",
        "not_here"),
    "GET /ask/{token}": (
        "refused: a well-formed unknown link", "refused: a malformed link",
        "waiting", "escalated", "no_seat",
        *(f"class {c}" for c in ask_door.CLASS_SENTENCE),
        "unavailable: the request read fails", "not_here"),
    "POST /ask/report": (
        "refused: empty", "refused: only spaces",
        "refused: only a zero-width space", "refused: a NUL",
        "refused: over 20,000 characters",
        "overflowed: the cap", "overflowed: the cap on a second campus",
        "overflowed: the cap, with a trailing slash",
        "overflowed: a burst with the cap open",
        "admitted", "admitted: the seal fails",
        "admitted: the overlay read fails",
        "unavailable: the campus read fails",
        "unavailable: the filing fails",
        "not_here", "not_here: only spaces"),
}
#: (route, outcome): why only words that do not trip the wire.
NO_HIT_ONLY = {
    ("POST /ask", "refused: empty"): "empty words cannot trip the wire",
    ("POST /ask/report", "refused: empty"): "the same",
    ("POST /ask/report", "refused: only spaces"): "the same",
    ("POST /ask/report", "refused: only a zero-width space"): "the same",
    ("POST /ask/report", "not_here: only spaces"): "the same",
    ("POST /ask/report", "overflowed: a burst with the cap open"):
        "a hit is never content-throttled (`damper.submit_report`)",
    ("POST /ask/report", "overflowed: the cap on a second campus"):
        "the page this change cures; the hit page is the first campus's row",
    ("POST /ask/report", "overflowed: the cap, with a trailing slash"):
        "the same bytes as the row without the slash, which has both",
}
#: (route, outcome): why only words that trip the wire.
HIT_ONLY = {
    ("POST /ask/report", "admitted: the seal fails"):
        "only an engaged filing is sealed",
}
#: The exempt rows: each asserts only that it answers as on main.
EXEMPT = ("not_here keeps the safety line alone",
          "a handler's fault keeps the plain-text 500",
          "HEAD /ask is the framework's", "PUT /ask is the framework's",
          "GET /ask/a/b is the framework's")

#: What each row answered, masked (see the module's docstring).
ANSWERS = {}


# ── reading a page as she receives it ──────────────────────────────────────
class _Reader(HTMLParser):
    """The page's `<title>`, its `<h1>` count, and the body's elements in
    order, each as (tag, its whole text with entities decoded)."""

    VOID = frozenset({"meta", "input", "br", "img", "hr", "link"})

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title, self.h1, self.elements = None, 0, []
        self._in_title = self._in_body = False
        self._depth = 0

    def handle_starttag(self, tag, attrs):
        if tag == "h1":
            self.h1 += 1
        if tag == "title":
            self._in_title, self.title = True, ""
        elif tag == "body":
            self._in_body = True
        elif self._in_body:
            if self._depth == 0:
                self.elements.append([tag, ""])
            if tag not in self.VOID:
                self._depth += 1

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        elif tag == "body":
            self._in_body = False
        elif self._in_body and tag not in self.VOID:
            self._depth -= 1

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        elif self._in_body and self._depth > 0:
            self.elements[-1][1] += data


def _read(text):
    reader = _Reader()
    reader.feed(text)
    reader.close()
    reader.elements = [tuple(e) for e in reader.elements]
    return reader


def _masked(text):
    """Her link's token, a receipt, a short reference and a row's fresh tag
    (`_tag`, echoed in her control's hidden field), each replaced by a word:
    what differs between two runs of the same row."""
    text = re.sub(r"\([0-9a-f]{12}\)", "(TAG)", text)
    text = re.sub(r"/ask/[A-Za-z0-9_-]{43}", "/ask/LINK", text)
    text = re.sub(r"/r/[A-Za-z0-9_-]{43}", "/r/RECEIPT", text)
    return re.sub(r"(" + re.escape(ask_door.REFERENCE_LABEL)
                  + r" <b>)[^<]*(</b>)", r"\1REF\2", text)


def _lead(hit):
    """The lead the door's one judgment gives: the guidance on a hit, else
    N-5's heading with its NOT_SEATED note."""
    if hit:
        return [("h1", receipt_door.DEFLECTION_HEADING),
                *(("p", f"{s} {NS}") for s in receipt_door.DEFLECTION_SAYS)]
    return [("h1", DRAFTS["N-5"]), ("p", NS)]


def _whole(hit, *rest):
    """A composed page, element by element, as she receives it."""
    return [("p", SAFETY), *_lead(hit), *rest, ("p", ride_back.DRAFT_MARK)]


def _not_here_bytes():
    return ride_back._html(ask_door.NOT_HERE_TITLE,
                           f"<p>{html.escape(SAFETY)}</p>")


def _tag():
    return uuid.uuid4().hex[:12]


# ── the census: one composer, four builders ─────────────────────────────────
class OneComposer(unittest.TestCase):
    """Decision 1: the functions of `ask_door.py` that build a page."""

    def test_pages_are_built_by_one_composer_and_four_builders(self):
        """A page built by hand anywhere else fails here until someone
        decides its row. LIMIT, said: a new branch inside one of the four
        builders is held only by the table's rows."""
        source = pathlib.Path(ask_door.__file__).read_text(encoding="utf-8")
        builders = set()
        for node in ast.parse(source).body:
            if any(isinstance(n, ast.Name) and n.id == "_page"
                   for n in ast.walk(node)):
                builders.add(getattr(node, "name", f"line {node.lineno}"))
        self.assertEqual(builders, {"_composed", "ask_form", "refused",
                                    "ask_read", "not_here"})


# ── the table ───────────────────────────────────────────────────────────────
class Table(ask._Door):
    """Every route of the door, every declared outcome, and decision 2 on
    each (or its named exemption)."""

    @classmethod
    def setUpClass(cls):
        # This class connects as the application's role itself, so it builds
        # its own database here, in its own setup (test_suite_integrity).
        db_util.start_db()
        ask._open(cls, started=True)
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        # her side, holding no cookie; a fault is answered, never raised
        cls.her = TestClient(app, raise_server_exceptions=False)
        with cls.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                        "display_name, synthetic) VALUES (%s, 'ask-two', "
                        "'Ask Two College', true) ON CONFLICT DO NOTHING",
                        (T2,))

    @classmethod
    def tearDownClass(cls):
        cls.her.close()
        super().tearDownClass()

    def setUp(self):
        super().setUp()
        self.her.cookies.clear()
        # the cap open for every row that does not shut it
        cap = mock.patch.dict(damper.ADMISSION,
                              {"unverified_per_window": 10_000})
        cap.start()
        self.addCleanup(cap.stop)
        self.driven = set()

    # ── her acts ────────────────────────────────────────────────────────
    def _send(self, method, path, words=None):
        self.her.cookies.clear()
        if words is None:
            return self.her.request(method, path)
        return self.her.request(method, path, data={"words": words})

    def _row(self, route, outcome, hit, r):
        """Record what the row answered; the row's name."""
        name = f"{route}: {outcome}" + ("" if hit is None else
                                         " [hit]" if hit else " [no hit]")
        self.assertNotIn(name, ANSWERS, "a row driven twice")
        ANSWERS[name] = {"status": r.status_code,
                         "headers": dict(sorted(r.headers.items())),
                         "body": _masked(r.text)}
        self.driven.add((route, outcome, hit))
        return name

    def _words(self, hit, text=None):
        words = (DANGER if hit else CALM) if text is None else text
        self.assertEqual(tripwire_hit(words), hit,
                         "fixture: the wire's verdict on these words")
        return words

    def _done(self, route, part=lambda outcome: True):
        """Every declared outcome of this route (of the part this test
        drives: the parts of one route's tests divide its outcomes) was
        driven, a POST's with both verdicts unless named."""
        want = set()
        for outcome in filter(part, OUTCOMES[route]):
            if not route.startswith("POST"):
                want.add((route, outcome, None))
                continue
            for hit in (False, True):
                if hit and (route, outcome) in NO_HIT_ONLY:
                    continue
                if not hit and (route, outcome) in HIT_ONLY:
                    continue
                want.add((route, outcome, hit))
        self.assertEqual(self.driven, want)

    # ── the rule and its exemptions ────────────────────────────────────
    # Each row is its own sub-test: one red row never hides the next.
    def assertHeaded(self, r, name):
        """Decision 2."""
        with self.subTest(row=name):
            page = _read(r.text)
            self.assertGreaterEqual(len(page.elements), 2, name)
            self.assertEqual(page.elements[0], ("p", SAFETY), name)
            self.assertEqual(page.elements[1][0], "h1",
                             f"{name}: no heading after the safety line")
            self.assertEqual(page.h1, 1, f"{name}: not one heading")
            self.assertEqual(page.elements[1][1], page.title,
                             f"{name}: the heading is not the title")

    def assertWhole(self, r, name, status, expected):
        """The status, the door's six headers, and the whole page,
        element by element, link tokens and references masked."""
        with self.subTest(row=name):
            self.assertEqual(r.status_code, status, name)
            self.assertEqual(
                {k: r.headers.get(k) for k in ask_door.HEADERS},
                dict(ask_door.HEADERS), name)
            self.assertEqual(r.headers["content-type"],
                             "text/html; charset=utf-8", name)
            self.assertHeaded(r, name)
            self.assertEqual(_read(_masked(r.text)).elements, expected,
                             name)

    def assertNotHere(self, r, name):
        """Exempt: the safety line alone, byte for byte as on main."""
        with self.subTest(row=name):
            self.assertEqual(r.status_code, 404, name)
            self.assertEqual(r.text, _not_here_bytes(), name)
            self.assertEqual(_read(r.text).h1, 0, name)

    @contextmanager
    def _not_fictional(self):
        self._q("UPDATE spine.tenants SET synthetic = false "
                "WHERE tenant_id = %s", T1)
        try:
            yield
        finally:
            self._q("UPDATE spine.tenants SET synthetic = true "
                    "WHERE tenant_id = %s", T1)

    @contextmanager
    def _on(self, tenant):
        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": tenant}):
            yield

    def _down(self, target, name):
        return mock.patch.object(
            target, name,
            side_effect=psycopg.errors.OperationalError("fictional fault"))

    # ── GET /ask ───────────────────────────────────────────────────────
    def test_get_ask(self):
        route = "GET /ask"
        r = self._send("GET", "/ask")
        name = self._row(route, "the form", None, r)
        self.assertEqual(r.status_code, 200, name)
        self.assertHeaded(r, name)
        with self._on(T2):
            r = self._send("GET", "/ask")
        name = self._row(route, "the form on a second fictional campus",
                         None, r)
        self.assertEqual(r.status_code, 200, name)
        self.assertHeaded(r, name)
        with self._down(record_requests, "fictional"):
            r = self._send("GET", "/ask")
        name = self._row(route, "unavailable: the campus read fails", None,
                         r)
        self.assertWhole(r, name, 503, [("p", SAFETY),
                                        ("h1", receipt_door.UNAVAILABLE)])
        with self._not_fictional():
            r = self._send("GET", "/ask")
        self.assertNotHere(r, self._row(route, "not_here", None, r))
        self._done(route)

    # ── POST /ask ──────────────────────────────────────────────────────
    def _refused_question(self, words, why, kept, hit, outcome):
        r = self._send("POST", "/ask", words)
        name = self._row("POST /ask", outcome, hit, r)
        self.assertWhole(r, name, 422, _whole(
            hit, ("p", why), ("p", f"{DRAFTS['N-6']} {NS}"),
            ("form", f"{DRAFTS['N-7']} {NS}{kept}{DRAFTS['N-8']} {NS}")))

    def test_post_ask(self):
        route = "POST /ask"
        self._refused_question(self._words(False, "   "), ask_door.WHY_EMPTY,
                               "   ", False, "refused: empty")
        for hit in (False, True):
            words = self._words(hit, f"{DANGER if hit else CALM} "
                                     + "z" * 2001)
            self._refused_question(words, ask_door.WHY_TOO_LONG, words, hit,
                                   "refused: over 2,000 characters")
            words = self._words(hit, (DANGER if hit else CALM) + "\x00.")
            self._refused_question(
                words, ask_door.WHY_UNKEEPABLE, words.replace("\x00", ""),
                hit, "refused: a character the page cannot keep")
            words = self._words(hit, f"{DANGER if hit else CALM} ({_tag()})")
            r = self._send("POST", "/ask", words)
            name = self._row(route, "filed", hit, r)
            filed = [("p", f"{ask_door.REFERENCE_LABEL} REF"),
                     ("p", "http://testserver/ask/LINK"),
                     ("p", f"{DRAFTS['N-9']} {NS}")]
            if hit:
                filed.append(("form", f"{ask_door.CONTROL} {NS}"))
            self.assertWhole(r, name, 200, _whole(hit, *filed))
            unavailable = [("p", receipt_door.UNAVAILABLE),
                           ("p", f"{ask_door.ROW_14} {NS}")]
            if hit:
                # her control survives: her words go on only if she presses
                unavailable.append(("form", f"{ask_door.CONTROL} {NS}"))
            for outcome, target, attr, seated_only in (
                    ("unavailable: the campus read fails", record_requests,
                     "fictional", True),
                    ("unavailable: the write fails", record_requests,
                     "file_request", False)):
                with self._down(target, attr):
                    r = self._send("POST", "/ask", words)
                name = self._row(route, outcome, hit, r)
                expected = ([("p", SAFETY), ("h1", receipt_door.UNAVAILABLE)]
                            if seated_only else _whole(hit, *unavailable))
                self.assertWhole(r, name, 503, expected)
                self.assertEqual(
                    [html.unescape(v) for v in
                     re.findall(r'name=words value="([^"]*)"', r.text)],
                    [] if seated_only else ([words] if hit else []), name)
            with self._not_fictional():
                r = self._send("POST", "/ask", words)
            self.assertNotHere(r, self._row(route, "not_here", hit, r))
        self._done(route)

    # ── GET /ask/{token} ───────────────────────────────────────────────
    def _her_row(self, outcome, token, sentence=None):
        r = self._send("GET", f"/ask/{token}")
        name = self._row("GET /ask/{token}", outcome, None, r)
        # issue 1077 is changing this builder's rows: decision 2 only, with
        # the fixture's own state confirmed
        self.assertHeaded(r, name)
        if sentence is not None:
            self.assertIn(sentence, html.unescape(r.text),
                          f"fixture: {name} is not in its state")

    def test_get_her_link(self):
        route = "GET /ask/{token}"
        self._her_row("refused: a well-formed unknown link", "A" * 43,
                      DRAFTS["N-12"])
        self._her_row("refused: a malformed link", "short", DRAFTS["N-12"])
        token, _rid, _ = self._asked(f"{ask.WORDS} (waiting {_tag()})")
        self._her_row("waiting", token, DRAFTS["N-10"])
        passed, rid, _ = self._asked(f"{ask.WORDS} (passed {_tag()})")
        self.assertEqual(self._pass(rid).status_code, 200)
        self._her_row("escalated", passed, DRAFTS["N-11"])
        self._leave(ask.BACKUP)
        self._leave(ask.OFFICER)
        try:
            self._her_row("no_seat", token, DRAFTS["N-13"])
        finally:
            self._return(ask.OFFICER)
            self._return(ask.BACKUP)
        for cls, key in ask_door.CLASS_SENTENCE.items():
            t, rid, _ = self._asked(f"{ask.WORDS} ({cls} {_tag()})")
            self.assertEqual(self._answer(rid, cls).status_code, 200, cls)
            self._her_row(f"class {cls}", t, DRAFTS[key])
        with self._down(record_requests, "her_state"):
            r = self._send("GET", f"/ask/{token}")
        name = self._row(route, "unavailable: the request read fails", None,
                         r)
        self.assertWhole(r, name, 503, _whole(
            False, ("p", receipt_door.UNAVAILABLE),
            ("p", f"{ask_door.ROW_14} {NS}")))
        with self._not_fictional():
            r = self._send("GET", "/ask/" + "A" * 43)
        self.assertNotHere(r, self._row(route, "not_here", None, r))
        self._done(route)

    # ── POST /ask/report ───────────────────────────────────────────────
    def _press_row(self, outcome, hit, words, path="/ask/report"):
        r = self._send("POST", path, words)
        return r, self._row("POST /ask/report", outcome, hit, r)

    def _refused_press(self, outcome, hit, words):
        reports = self._count("spine.reports")
        held = self._count("spine.intake_overflow")
        r, name = self._press_row(outcome, hit, words)
        self.assertWhole(r, name, 422, _whole(
            hit, ("p", REFUSED),
            ("p", f"{DRAFTS['N-5']} {NS}")))
        with self.subTest(row=name):
            self.assertNotIn("<form", r.text, name)
            # refused before any filing: no drain ran, so the counts are
            # exact
            self.assertEqual((self._count("spine.reports"),
                              self._count("spine.intake_overflow")),
                             (reports, held), f"{name}: something was filed")
        return r

    def test_press_refusals(self):
        route = "POST /ask/report"
        empty = self._refused_press("refused: empty", False,
                                    self._words(False, ""))
        for outcome, words in (("refused: only spaces", "   "),
                               ("refused: only a zero-width space",
                                "​")):
            r = self._refused_press(outcome, False,
                                    self._words(False, words))
            with self.subTest(row=outcome):
                self.assertEqual(r.content, empty.content,
                                 f"{outcome}: not the empty press's page")
        for hit in (False, True):
            self._refused_press("refused: a NUL", hit,
                                self._words(hit, (DANGER if hit else CALM)
                                            + "\x00."))
            self._refused_press("refused: over 20,000 characters", hit,
                                self._words(hit, (DANGER if hit else CALM)
                                            + " " + "z" * 20_000))
        self._done(route, lambda o: o.startswith("refused"))

    @contextmanager
    def _as_app(self):
        """The door's own connection logged in as `spine_app`, as
        `test_appeal_clock._app_login` makes one; the role is as before
        afterwards (db_util fingerprints its login and password)."""
        role = ("SELECT rolcanlogin, rolpassword FROM pg_authid "
                "WHERE rolname = 'spine_app'")
        before = self._q(role)
        self.assertEqual(before, [(False, None)],
                         "fixture: spine_app already logs in")
        self._q(f"ALTER ROLE spine_app LOGIN PASSWORD '{APP_PASSWORD}'")
        try:
            dsn = (f"postgresql://spine_app:{APP_PASSWORD}@127.0.0.1:"
                   f"{db_util.PORT}/postgres")
            with psycopg.connect(dsn, autocommit=True) as app:
                self.assertEqual(app.execute(
                    "SELECT current_user, r.rolsuper FROM pg_roles r WHERE "
                    "r.rolname = current_user").fetchone(),
                    ("spine_app", False), "fixture: not the app's role")
            with mock.patch.dict(os.environ, {"SPINE_DATABASE_URL": dsn}):
                yield
        finally:
            self._q("ALTER ROLE spine_app NOLOGIN PASSWORD NULL")
        self.assertEqual(self._q(role), before, "the role was left changed")

    def _her_records(self, tag):
        """(her queued rows, the reports filed) carrying the tag, on any
        campus, by the owner connection."""
        queued = self._q(
            "SELECT tenant_id::text, payload->>'source_channel', "
            "payload->>'verification_tier', payload->>'reporter_ref', "
            "payload->>'content_text' FROM spine.intake_overflow WHERE "
            "position(%s in payload->>'content_text') > 0", tag)
        filed = self._q("SELECT tenant_id::text FROM spine.reports WHERE "
                        "position(%s in content_text) > 0", tag)
        return queued, filed

    def _overflow_row(self, outcome, hit, tenant=T1, path="/ask/report",
                      shut=True):
        tag = _tag()
        words = self._words(hit, f"{DANGER if hit else CALM} ({tag})")
        settings = (mock.patch.dict(damper.ADMISSION,
                                    {"unverified_per_window": 0}) if shut
                    else mock.patch.dict(damper.BURST,
                                         {"identical_tolerance": 0}))
        with self._as_app(), self._on(tenant), settings:
            r, name = self._press_row(outcome, hit, words, path)
        self.assertWhole(r, name, 200, _whole(
            hit, ("p", f"{QUEUED} {NS}")))
        queued, filed = self._her_records(tag)
        with self.subTest(row=name):
            self.assertEqual(queued, [(tenant, "member_web", "unverified",
                                       None, words)],
                             f"{name}: her queued row")
            self.assertEqual(filed, [], f"{name}: a report was filed")
        return r

    def test_press_overflows(self):
        route = "POST /ask/report"
        pages = {}
        for hit in (False, True):
            pages[hit] = self._overflow_row("overflowed: the cap", hit)
        self._overflow_row("overflowed: the cap on a second campus", False,
                           tenant=T2)
        r = self._overflow_row("overflowed: the cap, with a trailing slash",
                               False, path="/ask/report/")
        with self.subTest(row="the trailing slash"):
            self.assertEqual(r.content, pages[False].content,
                             "the trailing slash answers other bytes")
        self._overflow_row("overflowed: a burst with the cap open", False,
                           shut=False)
        self._done(route, lambda o: o.startswith("overflowed"))

    def _seals(self, card):
        return self._q("SELECT count(*) FROM spine.event_staging WHERE "
                       "tenant_id = %s AND card_id = %s AND literal = "
                       "'redirect.deflection_sealed'", T1, card)[0][0]

    def test_press_files_or_cannot(self):
        from packages.spine.api import app as door
        route = "POST /ask/report"
        admitted = (("p", f"{SENT} {NS}"),
                    ("p", f"{ask_door.RECEIPT_SAID} {NS}"),
                    ("p", ask_door.RECEIPT_LABEL))
        unavailable = (("p", receipt_door.UNAVAILABLE),
                       ("p", f"{ask_door.ROW_14} {NS}"))
        real = door.submit_report

        def overlay_unread(*args, **kwargs):
            # the filing lands; the overlay read after it fails
            return {**real(*args, **kwargs), "card_id": "not-a-card"}

        for hit in (False, True):
            def words():
                tag = _tag()
                return tag, self._words(hit, f"{DANGER if hit else CALM} "
                                             f"({tag})")
            tag, w = words()
            r, name = self._press_row("admitted", hit, w)
            self.assertWhole(r, name, 200, _whole(hit, *admitted))
            [(card,)] = self._q("SELECT card_id::text FROM spine.reports "
                                "WHERE position(%s in content_text) > 0",
                                tag)
            self.assertEqual(self._seals(card), 1 if hit else 0, name)
            if hit:
                tag, w = words()
                with self._down(door, "_seal_deflection"):
                    r, name = self._press_row("admitted: the seal fails",
                                              hit, w)
                self.assertWhole(r, name, 200, _whole(hit, *admitted))
                [(card,)] = self._q(
                    "SELECT card_id::text FROM spine.reports WHERE "
                    "position(%s in content_text) > 0", tag)
                self.assertEqual(self._seals(card), 0, name)
            tag, w = words()
            with mock.patch.object(door, "submit_report",
                                   side_effect=overlay_unread):
                r, name = self._press_row("admitted: the overlay read fails",
                                          hit, w)
            self.assertWhole(r, name, 200, _whole(hit, *admitted))
            self.assertIn("/r/", r.text, name)
            self.assertEqual(len(self._her_records(tag)[1]), 1, name)
            for outcome, patch, files, seated_only in (
                    ("unavailable: the campus read fails",
                     self._down(record_requests, "fictional"), 0, True),
                    ("unavailable: the filing fails",
                     self._down(door, "submit_report"), 0, False)):
                tag, w = words()
                with patch:
                    r, name = self._press_row(outcome, hit, w)
                expected = ([("p", SAFETY), ("h1", receipt_door.UNAVAILABLE)]
                            if seated_only else _whole(hit, *unavailable))
                self.assertWhole(r, name, 503, expected)
                self.assertNotIn("<form", r.text, name)
                self.assertEqual(len(self._her_records(tag)[1]), files, name)
            tag, w = words()
            with self._not_fictional():
                r, name = self._press_row("not_here", hit, w)
            self.assertNotHere(r, name)
            self.assertEqual(self._her_records(tag), ([], []), name)
        with self._not_fictional():
            r, name = self._press_row("not_here: only spaces", False,
                                      self._words(False, "   "))
        self.assertNotHere(r, name)
        self._done(route, lambda o: not o.startswith(("refused",
                                                      "overflowed")))

    # ── the routes, and the exemptions ─────────────────────────────────
    def test_the_table_names_every_route_of_the_door(self):
        served = {vp for vp, _dep, _shape in _resolved()[0]
                  if ask_door._under_door(vp.split(" ", 1)[1])}
        self.assertEqual(served, set(OUTCOMES))

    def test_the_exempt_rows_answer_as_before(self):
        # a handler's fault: the door policy's plain-text 500, no page
        for method, path, words in (("GET", "/ask", None),
                                    ("POST", "/ask", CALM),
                                    ("GET", "/ask/" + "A" * 43, None),
                                    ("POST", "/ask/report", CALM)):
            with mock.patch.object(ask_door, "_tenant",
                                   side_effect=RuntimeError("fault")):
                r = self._send(method, path, words)
            name = self._row(f"{method} {path}", EXEMPT[1], None, r)
            self.assertEqual(
                (r.status_code, r.headers["content-type"], r.text),
                (500, "text/plain; charset=utf-8", "Internal Server Error"),
                name)
        # what the framework answers before any handler runs answers as it
        # answers a path outside the door (the door adds only its headers)
        for exempt, method, path, outside in (
                (EXEMPT[2], "HEAD", "/ask", "/healthz"),
                (EXEMPT[3], "PUT", "/ask", "/healthz"),
                (EXEMPT[4], "GET", "/ask/a/b", "/nowhere/a/b")):
            r = self._send(method, path)
            name = self._row(path, exempt, None, r)
            other = self._send(method, outside)
            self.assertEqual((r.status_code, r.content),
                             (other.status_code, other.content), name)
            self.assertNotIn(SAFETY, r.text, name)


if __name__ == "__main__":
    unittest.main()
