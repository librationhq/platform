"""EVERY CONTEST ON HER RECEIPT (issue #624; the founder's decision of
21 November 2026: "land AP1 as scoped and fix the page as its own issue").

A member who has contested more than once on one receipt reads, on the page
her link serves (`GET /r/{receipt}`), the true state of every contest: that
a named human holds it while it is open (or, where nobody holds it, only that
she contested), and the authorized seat's answer to it once it is given. Until
this change her page read the newest contest only (`appeal.receipt`: `ORDER
BY a.created_at DESC LIMIT 1`), so the answer to an earlier contest was sealed,
visible to the seat, and never reached her.

**WHAT IS READ.** Every assertion reads what her page serves, as she would
receive it: a client that never signs in and holds nothing but her receipt.
The seat's acts go through the console's own routes on a separate client.
The tables are read only to say that the page is true of the stored appeals
(their number, their order, held or answered), never in place of the page.

**WHAT HOLDS EACH STATE.** Rows, never speed: the web door's cap and the
damper's burst clock are lengthened for every test, so no state depends on how
fast the machine answers; and each contest is its own request. The page's
order is the moment the door received each contest, as its sealed
`appeal.opened` carries it (`provenance.time`), which each fixture reads from
the stored rows. For a contest the door took at once that is also the order of
`created_at`; for one queued past the cap it is not (the drain stamps the
appeal row), and one test drives that road.

**THE WORDS** for a held contest and for each outcome are written out here,
as `test_appeals` writes them, so a change in the organ cannot move the
expectation with it; they are the hand's drafts under the DRAFT mark. The one
words this change adds are two routine labels, on a receipt that holds more
than one contest only: "Contest {n}:", which tells the entries apart, and
"Your contests", which names their list.

**NOT COVERED.** A receipt minted under a key that has since rotated
(issue #601's cases, not supported on main); a browser or a screen reader
(none runs in this tree: the accessible route is shown here by the served
markup); the SMS door (no receipt to anchor on).

The first two tests are a reviewer's (AP1 attack, round one, on `e1877b65`,
`test_appeal_hit_record_attack.py` at `d03fcafa`), brought here without their
expected-failure marks. Fictional campus, seats and identities only.
"""
import html
import os
import pathlib
import subprocess
import sys
import unittest
import uuid
from html.parser import HTMLParser
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.intake import damper  # noqa: E402
from packages.spine.intake.damper import content_key  # noqa: E402
from packages.spine.intake.tripwire import tripwire_hit  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.app_role_fixture import install_app_login  # noqa: E402
from packages.spine.tests.test_journey_1_member_reports import (  # noqa: E402
    _page_headers, _page_html, _page_texts)

REPO = pathlib.Path(__file__).resolve().parents[3]
TENANT = db_util.TENANT
SEAT, ONCALL, PW = "dean-rivera", "ops-lead", "meridian-sandbox"
#: (2026-11-22, issue #651) the seat that takes over a contest nobody holds,
#: so that it can be answered; ops-lead approves its zones only, so the
#: registry's campus-wide order never reaches it
TAKER = ONCALL
#: the registry's campus-wide seats, which hold a contest when the on-call
#: cannot (issue #651); a contest is unheld here only while both have left
CAMPUS_WIDE = ("r-okafor", "dean-rivera")
POLICY = "retention/v0:notice-delivery (fictional)"
#: Ruling 69's mark, as her page prints it after each draft.
MARK = "DRAFT — not seated"
#: Today's words for her contest, written out (`appeal.HELD`, `UNHELD`,
#: `ANSWERED`, `OUTCOME_WORDS`, `WHY_NOT`): the hand's drafts, unchanged.
HELD = "You said this was wrong. A named human holds that."
UNHELD = "You said this was wrong."
TOLD = {
    "covered": ("you were covered",
                "The person who checked found that our notice did reach "
                "you."),
    "should_have_been": ("you should have been covered, and a correction "
                         "follows",
                         "The person who checked found that you should have "
                         "been told, and that we did not tell you."),
    "correctly_not_covered": ("you were correctly not covered",
                              "The person who checked found the problem was "
                              "not where you were, so no notice went to "
                              "you."),
    "record_expired": (f"the record has expired under {POLICY}",
                       "We no longer keep the record that would show what "
                       "happened, so we cannot say more than this."),
}
#: A receipt-shaped string no key signed (test_member_door's NOWHERE).
NOWHERE = "/r/" + "A" * 43


def _said(held, outcome):
    """One contest's words on her page, as they stand today."""
    words = HELD if held else UNHELD
    if outcome is None:
        return words
    told, why_not = TOLD[outcome]
    return f"{words} Answered: {told}. {why_not}"


def _entry(n, held, outcome):
    """The paragraph of her n-th contest when her receipt holds more than
    one: the routine label, the contest's own words, and the mark."""
    return f"Contest {n}: {_said(held, outcome)} {MARK}"


class _Served(HTMLParser):
    """The served page as events, for the markup's own assertions."""

    def __init__(self):
        super().__init__()
        self.events = []

    def handle_starttag(self, tag, attrs):
        self.events.append(("start", tag, attrs))

    def handle_endtag(self, tag):
        self.events.append(("end", tag, None))

    def handle_data(self, data):
        self.events.append(("data", data, None))


def _served(page):
    reader = _Served()
    reader.feed(page)
    reader.close()
    return reader.events


class ReceiptEveryContest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": db_util.DSN,
            "SPINE_TENANT_ID": TENANT,
            "SPINE_SESSION_SECRET": "test-session-secret",
        })
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        # The Fold (#482): the API's sockets are the fictional app login.
        os.environ["SPINE_DATABASE_URL"] = install_app_login(cls)
        from fastapi.testclient import TestClient

        from packages.spine.api import app as api
        cls.api = api
        # the reviewer's one client (seat and member, cookies cleared)
        cls.client = TestClient(api.app)
        cls.addClassCleanup(cls.client.close)
        # the seat's own client, and hers: she never signs in and holds
        # nothing but the link her report gave her
        cls.seat = TestClient(api.app)
        cls.addClassCleanup(cls.seat.close)
        cls.her = TestClient(api.app, raise_server_exceptions=False)
        cls.addClassCleanup(cls.her.close)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (TENANT,))
            cur.execute(
                "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
                "VALUES (%s, %s)", (TENANT, ONCALL))
            # the one retention policy this campus runs (test_appeals'
            # fixture: no producer of retention clocks exists yet)
            cur.execute(
                "INSERT INTO spine.retention_clocks (tenant_id, subject_ref, "
                "data_class, policy_ref, expires_at) VALUES (%s, "
                "'fictional-subject', 'notice_delivery', %s, "
                "now() + interval '1 day')", (TENANT, POLICY))

    def setUp(self):
        self.client.cookies.clear()
        self.her.cookies.clear()
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))
        # the burst clock held open by construction, not by speed
        self.enterContext(mock.patch.dict(
            damper.BURST, {"window_seconds": 3600}))

    # ── fixtures: her acts and the seat's, each through its public door ──
    def _rows(self, sql, *params):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def _report(self, by=None):
        tag = uuid.uuid4().hex[:12]
        response = self.client.post("/api/reports", json={
            "reporter_ref": by or f"report-{tag}@example.edu",
            "content_text": f"The fictional {tag} hall light is out."})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["disposition"], "admitted")
        return response.json(), tag

    def _contest(self, receipt, words):
        response = self.client.post("/api/reports", json={
            "content_text": words, "appeal": {"receipt": receipt}})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["disposition"], "appealed",
                         response.text)
        return response.json()

    def _sign_in(self, handle=SEAT, client=None):
        signed_in = (client or self.client).post(
            "/api/console/session/login",
            json={"handle": handle, "password": PW})
        self.assertEqual(signed_in.status_code, 200, signed_in.text)

    def _holder(self, appeal_id, client):
        """(2026-11-22, issue #651) The seat that holds this contest, read
        from the record: only it answers. Where nobody holds it, a seat she
        does not contest (`TAKER`) takes it over first, by its own recorded
        act, so an unheld contest is answered only once it is held."""
        [(holder,)] = self._rows(
            "SELECT routed_to FROM spine.appeals WHERE tenant_id = %s "
            "AND appeal_id = %s", TENANT, appeal_id)
        if holder is None:
            self._sign_in(TAKER, client)
            taken = client.post(
                f"/api/console/appeals/{appeal_id}/take-over",
                json={"reason": "Fictional: nobody held this contest."})
            self.assertEqual(taken.status_code, 200, taken.text)
            holder = TAKER
        self._sign_in(holder, client)
        return holder

    def _body(self, appeal_id, outcome):
        body = {"outcome": outcome,
                "reason": "The fictional notice was reviewed."}
        if outcome == "record_expired":
            body["policy"] = POLICY
        elif self._rows("SELECT 1 FROM spine.appeals WHERE tenant_id = %s "
                        "AND appeal_id = %s AND NOT concerns ? 'report_id'",
                        TENANT, appeal_id):
            # issue #651: a question with no object names the cards it was
            # checked against (none: the campus has none for it)
            body["checked_cards"] = []
        return body

    def _nobody_holds(self):
        """No on-call, and the registry's campus-wide seats have left: the
        order finds nobody (issue #651). Undone after the test."""
        with self.conn.cursor() as cur:
            cur.execute("DELETE FROM spine.oncall_contacts WHERE "
                        "tenant_id = %s", (TENANT,))
            cur.execute("UPDATE spine.operators SET active = false WHERE "
                        "tenant_id = %s AND handle = ANY(%s)",
                        (TENANT, list(CAMPUS_WIDE)))
        self.addCleanup(self._rows, "UPDATE spine.operators SET active = "
                        "true WHERE tenant_id = %s AND handle = ANY(%s) "
                        "RETURNING handle", TENANT, list(CAMPUS_WIDE))
        self.addCleanup(self._rows, "INSERT INTO spine.oncall_contacts "
                        "(tenant_id, contact_ref) VALUES (%s, %s) "
                        "RETURNING contact_ref", TENANT, ONCALL)

    def _answer(self, appeal_id, outcome):
        """The authorized seat answers one contest (the console's route),
        signed in on its own client, never on hers. (2026-11-22, issue
        #651: ~~SEAT~~ the seat that holds it, `_holder`.)"""
        self._holder(appeal_id, self.seat)
        response = self.seat.post(
            f"/api/console/appeals/{appeal_id}/answer",
            json=self._body(appeal_id, outcome))
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(self._rows(
            "SELECT state, answer_class FROM spine.appeals WHERE "
            "tenant_id = %s AND appeal_id = %s", TENANT, appeal_id),
            [("answered", outcome)], "fixture: the answer was not sealed")

    def _stored(self, report_id):
        """Her report's contests as stored: (id, held, outcome), in the
        order the door received them (the sealed `appeal.opened`'s
        provenance time; every contest here came through a door, so each
        has one). A fixture check, never the assertion."""
        rows = self._rows(
            "SELECT a.appeal_id::text, a.routed_to IS NOT NULL, "
            "a.answer_class, (o.payload->'provenance'->>'time')::timestamptz "
            "FROM spine.appeals a JOIN spine.event_staging o "
            "ON o.tenant_id = a.tenant_id AND o.card_id = a.card_id "
            "AND o.literal = 'appeal.opened' "
            "AND o.payload->>'appeal_id' = a.appeal_id::text "
            "WHERE a.tenant_id = %s AND a.concerns->>'report_id' = %s "
            "ORDER BY 4", TENANT, report_id)
        self.assertEqual(len({r[3] for r in rows}), len(rows),
                         "fixture: two contests share a received moment, or "
                         "one has none, so the order would rest on the "
                         "tie-break")
        self.assertEqual(len(rows), self._rows(
            "SELECT count(*) FROM spine.appeals WHERE tenant_id = %s "
            "AND concerns->>'report_id' = %s", TENANT, report_id)[0][0],
            "fixture: a contest has no one sealed opening")
        return [r[:3] for r in rows]

    # ── her page, as she receives it ─────────────────────────────────────
    def _her_page(self, receipt, client=None):
        """GET /r/{receipt} with nothing but her receipt; HTML, 200, the
        page headers, and her receipt nowhere in it."""
        r = (client or self.her).get(f"/r/{receipt}")
        self.assertFalse(receipt in r.text, "a page carries its receipt")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(
            {k: r.headers.get(k) for k in self.api._PAGE_HEADERS},
            self.api._PAGE_HEADERS)
        return r

    def _entries(self, page):
        """The text of each list item, in document order."""
        entries, open_ = [], None
        for kind, value, _ in _served(page):
            if kind == "start" and value == "li":
                open_ = []
            elif kind == "end" and value == "li":
                entries.append(" ".join(" ".join(open_).split()))
                open_ = None
            elif kind == "data" and open_ is not None:
                open_.append(value)
        return entries

    def _expected_page(self, contests):
        """Her page's exact bytes for a received report whose contests are
        `contests`, [(held, outcome)] in the order the door received them —
        built here, never by the renderer: today's page for none or one; for
        more, the same page with the contests' named list where the one
        contest stood, leading."""
        from packages.spine import ride_back
        from packages.spine.api import receipt_door as door
        rest = [f"{door.DRAFTS['received']} {MARK}",
                f"{door.NO_NEED_TO_REPORT_AGAIN} {MARK}",
                f"{door.ANYONE_WITH_THE_LINK} {MARK}", ride_back.DRAFT_MARK]
        head = [ride_back.SAFETY, door.TITLE]
        if len(contests) <= 1:
            return _page_html(
                head + [f"{_said(*c)} {MARK}" for c in contests] + rest)
        listed = (f"<p><span id=contests>Your contests</span> "
                  f"<small>{MARK}</small></p><ul aria-labelledby=contests>"
                  + "".join(
                      f"<li><p>{html.escape(f'Contest {n}: {_said(*c)}')} "
                      f"<small>{MARK}</small></p></li>"
                      for n, c in enumerate(contests, 1)) + "</ul>")
        return _page_html(head + rest).replace("</h1>", "</h1>" + listed, 1)

    def _shows(self, receipt, report_id, contests, when):
        """Her page says exactly `contests` — [(held, outcome)], in the
        order the door received them — and nothing beyond its words; and
        the stored appeals are those contests, in that order."""
        self.assertEqual([(h, o) for _, h, o in self._stored(report_id)],
                         contests, f"fixture {when}: the stored contests are "
                                   "not the ones this test filed")
        r = self._her_page(receipt)
        texts = _page_texts(r.text)
        if not contests:
            self.assertNotIn(UNHELD, r.text,
                             f"her page {when} shows a contest")
            self.assertNotIn("<ul", r.text)
        elif len(contests) == 1:
            self.assertEqual(texts[2], f"{_said(*contests[0])} {MARK}",
                             f"her page {when} does not say her contest")
            self.assertNotIn("<ul", r.text)
            self.assertNotIn("<ol", r.text)
        else:
            self.assertEqual(
                self._entries(r.text),
                [_entry(n, *c) for n, c in enumerate(contests, 1)],
                f"her page {when} does not show every contest, each in its "
                "own state, in the order the door received them")
            self.assertEqual(texts[2:3 + len(contests)],
                             [f"Your contests {MARK}"]
                             + [_entry(n, *c) for n, c in
                                enumerate(contests, 1)],
                             f"her page {when} does not lead with her "
                             "contests")
        self.assertEqual(r.text, self._expected_page(contests),
                         f"her page {when} carries bytes beyond its words")
        self.assertEqual(sorted(r.headers.multi_items()),
                         _page_headers(self.api,
                                       self._expected_page(contests)))
        return r

    # ── the three roads to two contests on one receipt ───────────────────
    def _words(self, tag, road):
        """(first, second): calm words, then words that make a second
        contest on the same receipt by `road`."""
        alarm = f"There is smoke in the fictional {tag} hall."
        if road == "false_then_true":
            # the same content key, only the tripwire's verdict differs
            # (AP1 records the later true hit as its own appeal)
            calm = alarm.replace("smoke", "s​moke", 1)
        elif road == "other_words":
            calm = f"Nobody told me the fictional {tag} hall was shut."
        else:
            calm = f"Nobody told me the fictional {tag} hall was shut."
            alarm = f"I still say nobody told me about the {tag} hall."
        return calm, alarm

    def _road(self, road):
        """One receipt, two contests by `road`, her page read after every
        act. The first is answered `should_have_been` on the road that
        needs an answer before a second contest can stand."""
        report, tag = self._report()
        receipt, rid = report["receipt"], report["report_id"]
        first_words, second_words = self._words(tag, road)
        self.assertFalse(tripwire_hit(first_words), "fixture: calm words hit")
        if road == "false_then_true":
            self.assertTrue(tripwire_hit(second_words))
            self.assertEqual(content_key(first_words),
                             content_key(second_words))
        elif road == "other_words":
            self.assertTrue(tripwire_hit(second_words))
            self.assertNotEqual(content_key(first_words),
                                content_key(second_words))
        else:
            self.assertFalse(tripwire_hit(second_words))
        first = self._contest(receipt, first_words)["appeal_id"]
        self._shows(receipt, rid, [(True, None)], "after her first contest")
        if road == "after_answer":
            self._answer(first, "should_have_been")
            self._shows(receipt, rid, [(True, "should_have_been")],
                        "after her first contest was answered")
        second = self._contest(receipt, second_words)["appeal_id"]
        self.assertNotEqual(first, second,
                            "fixture: the receipt holds one contest only")
        self.assertEqual([a for a, _, _ in self._stored(rid)],
                         [first, second])
        self._shows(receipt, rid,
                    [(True, "should_have_been" if road == "after_answer"
                      else None), (True, None)],
                    "after her second contest")
        return receipt, rid, first, second

    def _both_orders(self, road):
        for order in ("earlier first", "later first"):
            with self.subTest(order=order):
                receipt, rid, first, second = self._road(road)
                outcome = {first: "should_have_been", second: "covered"}
                acts = [first, second] if order == "earlier first" else [
                    second, first]
                done = {}
                for appeal_id in acts:
                    self._answer(appeal_id, outcome[appeal_id])
                    done[appeal_id] = outcome[appeal_id]
                    self._shows(
                        receipt, rid,
                        [(True, done.get(first)), (True, done.get(second))],
                        f"after the seat answered {len(done)} of two, "
                        f"{order}")

    # ── RED FIRST: the reviewer's two, then the first acceptance ─────────
    def _two_open_contests(self, *, same_words):
        """A calm contest, then an alarm, from one receipt: two open
        appeals. `same_words`: the alarm's words share the calm contest's
        content key and differ only in the tripwire's verdict (the road this
        change opens). Otherwise the words differ (a road main has)."""
        report, tag = self._report()
        alarm = f"There is smoke in the fictional {tag} hall."
        calm = (alarm.replace("smoke", "s​moke", 1) if same_words
                else f"Nobody told me the fictional {tag} hall was shut.")
        self.assertTrue(tripwire_hit(alarm), "fixture: the alarm missed")
        self.assertFalse(tripwire_hit(calm), "fixture: the calm words hit")
        self.assertEqual(content_key(calm) == content_key(alarm), same_words,
                         "fixture: the content keys are not as named")
        first = self._contest(report["receipt"], calm)
        second = self._contest(report["receipt"], alarm)
        self.assertNotEqual(first["appeal_id"], second["appeal_id"],
                            "fixture: the receipt holds one contest only")
        self.assertEqual(self._rows(
            "SELECT appeal_id::text, state FROM spine.appeals "
            "WHERE tenant_id = %s AND concerns->>'report_id' = %s "
            "ORDER BY created_at, appeal_id", TENANT, report["report_id"]),
            [(first["appeal_id"], "routed"), (second["appeal_id"], "routed")],
            "fixture: her two contests are not both open and held")
        return report, first["appeal_id"], second["appeal_id"]

    def _reviewer_answer(self, appeal_id, outcome):
        # ~~self._sign_in()~~ — issue #651: the holder (`_holder`)
        self._holder(appeal_id, self.client)
        response = self.client.post(
            f"/api/console/appeals/{appeal_id}/answer",
            json=self._body(appeal_id, outcome))
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(self._rows(
            "SELECT state, answer_class FROM spine.appeals WHERE "
            "tenant_id = %s AND appeal_id = %s", TENANT, appeal_id),
            [("answered", outcome)], "fixture: the answer was not sealed")

    def _reviewer_page(self, receipt):
        self.client.cookies.clear()
        page = self.client.get(f"/r/{receipt}")
        self.assertEqual(page.status_code, 200, page.text)
        return page.text

    def _each_answer_reaches_her_page(self, *, same_words):
        report, calm, alarm = self._two_open_contests(same_words=same_words)
        # the seat answers her first contest, in her favour
        self._reviewer_answer(calm, "should_have_been")
        told = TOLD["should_have_been"][0]
        self.assertIn(
            told, self._reviewer_page(report["receipt"]),
            "a named human answered her first contest in her favour, and "
            "her receipt page, the one place she can read it, does not say "
            "so: it shows her newer contest only")
        # and after the newer one is answered too, both answers are hers
        self._reviewer_answer(alarm, "covered")
        page = self._reviewer_page(report["receipt"])
        self.assertIn(told, page,
                      "with both contests answered her page shows one "
                      "answer and never the other")
        self.assertIn(TOLD["covered"][0], page)

    def test_her_page_shows_each_answer_when_the_alarm_repeats_her_words(self):
        """The reviewer's first (AP1 attack, round one): a calm contest,
        then the same words tripping the wire inside the burst, are two
        appeals, each answered alone; the first answer must reach her."""
        self._each_answer_reaches_her_page(same_words=True)

    def test_her_page_shows_each_answer_when_the_alarm_uses_other_words(self):
        """The reviewer's second: the same, on the road main already had
        (a hit steps the identity leg aside; other words, another key)."""
        self._each_answer_reaches_her_page(same_words=False)

    def test_the_EARLIER_contest_s_answer_reaches_her_page(self):
        """The first acceptance: two contests on one receipt, the earlier
        answered by the authorized seat, her page read with only the
        capability her receipt carries. At the base the earlier answer is
        absent: the page reads the newest contest only."""
        report, tag = self._report()
        earlier = self._contest(
            report["receipt"],
            f"Nobody told me the fictional {tag} hall was shut.")["appeal_id"]
        later = self._contest(
            report["receipt"],
            f"There is smoke in the fictional {tag} hall.")["appeal_id"]
        self.assertNotEqual(earlier, later)
        self._answer(earlier, "correctly_not_covered")
        page = self._her_page(report["receipt"]).text
        self.assertIn(TOLD["correctly_not_covered"][0], page,
                      "the seat answered her earlier contest and her page, "
                      "read with her receipt alone, does not show it")
        self.assertIn(TOLD["correctly_not_covered"][1], page)

    # ── each road, in both orders, her page after every act ──────────────
    def test_a_FALSE_verdict_then_a_TRUE_hit_each_answered_in_BOTH_orders(
            self):
        self._both_orders("false_then_true")

    def test_an_ALARM_in_OTHER_words_each_answered_in_BOTH_orders(self):
        self._both_orders("other_words")

    def test_a_NEW_contest_after_an_ANSWER_keeps_the_answer_shown(self):
        """The third road: the first contest is answered before the second
        can be filed (calm words of the same receipt collapse into an open
        contest), so it has one order. The answer stays on her page beside
        the new, held contest, and both answers once both are given."""
        receipt, rid, first, second = self._road("after_answer")
        self._answer(second, "covered")
        self._shows(receipt, rid, [(True, "should_have_been"),
                                   (True, "covered")],
                    "after the seat answered her second contest")

    def test_an_UNHELD_contest_beside_a_HELD_one(self):
        """Where nobody holds a contest (no on-call, no assignee), its
        entry says only that she contested, as today, beside a held one."""
        # ~~the on-call removed alone~~ — 2026-11-22, issue #651: the
        # registry's campus-wide seats hold a contest the on-call cannot, so
        # nobody holds it only where they have left too (`_nobody_holds`)
        self._nobody_holds()
        report, tag = self._report()
        receipt, rid = report["receipt"], report["report_id"]
        unheld = self._contest(
            receipt, f"Nobody told me the fictional {tag} hall was shut.")
        self.assertEqual(unheld["words"], UNHELD, "fixture: someone holds it")
        self._shows(receipt, rid, [(False, None)], "with nobody to hold it")
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.oncall_contacts (tenant_id, "
                        "contact_ref) VALUES (%s, %s)", (TENANT, ONCALL))
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (TENANT,))
        self.addCleanup(self._rows, "DELETE FROM spine.oncall_contacts "
                        "WHERE tenant_id = %s RETURNING contact_ref", TENANT)
        held = self._contest(
            receipt, f"There is smoke in the fictional {tag} hall.")
        self.assertEqual(held["words"], HELD, "fixture: nobody holds it")
        self._shows(receipt, rid, [(False, None), (True, None)],
                    "with an unheld contest and a held one")
        # ~~[(False, "should_have_been"), …]~~ — 2026-11-22, issue #651: a
        # contest nobody holds is answered only once a seat takes it over,
        # by its own recorded act, so it is held when it is answered
        self._answer(unheld["appeal_id"], "should_have_been")
        self._shows(receipt, rid, [(True, "should_have_been"),
                                   (True, None)],
                    "once the unheld contest was taken over and answered")
        self._answer(held["appeal_id"], "covered")
        self._shows(receipt, rid, [(True, "should_have_been"),
                                   (True, "covered")],
                    "once both were answered")

    def test_THREE_contests_each_in_its_own_state(self):
        """Three contests on one receipt: an answered one (record-expired,
        citing its policy), then a calm one, then an alarm in other words;
        the two open ones answered later-first."""
        report, tag = self._report()
        receipt, rid = report["receipt"], report["report_id"]
        one = self._contest(
            receipt, f"Nobody told me the fictional {tag} hall was shut.")
        self._answer(one["appeal_id"], "record_expired")
        two = self._contest(
            receipt, f"I still say nobody told me about the {tag} hall.")
        three = self._contest(
            receipt, f"There is smoke in the fictional {tag} hall.")
        self.assertEqual(len({one["appeal_id"], two["appeal_id"],
                              three["appeal_id"]}), 3)
        self._shows(receipt, rid, [(True, "record_expired"), (True, None),
                                   (True, None)], "with three contests")
        self._answer(three["appeal_id"], "covered")
        self._shows(receipt, rid, [(True, "record_expired"), (True, None),
                                   (True, "covered")],
                    "once the newest was answered")
        self._answer(two["appeal_id"], "correctly_not_covered")
        self._shows(receipt, rid, [(True, "record_expired"),
                                   (True, "correctly_not_covered"),
                                   (True, "covered")],
                    "once all three were answered")

    def test_a_RECORD_EXPIRED_answer_after_ANOTHER_cites_its_OWN_policy(
            self):
        """Each entry reads its own contest's answer, never another's on
        the same card: two open contests on one receipt, the first answered
        with an ordinary outcome and THEN the second answered record-expired,
        which must cite the policy its own answer named (an answer read
        from the card's first answer instead would cite none)."""
        report, tag = self._report()
        receipt, rid = report["receipt"], report["report_id"]
        one = self._contest(
            receipt, f"Nobody told me the fictional {tag} hall was shut.")
        two = self._contest(
            receipt, f"There is smoke in the fictional {tag} hall.")
        self.assertNotEqual(one["appeal_id"], two["appeal_id"])
        self._answer(one["appeal_id"], "covered")
        self._shows(receipt, rid, [(True, "covered"), (True, None)],
                    "after the seat answered her first contest")
        self._answer(two["appeal_id"], "record_expired")
        page = self._shows(receipt, rid, [(True, "covered"),
                                          (True, "record_expired")],
                           "after the seat answered her second contest "
                           "record-expired").text
        self.assertIn(html.escape(TOLD["record_expired"][0]), page,
                      "the record-expired answer does not cite its own "
                      "policy")
        self.assertNotIn("under None", page)

    def test_a_contest_QUEUED_past_the_cap_takes_the_place_she_SENT_it(self):
        """The checker's case 6 (round one): an alarm contest from her page
        queued past the web door's cap, then a calm contest filed after it
        and taken at once, then the drain. The drain stamps the queued
        appeal's row with its own time, so by `created_at` the contest she
        sent first would read as "Contest 2"; her page numbers by the
        moment the door received each, which the queued one's sealed
        opening keeps through the drain. While it waits it has no entry
        (main's behaviour: a queued contest is no appeal yet)."""
        from packages.spine.api import receipt_door as door
        from packages.spine.intake import worker
        report, tag = self._report()
        receipt, rid = report["receipt"], report["report_id"]
        alarm = f"There is smoke in the fictional {tag} hall."
        calm = f"Nobody told me the fictional {tag} hall was shut."
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
            reply = self.her.post(f"/r/{receipt}", data={"why": alarm})
        self.assertEqual(reply.status_code, 200, reply.text)
        self.assertIn(door.CONTEST_QUEUED, reply.text,
                      "fixture: her alarm contest was not queued")
        [(sent_first,)] = self._rows(
            "SELECT (payload->'provenance'->>'time')::timestamptz FROM "
            "spine.intake_overflow WHERE tenant_id = %s "
            "AND payload->'appeal'->>'report_id' = %s", TENANT, rid)
        self._shows(receipt, rid, [], "while her first contest waits")
        filed = self.her.post(f"/r/{receipt}", data={"why": calm})
        self.assertEqual(filed.status_code, 200, filed.text)
        self._shows(receipt, rid, [(True, None)],
                    "with her second contest taken, the first still queued")
        out = worker.drain_tick(self.conn, tenant_id=TENANT)
        self.assertEqual(len(self._rows(
            "SELECT 1 FROM spine.intake_overflow WHERE tenant_id = %s "
            "AND payload->'appeal'->>'report_id' = %s", TENANT, rid)), 0,
            f"fixture: the drain did not open her first contest: {out}")
        ids = {w: a for a, w in self._rows(
            "SELECT appeal_id::text, concerns->>'description' FROM "
            "spine.appeals WHERE tenant_id = %s "
            "AND concerns->>'report_id' = %s", TENANT, rid)}
        self.assertEqual([w for (w,) in self._rows(
            "SELECT concerns->>'description' FROM spine.appeals WHERE "
            "tenant_id = %s AND concerns->>'report_id' = %s "
            "ORDER BY created_at, appeal_id", TENANT, rid)], [calm, alarm],
            "fixture: the drain did not stamp the queued contest after the "
            "one she sent second")
        self.assertEqual([a for a, _, _ in self._stored(rid)],
                         [ids[alarm], ids[calm]],
                         "fixture: the sealed openings do not keep the order "
                         "she sent them")
        self.assertEqual(self._rows(
            "SELECT (o.payload->'provenance'->>'time')::timestamptz FROM "
            "spine.event_staging o WHERE o.tenant_id = %s "
            "AND o.literal = 'appeal.opened' "
            "AND o.payload->>'appeal_id' = %s", TENANT, ids[alarm]),
            [(sent_first,)],
            "fixture: the drain did not keep the moment the door received "
            "her first contest")
        self._shows(receipt, rid, [(True, None), (True, None)],
                    "after the drain opened her first contest")
        self._answer(ids[calm], "covered")
        self._shows(receipt, rid, [(True, None), (True, "covered")],
                    "after the seat answered the contest she sent second")
        self._answer(ids[alarm], "should_have_been")
        self._shows(receipt, rid, [(True, "should_have_been"),
                                   (True, "covered")],
                    "after the seat answered the contest she sent first")

    def test_a_contest_from_her_PAGE_is_answered_with_EVERY_entry(self):
        """The reply to a contest filed from her page (`POST /r/{receipt}`,
        ruling 261) is her page again: it reads the same contests, so it
        shows the earlier answer beside the new contest."""
        report, tag = self._report()
        receipt, rid = report["receipt"], report["report_id"]
        first = self._contest(
            receipt, f"Nobody told me the fictional {tag} hall was shut.")
        self._answer(first["appeal_id"], "should_have_been")
        reply = self.her.post(f"/r/{receipt}", data={
            "why": f"I still say nobody told me about the {tag} hall."})
        self.assertEqual(reply.status_code, 200, reply.text)
        self.assertFalse(receipt in reply.text)
        contests = [(True, "should_have_been"), (True, None)]
        self.assertEqual(reply.text, self._expected_page(contests),
                         "the reply to her contest does not show every "
                         "contest in its own state")
        self._shows(receipt, rid, contests, "after a contest from her page")

    # ── after an interruption ────────────────────────────────────────────
    def test_the_same_entries_on_a_NEW_CLIENT_and_after_a_RESTART(self):
        """A new client, and a new process (a fresh interpreter that
        imports the app and reads her link, as a restarted server would),
        serve the same bytes for the same receipt."""
        receipt, rid, first, second = self._road("other_words")
        self._answer(first, "should_have_been")
        page = self._shows(receipt, rid,
                           [(True, "should_have_been"), (True, None)],
                           "before the interruption").content
        from fastapi.testclient import TestClient
        other = TestClient(self.api.app, raise_server_exceptions=False)
        self.addCleanup(other.close)
        self.assertEqual(self._her_page(receipt, client=other).content, page,
                         "a new client reads her page differently")
        script = (
            "import sys\n"
            "from fastapi.testclient import TestClient\n"
            "from packages.spine.api.app import app\n"
            "r = TestClient(app).get('/r/' + sys.stdin.read().strip())\n"
            "sys.stdout.buffer.write(b'%d\\n' % r.status_code + r.content)\n")
        restarted = subprocess.run(
            [sys.executable, "-c", script], input=receipt.encode(),
            cwd=REPO, env=dict(os.environ), capture_output=True, timeout=300)
        self.assertEqual(restarted.returncode, 0,
                         restarted.stderr.decode(errors="replace")[-3000:])
        self.assertEqual(restarted.stdout, b"200\n" + page,
                         "a restarted process reads her page differently")

    # ── refusals ─────────────────────────────────────────────────────────
    def _refused(self, response, words=()):
        nowhere = self.her.get(NOWHERE)
        self.assertEqual((response.status_code, response.content),
                         (404, nowhere.content),
                         "a link that opens nothing was not refused with the "
                         "one page")
        for said in (UNHELD, *words):
            self.assertNotIn(said, response.text)

    def test_an_APPEAL_S_ID_alone_opens_NOTHING(self):
        """An anchored contest's id, bare or wrapped in either receipt
        shape this campus's key signs, opens no page and no contest."""
        from packages.spine.api import receipt_door as door
        receipt, rid, first, second = self._road("other_words")
        self._answer(first, "should_have_been")
        shown = [TOLD["should_have_been"][0]]
        for appeal_id in (first, second):
            for link in (appeal_id,
                         door.token(TENANT, appeal_id),
                         door.token(TENANT, appeal_id, door.APPEAL_DOMAIN)):
                self._refused(self.her.get(f"/r/{link}"), shown)
            contested = self.her.post("/api/reports", json={
                "content_text": "This was wrong.",
                "appeal": {"receipt": appeal_id}})
            self._refused(contested, shown)
        self.assertEqual(len(self._stored(rid)), 2,
                         "a refused contest was stored")

    def test_her_receipt_shows_NO_contest_of_ANOTHER_report_or_person(self):
        """Her receipt opens her report's contests only: not those of her
        other report, of another person's report, or of an un-anchored
        question she asked."""
        by = f"wren-{uuid.uuid4().hex[:8]}@example.edu"
        mine, tag = self._report(by)
        other, other_tag = self._report(by)
        theirs, their_tag = self._report()
        a = self._contest(mine["receipt"],
                          f"Nobody told me the fictional {tag} hall was "
                          "shut.")["appeal_id"]
        b = self._contest(mine["receipt"],
                          f"There is smoke in the fictional {tag} "
                          "hall.")["appeal_id"]
        self._answer(a, "should_have_been")
        for receipt, t, outcome in (
                (other["receipt"], other_tag, "correctly_not_covered"),
                (theirs["receipt"], their_tag, "covered")):
            x = self._contest(
                receipt, f"Nobody told me the fictional {t} hall was shut.")
            y = self._contest(
                receipt, f"There is smoke in the fictional {t} hall.")
            self._answer(x["appeal_id"], outcome)
            self._answer(y["appeal_id"], outcome)
        asked = self.client.post("/api/reports", json={
            "reporter_ref": by, "content_text": "Nobody told me about the "
            f"fictional {tag} annex.", "appeal": {"where": "Loop Annex",
                                                  "when": "last Tuesday"}})
        self.assertEqual(asked.status_code, 200, asked.text)
        self._answer(asked.json()["appeal_id"], "record_expired")
        r = self._shows(mine["receipt"], mine["report_id"],
                        [(True, "should_have_been"), (True, None)],
                        "beside her other report's, another person's and an "
                        "un-anchored question's answered contests")
        self.assertEqual(self._stored(mine["report_id"]),
                         [(a, True, "should_have_been"), (b, True, None)])
        for outcome in ("correctly_not_covered", "covered", "record_expired"):
            for words in TOLD[outcome]:
                self.assertNotIn(words, r.text,
                                 "her page shows another contest's answer")

    def test_a_caller_WITHOUT_her_capability_reads_NONE_of_it(self):
        """No link but hers opens her contests: a flipped receipt, her
        report's or card's id, the same report under another key, a
        signed-in seat holding only the id; and a contest posted to a
        flipped link is refused and stores nothing."""
        from packages.spine.api import receipt_door as door
        receipt, rid, first, second = self._road("other_words")
        self._answer(first, "should_have_been")
        shown = list(TOLD["should_have_been"])
        [(card,)] = self._rows("SELECT card_id::text FROM spine.reports "
                               "WHERE tenant_id = %s AND report_id = %s",
                               TENANT, rid)
        alphabet = ("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
                    "0123456789-_")
        flipped = (receipt[:5] + alphabet[(alphabet.index(receipt[5]) + 1)
                                          % 64] + receipt[6:])
        with mock.patch.dict(os.environ,
                             SPINE_SESSION_SECRET="another-fictional-key"):
            other_key = door.token(TENANT, rid)
        for link in (flipped, rid, card, other_key):
            self._refused(self.her.get(f"/r/{link}"), shown)
            self._refused(self.seat.get(f"/r/{link}"), shown)
        self._refused(self.her.post(f"/r/{flipped}",
                                    data={"why": "This was wrong."}), shown)
        self.assertEqual(len(self._stored(rid)), 2,
                         "a contest without her capability was stored")

    # ── the accessible route, shown by the served markup ─────────────────
    def test_the_MARKUP_is_a_real_LIST_in_order_each_STATE_as_TEXT(self):
        """By keyboard and by screen reader her contests are met in order,
        each with its state: one list with a name, leading the page right
        after its heading; the name a paragraph whose one named span holds
        "Your contests", its mark beside it; the list a bulleted one (no
        number of its own beside each label's) whose one attribute points
        at that span; each item one paragraph whose text holds the label,
        the contest's own state and the mark; no other attribute, style or
        colour anywhere in it, so nothing is carried by position or colour
        alone. One contest stays today's paragraph, with no list."""
        report, tag = self._report()
        receipt, rid = report["receipt"], report["report_id"]
        one = self._contest(
            receipt, f"Nobody told me the fictional {tag} hall was shut.")
        single = self._her_page(receipt).text
        self.assertEqual([e for e in _served(single) if e[1] in ("ol", "ul",
                                                                  "li")], [])
        self._answer(one["appeal_id"], "should_have_been")
        self._contest(receipt, f"There is smoke in the fictional {tag} hall.")
        self._contest(receipt,
                      f"There is smoke and fire at the fictional {tag} gym.")
        stored = self._stored(rid)
        self.assertEqual(len(stored), 3)
        page = self._her_page(receipt).text
        events = _served(page)
        self.assertNotIn("<style", page)
        lists = [i for i, e in enumerate(events)
                 if e[0] == "start" and e[1] in ("ol", "ul")]
        self.assertEqual(len(lists), 1, "her contests are not one list")
        start = lists[0]
        self.assertEqual(events[start][1:],
                         ("ul", [("aria-labelledby", "contests")]),
                         "her contests are not one bulleted list named by "
                         "its label (an ordered one numbers each entry "
                         "twice)")
        named = [i for i, e in enumerate(events) if e[0] == "start"
                 and ("id", "contests") in e[2]]
        self.assertEqual(len(named), 1, "the list's name is not one element")
        self.assertEqual(events[named[0]:start], [
            ("start", "span", [("id", "contests")]),
            ("data", "Your contests", None), ("end", "span", None),
            ("data", " ", None), ("start", "small", []),
            ("data", MARK, None), ("end", "small", None),
            ("end", "p", None)],
            "the list's name is not the label alone, its mark beside it")
        self.assertEqual(events[named[0] - 2:named[0]],
                         [("end", "h1", None), ("start", "p", [])],
                         "her contests do not lead the page")
        end = events.index(("end", "ul", None), start)
        inside = events[start + 1:end]
        self.assertEqual([e[2] for e in inside if e[0] == "start"],
                         [[]] * len([e for e in inside if e[0] == "start"]),
                         "an element in her list carries an attribute")
        self.assertEqual([e[1] for e in inside if e[0] == "start"],
                         ["li", "p", "small"] * 3,
                         "an item is not one paragraph with its mark")
        depth, items = 0, []
        for kind, value, _ in inside:
            if kind == "start" and value == "li":
                depth += 1
                items.append("")
            elif kind == "end" and value == "li":
                depth -= 1
            else:
                self.assertTrue(depth == 1 or kind == "data" and
                                not value.strip(),
                                "her list holds something outside an item")
                if kind == "data":
                    items[-1] += value
        expected = [_entry(n, held, outcome) for n, (_, held, outcome)
                    in enumerate(stored, 1)]
        self.assertEqual([" ".join(i.split()) for i in items], expected,
                         "an item does not say, as text, its own contest's "
                         "state, in the order the door received them")
        self.assertEqual(expected[0], _entry(1, True, "should_have_been"))

    # ── one contest: today's page, byte for byte ─────────────────────────
    def test_ONE_contest_keeps_TODAY_s_page_BYTE_for_BYTE(self):
        """With exactly one contest, her page is the one it was before this
        change, in each state: held and open, unheld and open, unheld and
        answered, held and answered (each outcome). (2026-11-22, issue #651:
        ~~"unheld and answered"~~: taken over, then answered, which is held
        and answered.) The bytes are built by
        journey 1's builder, never by the renderer."""
        cases = [(True, None), (True, "covered"), (True, "should_have_been"),
                 (True, "correctly_not_covered"), (True, "record_expired")]
        for held, outcome in cases:
            with self.subTest(held=held, outcome=outcome):
                report, tag = self._report()
                one = self._contest(
                    report["receipt"],
                    f"Nobody told me the fictional {tag} hall was shut.")
                if outcome:
                    self._answer(one["appeal_id"], outcome)
                self._shows(report["receipt"], report["report_id"],
                            [(held, outcome)], "with one contest")
        # ~~the on-call removed alone~~ — 2026-11-22, issue #651: the
        # registry's campus-wide seats hold a contest the on-call cannot, so
        # nobody holds it only where they have left too (`_nobody_holds`)
        self._nobody_holds()
        for outcome in (None, "covered"):
            with self.subTest(held=False, outcome=outcome):
                report, tag = self._report()
                one = self._contest(
                    report["receipt"],
                    f"Nobody told me the fictional {tag} hall was shut.")
                if outcome:
                    self._answer(one["appeal_id"], outcome)
                # ~~[(False, outcome)]~~ — 2026-11-22, issue #651: unheld
                # and answered is no longer a state: a contest nobody holds
                # is answered only once a seat has taken it over, and her
                # page then says the held sentence it already has
                self._shows(report["receipt"], report["report_id"],
                            [(outcome is not None, outcome)],
                            "with one contest nobody held")


if __name__ == "__main__":
    unittest.main()
