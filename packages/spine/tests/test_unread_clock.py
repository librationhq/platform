"""A MEMBER-DOOR REPORT NOBODY HAS OPENED PAGES THE ON-CALL (issue #892,
slice one: the unread-report clock).

THE PROMISE, NO WIDER THAN IT IS: within 15 minutes plus one beat of her
arrival, a member-door report that no signed-in seat has opened yields one
page to the on-call contact in force, at any hour, where a contact exists
and no send freeze stands. After a seat opens it, only the existing
240-minute waiting clock runs, and it pages after hours only.

Every witness drives the public entries: her report through her door
(`POST /api/reports`, `POST /webhooks/sms/inbound`), the worker's beat
(`worker.beat`, its clock passed in), the on-call's receiving side (the fake
wire's sent texts, as the pager would carry them) and the console's routes
as a signed-in seat (`/api/console/...`). The failure each witness names is
in the unit's FAILURE-MODES list (F-numbers below).

THE CLOCK RUNS ON THE DATABASE'S CLOCK, BY CONSTRUCTION, never by sleeping:
her arrival is LEAST(provenance.time, received_at) and a page's re-due is
measured from the newest of its row's `sent_at` and its texts' delivery
attempts (`created_at`), so a witness stands in elapsed time by moving those
stamps earlier through the test's owner connection (`test_appeal_clock.py`'s
precedent, #634). Nothing here waits on a wall
clock; the beat's own clock (`now`, `send_clock`) is passed in.

Every identity, campus, seat and number here is fictional.
"""
import json
import os
import pathlib
import sys
import threading
import time
import unittest
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify.freeze import send_frozen, set_freeze  # noqa: E402
from packages.spine.notify.provider import SendRefused  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT                      # Meridian Ridge (0001 seed), fictional
SEAT, OTHER_SEAT, PW = "dean-rivera", "ops-lead", "meridian-sandbox"
ONCALL, ONCALL_EP = "oncall-unread-primary", "+12015550149"
#: The founder's number (#563, 15 min, any hour) and the re-page window, the
#: page lane's own ack clock (0120's `oncall_page_ack`, 30).
M, R = 15, 30
#: The beat's clock, passed in. The organ under test reads the database's
#: clock (#634's precedent); this instant only feeds the seams that take one.
BEAT_AT = datetime(2026, 11, 20, 9, 0, tzinfo=timezone.utc)
BUSINESS = "business_hours"


class FakeWire:
    """The pager's receiving side: `notify/sms.py`'s Protocol, recording every
    text it is handed, as the on-call's phone would receive it."""

    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append((endpoint, body))
        return f"SM-{client_ref[:8]}"


class RefusingWire(FakeWire):
    """A wire that refuses every text it is handed (`SendRefused`: the
    provider said no before accepting). Nothing reaches the on-call."""

    def send(self, *, endpoint, body, client_ref):
        raise SendRefused("refused (a stand-in)")


class _Campus(unittest.TestCase):
    """One fictional campus per class, its own database (each subclass's
    `setUpClass` builds one: the suite-integrity law)."""

    roster = True

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        if cls.roster:
            cls._sign_in(SEAT)
            r = cls.client.put("/api/console/oncall/roster",
                               json={"primary_ref": ONCALL,
                                     "primary_endpoint": ONCALL_EP})
            assert r.status_code == 200, r.text
            cls.client.cookies.clear()

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        self.wire = FakeWire()
        self.client.cookies.clear()

    # ── the doors ──────────────────────────────────────────────────────
    @classmethod
    def _sign_in(cls, handle=SEAT):
        cls.client.cookies.clear()
        r = cls.client.post("/api/console/session/login",
                            json={"handle": handle, "password": PW})
        assert r.status_code == 200, r.text

    _n = 0

    @classmethod
    def _fresh(cls, text):
        """A distinct body each time: the door's burst throttle queues a
        third identical body inside a minute (`damper.py`), which is not the
        path these witnesses are about."""
        cls._n += 1
        return f"{text} (#{cls._n})"

    def web(self, text=None, who="member@example.edu"):
        text = text or self._fresh("He is hitting me")
        r = self.client.post("/api/reports",
                             json={"reporter_ref": who, "content_text": text})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "admitted", r.text)
        return r.json()["card_id"]

    def sms(self, text=None, number="+12015550121"):
        text = text or self._fresh("He is hitting me")
        r = self.client.post("/webhooks/sms/inbound",
                             json={"from_number": number, "body": text})
        self.assertEqual(r.status_code, 200, r.text)
        rows = self._q("SELECT card_id::text FROM spine.reports WHERE "
                       "tenant_id = %s AND reporter_ref = %s AND "
                       "content_text = %s ORDER BY received_at DESC",
                       T1, number, text)
        self.assertTrue(rows, "her text left no report")
        return rows[0][0]

    # ── the clock, stood in ────────────────────────────────────────────
    def _q(self, sql, *args):
        with self.conn.cursor() as cur:
            cur.execute(sql, args)
            return cur.fetchall() if cur.description else []

    def age(self, card_id, minutes):
        """Her arrival moved `minutes` earlier: both of the stamps the
        clock's LEAST reads, so neither can hold her back."""
        self._q("UPDATE spine.reports SET received_at = received_at - "
                "make_interval(mins => %s), provenance = jsonb_set("
                "provenance, '{time}', to_jsonb(((provenance->>'time')::"
                "timestamptz - make_interval(mins => %s))::text)) "
                "WHERE tenant_id = %s AND card_id = %s",
                minutes, minutes, T1, card_id)

    def age_unread_pages(self, minutes):
        """Every unread page, and every text tried for it, `minutes`
        earlier: the page row's stamps and its delivery attempts' own."""
        self._q("UPDATE spine.pages SET sent_at = sent_at - make_interval("
                "mins => %s), ack_deadline = ack_deadline - make_interval("
                "mins => %s) WHERE tenant_id = %s AND subject_kind = "
                "'unread_reports'", minutes, minutes, T1)
        self._q("UPDATE spine.page_delivery_attempts a SET created_at = "
                "a.created_at - make_interval(mins => %s), observed_at = "
                "a.observed_at - make_interval(mins => %s) FROM spine.pages p "
                "WHERE a.tenant_id = %s AND p.tenant_id = a.tenant_id AND "
                "p.page_id = a.page_id AND p.subject_kind = 'unread_reports'",
                minutes, minutes, T1)

    def age_queued(self, minutes, content=None):
        """A queued report (still in the door's overflow) `minutes` earlier:
        both of the stamps the queue's count reads; every queued row when
        `content` is None."""
        self._q("UPDATE spine.intake_overflow SET enqueued_at = enqueued_at - "
                "make_interval(mins => %s), payload = jsonb_set(payload, "
                "'{provenance,time}', to_jsonb(((payload->'provenance'->>"
                "'time')::timestamptz - make_interval(mins => %s))::text)) "
                "WHERE tenant_id = %s AND drained_at IS NULL AND "
                "(%s::text IS NULL OR payload->>'content_text' = %s)",
                minutes, minutes, T1, content, content)

    def open_card(self, card_id):
        """A signed-in seat opens her card (the explicit act)."""
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{card_id}/open", json={})
        self.assertEqual(r.status_code, 200, r.text)
        self.client.cookies.clear()

    def batch_of(self, page):
        """The cards the page's batch names (`unread_pages()` row)."""
        return self.batch_cards(page[1])

    def second_connection(self, cursor_factory=None):
        """Another worker's connection to this class's database (the class
        built it in `setUpClass`), its campus set as the worker's is."""
        c = psycopg.connect(db_util.DSN, autocommit=True,
                            **({"cursor_factory": cursor_factory}
                               if cursor_factory else {}))
        with c.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        return c

    def beat(self, window=BUSINESS, conn=None, wire="the pager"):
        return worker.beat(conn or self.conn, tenant_id=T1,
                           adapter=self.wire if wire == "the pager" else wire,
                           window_at=(None if window is None
                                      else (lambda _now: window)),
                           now=BEAT_AT, send_clock=BEAT_AT)

    # ── the receiving side ─────────────────────────────────────────────
    def unread_pages(self):
        return self._q("SELECT page_id::text, subject_id::text, acked_at "
                       "FROM spine.pages WHERE tenant_id = %s AND "
                       "subject_kind = 'unread_reports' ORDER BY sent_at",
                       T1)

    def batch_cards(self, batch_id):
        rows = self._q("SELECT card_ids FROM spine.unread_batches WHERE "
                       "tenant_id = %s AND batch_id = %s", T1, batch_id)
        return {str(c) for c in rows[0][0]} if rows else set()

    def paged_cards(self):
        out = set()
        for _page, batch, _acked in self.unread_pages():
            out |= self.batch_cards(batch)
        return out

    def unread_texts(self):
        """The texts the on-call received for unread reports (the emergency
        handoff's texts ride the same wire and are told apart by words)."""
        return [b for _ep, b in self.wire.sent if "member report" in b]

    def staged(self, card_id, literal):
        return self._q("SELECT payload FROM spine.event_staging WHERE "
                       "tenant_id = %s AND card_id = %s AND literal = %s",
                       T1, card_id, literal)


# ── F9 · paged at M, at any hour, and not before ──────────────────────────
class PagedAtMAtAnyHour(_Campus):
    def test_F9_paged_at_M_at_any_hour_and_not_before(self):
        """PROPERTY: a member-door report nobody opened is paged once M has
        passed since her arrival, in business hours too, and not before."""
        web, text = self.web(), self.sms()
        for c in (web, text):
            self.age(c, M - 1)
        self.beat(BUSINESS)
        self.assertEqual(self.unread_pages(), [],
                         "a page before M: the clock ran early")
        for c in (web, text):
            self.age(c, 2)
        out = self.beat(BUSINESS)
        pages = self.unread_pages()
        self.assertEqual(len(pages), 1, f"one page at M, at any hour: {out}")
        self.assertEqual(self.paged_cards(), {web, text})
        texts = self.unread_texts()
        self.assertEqual(len(texts), 1, f"one text on the wire: {self.wire.sent}")
        self.assertIn("2 member report(s)", texts[0])
        self.assertNotIn("hitting", texts[0].lower(),
                         "her words left the console in a text")
        self.assertEqual(self.wire.sent[-1][0], ONCALL_EP)


class PagedWithNoWindowSeam(_Campus):
    def test_F9b_paged_with_no_window_seam(self):
        """PROPERTY: the organ runs whether or not the campus window is
        configured (the page organ is skipped whole without one)."""
        card = self.web()
        self.age(card, M + 1)
        self.beat(None)
        self.assertEqual(self.paged_cards(), {card})
        self.assertEqual(len(self.unread_texts()), 1)


# ── F12 · an unacknowledged page is paged again at R ──────────────────────
class RepagedAtR(_Campus):
    def test_F12_an_unacknowledged_page_is_paged_again_at_R(self):
        """PROPERTY: a page nobody acknowledges never silences its cards: at
        R after it was sent, the still-unopened card is paged again."""
        card = self.web()
        self.age(card, M + 1)
        self.beat(BUSINESS)
        self.assertEqual(len(self.unread_pages()), 1)
        self.beat(BUSINESS)
        self.assertEqual(len(self.unread_pages()), 1,
                         "a second page inside R")
        self.age_unread_pages(R + 1)
        self.beat(BUSINESS)
        pages = self.unread_pages()
        self.assertEqual(len(pages), 2, "no re-page at R: the batch went silent")
        self.assertIn(card, self.batch_cards(pages[-1][1]))
        self.assertEqual(len(self.unread_texts()), 2)


class RepagedAtRWithNoWindowSeam(_Campus):
    def test_F12b_also_with_no_window_seam(self):
        """PROPERTY: the re-page does not depend on the page lane's stale
        arm, which a campus with no window seam never runs."""
        card = self.web()
        self.age(card, M + 1)
        self.beat(None)
        self.age_unread_pages(R + 1)
        self.beat(None)
        self.assertEqual(len(self.unread_pages()), 2)
        self.assertEqual(len(self.unread_texts()), 2)


# ── F13 · the same reports wait R; each newly due report gets its own beat ──
class OneTextPerBeat(_Campus):
    def test_F13_the_same_reports_wait_R_and_each_newly_due_report_gets_its_own_beat(self):
        """PROPERTY (the founder's rule, 24 November: one page per beat that
        names the count; at night every unopened report pages once): a
        report no sent text has named is texted at the beat it falls due,
        whatever text stands; a report a text has named is texted again
        only once R has passed since the newest text that named it, never
        every beat; a beat where both happen sends ONE text that names both
        groups, its count being every report it names."""
        first = self.web(who="first@example.edu")
        self.age(first, M + 1)
        self.beat(BUSINESS)
        self.beat(BUSINESS)
        self.assertEqual(len(self.unread_texts()), 1,
                         "the same report texted again inside R")
        self.age_unread_pages(R - 20)
        second = self.web(who="second@example.edu")
        self.age(second, M + 1)
        self.beat(BUSINESS)
        pages = self.unread_pages()
        texts = self.unread_texts()
        self.assertEqual(len(texts), 2,
                         "a newly due report waited behind a standing text")
        self.assertIn("1 member report(s)", texts[1])
        self.assertEqual([self.batch_of(p) for p in pages],
                         [{first}, {second}],
                         "a text named a report it was not sent for")
        self.beat(BUSINESS)
        self.assertEqual(len(self.unread_texts()), 2,
                         "the same reports texted again at the next beat")
        # R has passed since the first text, not since the second: the
        # first report is paged again in the very beat a third falls due
        self.age_unread_pages(21)
        third = self.web(who="third@example.edu")
        self.age(third, M + 1)
        self.beat(BUSINESS)
        pages = self.unread_pages()
        texts = self.unread_texts()
        self.assertEqual(len(texts), 3, "one text for the beat, not two")
        self.assertEqual(self.batch_of(pages[-1]), {first, third})
        self.assertIn("2 member report(s)", texts[2],
                      "the beat's text must count every report it names")
        self.beat(BUSINESS)
        self.assertEqual(len(self.unread_texts()), 3)
        # and the second report's own R, from its own text
        self.age_unread_pages(10)
        self.beat(BUSINESS)
        pages = self.unread_pages()
        self.assertEqual(len(self.unread_texts()), 4)
        self.assertEqual(self.batch_of(pages[-1]), {second})


# ── F27 · the night case: a report due after a text gets its own text ─────
class TheNightCase(_Campus):
    def test_F27_a_report_due_after_a_text_gets_its_own_text_at_its_own_beat(self):
        """PROPERTY: at 02:00 the on-call is texted for a routine report and
        opens it at 02:03; a report in danger words that falls due at 02:04
        is texted at 02:04, in a text of its own that names it, never folded
        into the 02:00 text to wait for its re-page at 02:30."""
        routine = self.web("The hallway light is out", who="routine@example.edu")
        self.age(routine, M + 1)
        self.beat(BUSINESS)
        self.assertEqual(len(self.unread_texts()), 1)
        self.age_unread_pages(3)
        self.open_card(routine)
        self.age_unread_pages(1)
        danger = self.sms(self._fresh("He hit me last night and he is outside now"),
                          number="+12015550133")
        self.age(danger, M + 1)
        self.beat(BUSINESS)
        texts = self.unread_texts()
        self.assertEqual(len(texts), 2,
                         "the 02:04 report waited behind the 02:00 text")
        self.assertIn("1 member report(s)", texts[0])
        self.assertIn("1 member report(s)", texts[1])
        pages = self.unread_pages()
        self.assertEqual([self.batch_of(p) for p in pages],
                         [{routine}, {danger}],
                         "each text must name its own report")
        self.assertIn(pages[1][0], texts[1], "the second text names another page")


# ── F17b · two workers after a text: one new text ─────────────────────────
class TwoWorkersAfterAText(_Campus):
    def test_F17b_two_workers_after_a_text_one_new_text(self):
        """PROPERTY: with a text standing, a report that falls due while two
        workers beat at once is texted once: one new batch, one new text,
        one seal."""
        first = self.web(who="first@example.edu")
        self.age(first, M + 1)
        self.beat(BUSINESS)
        second = self.web(who="second@example.edu")
        self.age(second, M + 1)
        conns = [self.second_connection() for _ in range(2)]
        errors = []

        def run(c):
            try:
                self.beat(BUSINESS, conn=c)
            except Exception as exc:  # noqa: BLE001 — reported below
                errors.append(repr(exc))
        threads = [threading.Thread(target=run, args=(c,)) for c in conns]
        for th in threads:
            th.start()
        for th in threads:
            th.join(120)
        for c in conns:
            c.close()
        self.assertEqual(errors, [])
        pages = self.unread_pages()
        self.assertEqual([self.batch_of(p) for p in pages],
                         [{first}, {second}])
        self.assertEqual(len(self.unread_texts()), 2)
        self.assertEqual(len(self.staged(second, "report.stale_escalated")), 1)


# ── F28 · a page no delivery has tried takes in the next due report ───────
class APageNotYetTried(_Campus):
    def test_F28_a_page_no_delivery_tried_takes_in_the_next_report_and_one_text_names_both(self):
        """PROPERTY: a page whose text no delivery has tried (here: the beat
        ran with no SMS seam, the same state a beat that died between the
        page and its delivery leaves) has named nobody yet: the next report
        that falls due joins it, and the first beat that can send sends ONE
        text naming both."""
        first = self.web(who="first@example.edu")
        self.age(first, M + 1)
        self.beat(BUSINESS, wire=None)
        self.assertEqual(len(self.unread_pages()), 1)
        self.assertEqual(self.unread_texts(), [])
        second = self.web(who="second@example.edu")
        self.age(second, M + 1)
        self.beat(BUSINESS)
        pages = self.unread_pages()
        self.assertEqual([self.batch_of(p) for p in pages], [{first, second}])
        texts = self.unread_texts()
        self.assertEqual(len(texts), 1, "two texts where one could name both")
        self.assertIn("2 member report(s)", texts[0])


# ── F29 · a text the wire refused takes in nothing ────────────────────────
class ARefusedText(_Campus):
    def test_F29_a_refused_text_takes_in_nothing_and_its_reports_are_paged_again_at_R(self):
        """PROPERTY: a refusal is never re-sent, so a refused page must not
        take in the next report (it would never be texted): that report is
        texted at its own beat, and the refused page's report is paged
        again R after the refusal."""
        refused = self.web(who="refused@example.edu")
        self.age(refused, M + 1)
        self.beat(BUSINESS, wire=RefusingWire())
        self.assertEqual(self._q(
            "SELECT a.state FROM spine.page_delivery_attempts a JOIN "
            "spine.pages p ON p.tenant_id = a.tenant_id AND p.page_id = "
            "a.page_id WHERE a.tenant_id = %s AND p.subject_kind = "
            "'unread_reports'", T1), [("refused",)])
        later = self.web(who="later@example.edu")
        self.age(later, M + 1)
        self.beat(BUSINESS)
        texts = self.unread_texts()
        self.assertEqual(len(texts), 1,
                         "the next report was folded into a refused page")
        pages = self.unread_pages()
        self.assertEqual(self.batch_of(pages[-1]), {later})
        self.beat(BUSINESS)
        self.assertEqual(len(self.unread_texts()), 1)
        self.age_unread_pages(R + 1)
        self.beat(BUSINESS)
        texts = self.unread_texts()
        self.assertEqual(len(texts), 2, "the refused report went silent")
        self.assertEqual(self.batch_of(self.unread_pages()[-1]),
                         {refused, later})


# ── F30 · a held page takes reports in; after the lift one text, then R ───
class _HeldPage(_Campus):
    """A send freeze holds the unread page (no test of its own: each
    subclass is its own campus, with or without a window seam)."""

    window = None

    def _freeze(self, frozen):
        with self.conn.cursor() as cur:
            _platform, campus = send_frozen(cur, T1)
        if campus != frozen:
            set_freeze(self.conn, actor_ref=SEAT, reason="unread witness",
                       frozen=frozen, tenant_id=T1)

    def held_then_lifted(self):
        """A freeze stands; one report falls due, the hold outlasts R, a
        second falls due; then the freeze lifts. Returns the two cards."""
        self.addCleanup(self._freeze, False)
        self._freeze(True)
        first = self.web(who="first@example.edu")
        self.age(first, M + 1)
        self.beat(self.window)
        self.assertEqual(len(self.unread_pages()), 1)
        self.age_unread_pages(R + 5)  # the hold outlasts R
        second = self.web(who="second@example.edu")
        self.age(second, M + 1)
        self.beat(self.window)
        pages = self.unread_pages()
        self.assertEqual([self.batch_of(p) for p in pages], [{first, second}],
                         "a held page stopped taking in reports")
        self.assertEqual(self.unread_texts(), [])
        self._freeze(False)
        self.beat(self.window)
        texts = self.unread_texts()
        self.assertEqual(len(texts), 1, "not one text at the lift")
        self.assertIn("2 member report(s)", texts[0])
        return first, second


class AHeldPage(_HeldPage):
    window = None

    def test_F30_a_held_page_takes_in_reports_and_after_the_lift_one_text_names_all_and_waits_R(self):
        """PROPERTY (no window seam, so the page lane never marks the held
        page stale): while a send freeze holds a page, reports falling due
        join it; at the lift that page's one text names them all; and the
        re-page waits R from that text, not from the page row, however
        long the hold."""
        first, second = self.held_then_lifted()
        self.assertEqual(len(self.unread_pages()), 1,
                         "the held page itself was not the one texted")
        self.beat(self.window)
        self.assertEqual(len(self.unread_texts()), 1,
                         "re-paged a beat after the text: R ran from the page row")
        self.age_unread_pages(R + 1)
        self.beat(self.window)
        self.assertEqual(len(self.unread_texts()), 2)
        self.assertEqual(self.batch_of(self.unread_pages()[-1]), {first, second})


class AHeldPageGoneStale(_HeldPage):
    window = BUSINESS

    def test_F30b_a_held_page_gone_stale_takes_in_nothing_and_a_fresh_page_names_all(self):
        """PROPERTY (a window seam, so the page lane marks the held page stale
        at its ack clock and moves it to the backup or the manual path,
        where the delivery never tries the primary): that page takes in
        nothing more, and at the lift a fresh page's ONE text names every
        report it held; the next beat sends nothing."""
        first, second = self.held_then_lifted()
        pages = self.unread_pages()
        self.assertEqual(len(pages), 2)
        self.assertEqual(self.batch_of(pages[-1]), {first, second})
        self.beat(self.window)
        self.assertEqual(len(self.unread_texts()), 1)


# ── F11 · forty reports, one text ─────────────────────────────────────────
class FortyIsOneText(_Campus):
    def test_F11_forty_due_cards_are_one_text(self):
        """PROPERTY: every card due in one beat rides one page and one text
        (the door's cap admits 20 a minute per door, so 20 + 20)."""
        cards = [self.web(f"report {i}", who=f"m{i}@example.edu")
                 for i in range(20)]
        cards += [self.sms(f"text {i}", number=f"+1{2015550150 + i}")
                  for i in range(20)]
        for c in cards:
            self.age(c, M + 1)
        self.beat(BUSINESS)
        self.assertEqual(len(self.unread_pages()), 1)
        self.assertEqual(self.paged_cards(), set(cards))
        texts = self.unread_texts()
        self.assertEqual(len(texts), 1, "forty reports became many texts")
        self.assertIn("40 member report(s)", texts[0])


# ── F4 · reads and acknowledgments open nothing ───────────────────────────
class ReadsOpenNothing(_Campus):
    def test_F4_reads_and_acknowledgments_open_nothing(self):
        """PROPERTY: only the explicit open act records an open. The console's
        reads (dispatch, the words read, the queue) and acknowledging the page
        leave her card unread, and the page still comes again at R."""
        card = self.web()
        self.age(card, M + 1)
        self._sign_in()
        for path in ("/api/console/dispatch", f"/api/console/cards/{card}/report",
                     "/api/console/queue"):
            r = self.client.get(path)
            self.assertEqual(r.status_code, 200, f"{path}: {r.text}")
        self.beat(BUSINESS)
        pages = self.unread_pages()
        self.assertEqual(len(pages), 1, "a read stopped the clock")
        # the lane while the page stands: it lists her card, and reading it
        # (as the console does on mount and after every act) opens nothing
        for _ in range(2):
            lane = self.client.get("/api/console/dispatch")
            self.assertEqual(lane.status_code, 200, lane.text)
            listed = [c["card_id"] for u in lane.json()["unread"]
                      for c in u["cards"]]
            self.assertEqual(listed, [card])
        r = self.client.post(f"/api/console/pages/{pages[0][0]}/acknowledge",
                             json={})
        self.assertEqual(r.status_code, 200, r.text)
        r = self.client.get("/api/console/dispatch")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self.staged(card, "card.opened"), [],
                         "a read or an acknowledgment recorded an open")
        self.age_unread_pages(R + 1)
        self.beat(BUSINESS)
        self.assertEqual(len(self.unread_pages()), 2,
                         "an acknowledged page silenced the unopened card")


# ── F5 · only a look is an open; the open act itself ──────────────────────
class SeatActsOpen(_Campus):
    def test_F5_only_an_act_made_where_her_words_are_shown_is_an_open(self):
        """PROPERTY (round two, decision 1): a seat's act counts as an open
        only if the screen or route it is made from shows her words. The
        dispatcher's assignment is made from the dispatch lane's form, a
        pasted card id beside no words: the clock keeps running. The
        explicit open is the seat's click on one card, which serves her
        words at once: it stops the clock, sealed in the seat's name."""
        assigned, opened, untouched = (self.web(who=f"{n}@example.edu")
                                       for n in ("a", "b", "c"))
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{assigned}/assign",
                             json={"assignee_ref": OTHER_SEAT,
                                   "ack_minutes": 60})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertNotIn("hitting", r.text.lower(),
                         "the assignment's answer carries her words")
        r = self.client.post(f"/api/console/cards/{opened}/open", json={})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["opened_by"], SEAT)
        words = self.client.get(f"/api/console/cards/{opened}/report")
        self.assertEqual(words.status_code, 200, words.text)
        self.assertTrue(words.json()["words"].startswith("He is hitting me"),
                        "the look's route does not serve her words")
        sealed = self.staged(opened, "card.opened")
        self.assertEqual(len(sealed), 1)
        self.assertEqual(sealed[0][0]["_actor"], {"type": "human", "ref": SEAT})
        again = self.client.post(f"/api/console/cards/{opened}/open", json={})
        self.assertEqual(again.status_code, 200, again.text)
        self.assertEqual(len(self.staged(opened, "card.opened")), 1,
                         "a second open sealed a second fact")
        for c in (assigned, opened, untouched):
            self.age(c, M + 1)
        self.beat(BUSINESS)
        self.assertEqual(self.paged_cards(), {assigned, untouched},
                         "an act made beside no words stopped the clock, or "
                         "the explicit open did not")

    def test_F5b_every_seat_act_of_the_ledger_is_classified_once_and_only_looks_open(self):
        """PROPERTY (the census): every seat act the ledger knows (its seat
        set and the split literal's seat shape) is classified in ONE place,
        `unread.SEAT_ACTS`, as a look or not, with the route it is sealed
        from; a literal the table does not hold fails here, so whoever adds
        a seat act decides. Only the table's looks count as opens at run
        time, so an act nobody classified keeps the clock running. A look
        names the read that serves her words (`GET /api/console/cards/{id}/
        report`, the shielded words read), and her own acts are never one."""
        from packages.spine import unread
        from packages.spine.console import ledger
        seat = set(ledger.SEAT_ACT_LITERALS) | set(ledger.SPLIT_ACT_LITERALS)
        self.assertEqual(set(unread.SEAT_ACTS) - seat, set(),
                         "the table classifies a literal the ledger does not "
                         "know as a seat's")
        self.assertEqual(seat - set(unread.SEAT_ACTS), set(),
                         "a seat act of the ledger nobody has classified")
        for literal, (look, why) in unread.SEAT_ACTS.items():
            self.assertIsInstance(look, bool, literal)
            self.assertIn("/api/console/", why,
                          f"{literal}: its reason names no route")
            if look:
                self.assertIn("answers with that card's words", why,
                              f"{literal} is classed a look but its reason "
                              "does not say its answer carries her words")
            self.assertNotIn("no screen", why.lower(),
                             f"{literal}: the queue shows her words on the "
                             "same page as every act; say what the act's "
                             "own answer carries instead")
        self.assertEqual(unread.LOOK_LITERALS, frozenset(
            l for l, (look, _why) in unread.SEAT_ACTS.items() if look))
        self.assertTrue(ledger.MEMBER_ACT_LITERALS.isdisjoint(
            unread.LOOK_LITERALS))
        self.assertIn("card.opened", unread.LOOK_LITERALS)


# ── F31 · the lane says, card by card, what the clock's own predicate says ─
class TheLaneCountsAtShowing(_Campus):
    def test_F31_the_lane_marks_each_card_by_the_clocks_own_predicate_when_read(self):
        """PROPERTY (decision 2): D2 is served for a card only while nobody
        has opened it, read at the moment the lane is read; an opened card
        is marked opened with no D2; a card that has reached a terminal is
        listed with its own state word (its base, in the machine voice) and
        no D2, so the on-call sees what became of each report the page named
        (its words are no longer served, and it no longer waits)."""
        a, b, c = (self.web(who=f"{n}@example.edu") for n in ("a", "b", "c"))
        for card in (a, b, c):
            self.age(card, M + 1)
        self.beat(BUSINESS)
        self.assertEqual(self.paged_cards(), {a, b, c})
        self.open_card(a)
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{c}/not-campus",
                             json={"reason": "a fictional campus test"})
        self.assertEqual(r.status_code, 200, r.text)
        lane = self.client.get("/api/console/dispatch")
        self.assertEqual(lane.status_code, 200, lane.text)
        rows = {x["card_id"]: x for u in lane.json()["unread"]
                for x in u["cards"]}
        self.assertEqual(set(rows), {a, b, c},
                         "a report the page named is missing from its list")
        self.assertEqual((rows[c]["closed"], rows[c]["reason"]),
                         ("closed_not_campus", ""),
                         "a closed report is not shown as closed")
        self.assertEqual((rows[a]["opened"], rows[a]["reason"],
                          rows[a]["closed"]), (True, "", None))
        self.assertIsNone(rows[b]["closed"])
        self.assertFalse(rows[b]["opened"])
        self.assertRegex(rows[b]["reason"],
                         r"^Nobody has opened this report for \d+ minutes\.$")


# ── F32 / F33 · a held text counts what still waits when it goes ─────────
class _HeldAndOpened(_Campus):
    """A send freeze holds the unread page while a seat opens reports."""

    def _freeze(self, frozen):
        with self.conn.cursor() as cur:
            _platform, campus = send_frozen(cur, T1)
        if campus != frozen:
            set_freeze(self.conn, actor_ref=SEAT, reason="unread witness",
                       frozen=frozen, tenant_id=T1)


class AHeldTextCountsAtSending(_HeldAndOpened):
    def test_F32_a_held_text_counts_only_what_is_still_unopened_when_it_goes(self):
        """PROPERTY (decision 2): the text's count is read when the text is
        sent, never frozen when its batch formed: two reports are held by a
        freeze, a seat opens one, and the text at the lift names one."""
        self.addCleanup(self._freeze, False)
        self._freeze(True)
        first, second = (self.web(who=f"{n}@example.edu") for n in ("f", "s"))
        for card in (first, second):
            self.age(card, M + 1)
        self.beat(None)
        self.assertEqual(self.paged_cards(), {first, second})
        self.assertEqual(self.unread_texts(), [])
        self.open_card(first)
        self._freeze(False)
        self.beat(None)
        texts = self.unread_texts()
        self.assertEqual(len(texts), 1, "no text at the lift")
        self.assertIn("1 member report(s) waited", texts[0],
                      "the text counted a report a seat opened while it was "
                      "held")


class AZeroTextIsNotSent(_HeldAndOpened):
    def test_F33_a_text_whose_count_is_zero_is_not_sent_and_its_page_ends(self):
        """PROPERTY (round three, decision 3): a text whose true count is zero
        is not sent and writes no try, and its page ENDS: nothing says it is
        owed (the lane does not list it). It takes in nothing more, so the
        next report that falls due gets a page of its own and ONE text that
        names only that report, with its own ack clock."""
        self.addCleanup(self._freeze, False)
        self._freeze(True)
        first = self.web(who="first@example.edu")
        self.age(first, M + 1)
        self.beat(None)
        pages = self.unread_pages()
        self.assertEqual(len(pages), 1)
        self.open_card(first)
        self._freeze(False)
        out = self.beat(None)
        self.assertEqual(self.unread_texts(), [],
                         f"a text was sent about nothing that waits: {out}")
        self.assertEqual(self._q(
            "SELECT count(*) FROM spine.page_delivery_attempts WHERE "
            "tenant_id = %s AND page_id = %s", T1, pages[0][0]), [(0,)],
                         "the text that was not sent was recorded as a try")
        self.assertEqual(self._q(
            "SELECT ended_at IS NOT NULL FROM spine.unread_batches WHERE "
            "tenant_id = %s AND batch_id = %s", T1, pages[0][1]), [(True,)],
                         "the page nothing waits on did not end")
        self._sign_in()
        lane = self.client.get("/api/console/dispatch").json()
        self.assertNotIn(pages[0][0], [p["page_id"] for p in lane["pages"]],
                         "the lane still lists a page nothing waits on")
        self.client.cookies.clear()
        later = self.web(who="later@example.edu")
        self.age(later, M + 1)
        self.beat(None)
        texts = self.unread_texts()
        self.assertEqual(len(texts), 1)
        self.assertIn("1 member report(s) waited", texts[0])
        now_pages = self.unread_pages()
        self.assertEqual(len(now_pages), 2, "the later report joined the page "
                         "that had ended")
        self.assertNotIn(pages[0][0], texts[0])
        self.assertIn(now_pages[1][0], texts[0])
        self.assertEqual(self.batch_cards(pages[0][1]), {first})
        self.assertEqual(self.batch_cards(now_pages[1][1]), {later})
        self.assertEqual(self._q(
            "SELECT ack_deadline > now() FROM spine.pages WHERE tenant_id = %s "
            "AND page_id = %s", T1, now_pages[1][0]), [(True,)],
            "the later report's page was born past its ack clock")


# ── F34 · the queued count is the queue as it stands ─────────────────────
class TheQueueAsItStands(_Campus):
    def test_F34_the_queued_count_is_read_when_shown_never_frozen_at_the_text(self):
        """PROPERTY (decision 2): "{n} more wait in the door's queue" and the
        text's `{queued}` count the queue when read: after the queued report
        is drained into a card, the lane counts none, and the drained card is
        texted as a report, never again as queued."""
        from packages.spine.intake import worker as intake_worker
        for i in range(20):
            self.web(f"filler {i}", who=f"q{i}@example.edu")
        r = self.client.post("/api/reports",
                             json={"reporter_ref": "queued@example.edu",
                                   "content_text": "He is hitting me now"})
        self.assertEqual(r.json()["disposition"], "queued", r.text)
        self.age_queued(M + 1)
        self.beat(BUSINESS)
        texts = self.unread_texts()
        self.assertEqual(len(texts), 1)
        self.assertIn("and 1 more wait in line", texts[0])
        [page] = self.unread_pages()
        self._sign_in()
        before = self.client.get("/api/console/dispatch").json()
        [entry] = [u for u in before["unread"] if u["page_id"] == page[0]]
        self.assertEqual(entry["queued"], 1)
        self.client.cookies.clear()
        # the window has room again, and the drain lands her report
        self._q("UPDATE spine.reports SET received_at = received_at - "
                "interval '2 minutes' WHERE tenant_id = %s", T1)
        intake_worker.drain_tick(self.conn, tenant_id=T1)
        drained = self._q("SELECT card_id::text FROM spine.reports WHERE "
                          "tenant_id = %s AND content_text = %s", T1,
                          "He is hitting me now")
        self.assertEqual(len(drained), 1, "the drain did not land her report")
        self._sign_in()
        after = self.client.get("/api/console/dispatch").json()
        [entry] = [u for u in after["unread"] if u["page_id"] == page[0]]
        self.assertEqual(entry["queued"], 0,
                         "the lane still counts a report the drain landed")
        self.client.cookies.clear()
        self.beat(BUSINESS)
        texts = self.unread_texts()
        self.assertEqual(len(texts), 2)
        self.assertIn("1 member report(s) waited", texts[1])
        self.assertIn("and 0 more wait in line", texts[1])


# ── F35 · D9 says "No on-call is set" only while none is ─────────────────
class D9OnlyWhileNoneIsSet(_Campus):
    roster = False

    def test_F35_D9_is_gone_once_a_contact_is_set_before_any_beat(self):
        """PROPERTY (decision 2, D9's own words): D9 says no on-call is set
        and nobody can be paged; once a contact is set the very next read
        says nothing, before the beat that pages."""
        card = self.web()
        self.age(card, M + 1)
        self.beat(BUSINESS)
        self._sign_in()
        self.assertEqual(self.client.get("/api/console/unread").json()["unpaged"], 1)
        r = self.client.put("/api/console/oncall/roster",
                            json={"primary_ref": ONCALL,
                                  "primary_endpoint": ONCALL_EP})
        self.assertEqual(r.status_code, 200, r.text)
        line = self.client.get("/api/console/unread").json()
        self.assertEqual((line["unpaged"], line["line"]), (0, None),
                         "D9 said no on-call is set while one was")
        self.client.cookies.clear()
        self.beat(BUSINESS)
        self.assertEqual(len(self.unread_texts()), 1)


class NoPageForNothing(_Campus):
    roster = False

    def test_F40_a_batch_whose_reports_were_all_opened_gets_no_page_when_a_contact_is_set(self):
        """PROPERTY (decision 2): a batch nobody could be paged about, every
        report of which a seat then opened, gets no page when a contact is
        set: no page row on the lane, no text. The next report that falls
        due is paged and texted alone."""
        card = self.web()
        self.age(card, M + 1)
        self.beat(BUSINESS)
        self.open_card(card)
        self._sign_in()
        r = self.client.put("/api/console/oncall/roster",
                            json={"primary_ref": ONCALL,
                                  "primary_endpoint": ONCALL_EP})
        self.assertEqual(r.status_code, 200, r.text)
        self.client.cookies.clear()
        self.beat(BUSINESS)
        self.assertEqual(self.unread_pages(), [],
                         "a page was written about reports a seat had opened")
        self.assertEqual(self.unread_texts(), [])
        later = self.web(who="later@example.edu")
        self.age(later, M + 1)
        self.beat(BUSINESS)
        texts = self.unread_texts()
        self.assertEqual(len(texts), 1)
        self.assertIn("1 member report(s) waited", texts[0])


# ── F41 · the desk opens a report where it reads it, before any page ─────
class OpenBeforeItPages(_Campus):
    def test_F41_the_open_answers_with_her_words_and_a_report_opened_early_is_never_paged(self):
        """PROPERTY (round three, decisions 1 and 2): the open is the act that
        opens THAT card's report, and the server answers it with that card's
        words, to that seat. Made before M (from the queue's row, where the
        desk reads her), it stops the clock: nothing pages at M. A second
        seat's open changes nothing and is answered with her words too. A
        closed card cannot be opened (its words are not served): the open is
        refused and seals nothing."""
        card, control = self.web(), self.web(who="control@example.edu")
        self._sign_in()
        first = self.client.post(f"/api/console/cards/{card}/open", json={})
        self.assertEqual(first.status_code, 200, first.text)
        self.assertEqual((first.json()["opened_by"], first.json()["first"]),
                         (SEAT, True))
        self.assertTrue(first.json()["words"].startswith("He is hitting me"),
                        "the open was answered without her words")
        self._sign_in(OTHER_SEAT)
        second = self.client.post(f"/api/console/cards/{card}/open", json={})
        self.assertEqual(second.status_code, 200, second.text)
        self.assertEqual((second.json()["opened_by"], second.json()["first"]),
                         (SEAT, False))
        self.assertTrue(second.json()["words"].startswith("He is hitting me"))
        self.assertEqual(len(self.staged(card, "card.opened")), 1,
                         "two seats' opens sealed two facts")
        closed = self.web(who="closed@example.edu")
        r = self.client.post(f"/api/console/cards/{closed}/not-campus",
                             json={"reason": "a fictional campus test"})
        self.assertEqual(r.status_code, 200, r.text)
        refused = self.client.post(f"/api/console/cards/{closed}/open",
                                   json={})
        self.assertEqual(refused.status_code, 404, refused.text)
        self.assertNotIn("hitting", refused.text.lower())
        self.assertEqual(self.staged(closed, "card.opened"), [],
                         "a closed card's open was sealed with no words served")
        self.client.cookies.clear()
        for c in (card, control):
            self.age(c, M + 1)
        self.beat(BUSINESS)
        self.assertEqual(self.paged_cards(), {control},
                         "a report the desk opened before M was paged")


# ── F42 · the holds panel's acts are no open; the claim's pause ends ──────
class HoldsActsAreNoOpen(_Campus):
    def test_F42_a_contact_attempt_and_a_confirmed_handoff_do_not_stop_the_clock(self):
        """PROPERTY (decision 4; the reviewer's K2 and K5): a seat that claims
        her emergency, has its page acknowledged, records a contact attempt
        and confirms the handoff (the holds panel's two acts, whose answers
        carry none of her words) has not opened her report. The claim's
        pause ends with the confirmed handoff, so this clock pages her at
        M."""
        card = self.sms("my roommate is not breathing", number="+12015550134")
        self.beat(BUSINESS)
        [(page, episode)] = self._q(
            "SELECT p.page_id::text, h.episode_id::text FROM spine.pages p "
            "JOIN spine.emergency_handoffs h ON h.tenant_id = p.tenant_id AND "
            "h.episode_id = p.subject_id WHERE p.tenant_id = %s AND "
            "p.card_id = %s AND p.subject_kind = 'emergency_handoff'", T1, card)
        self._sign_in()
        claim = self.client.post(
            f"/api/console/emergency-handoffs/{episode}/claim",
            json={"request_id": str(uuid.uuid4()),
                  "reason": "Fictional custody of the episode."})
        self.assertEqual(claim.status_code, 200, claim.text)
        ack = self.client.post(f"/api/console/pages/{page}/acknowledge",
                               json={})
        self.assertEqual(ack.status_code, 200, ack.text)
        for act, reason in (("contact-attempted", "Fictional call placed."),
                            ("handoff-confirmed",
                             "Fictional named handoff verified.")):
            r = self.client.post(f"/api/console/cards/{card}/{act}",
                                 json={"reason": reason})
            self.assertEqual(r.status_code, 200, f"{act}: {r.text}")
            self.assertNotIn("breathing", r.text.lower())
        self.client.cookies.clear()
        self.assertEqual(self._q(
            "SELECT phase, claim_requests <> '{}'::jsonb FROM "
            "spine.emergency_handoffs WHERE tenant_id = %s AND episode_id = %s",
            T1, episode), [("human_confirmed", True)])
        for literal in ("redirect.contact_attempted",
                        "redirect.handoff_confirmed"):
            self.assertTrue([p for (p,) in self.staged(card, literal)
                             if p.get("_actor", {}).get("type") == "human"],
                            f"no seat's {literal} on her card")
        self.age(card, M + 1)
        self.beat(BUSINESS)
        self.assertIn(card, self.paged_cards(),
                      "a seat's contact attempt or confirmed handoff was read "
                      "as an open, or the claim's pause outlived the handoff")


# ── F43 / F44 · the case room's and the last inch's acts are no open ─────
class CaseRoomAndLastInchActsAreNoOpen(_Campus):
    def test_F43_F44_a_refused_notice_and_a_resolved_last_inch_do_not_stop_the_clock(self):
        """PROPERTY (decision 4): a seat refuses her card's draft notice in
        the case room (the notices read serves the notice's own body) and
        resolves the last inch of that notice's unreached person (the
        escalations read serves tasks); neither act's screen or answer opens
        her report, so this clock pages her at M."""
        from packages.spine.notify.draft import assess_and_draft
        card = self.web()
        with self.conn.cursor() as cur:
            for i in range(2):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s, %s, 'space-aspen-lobby', "
                    "'residence', %s, 'sis.housing', %s, %s)",
                    (T1, f"unread-member-{i}", BEAT_AT - timedelta(days=30),
                     BEAT_AT - timedelta(hours=1), BEAT_AT))
        drafted = assess_and_draft(self.conn, tenant_id=T1, card_id=card,
                                   entities=["space-aspen-lobby"],
                                   owner_ref=OTHER_SEAT, now=BEAT_AT)
        notice = drafted["notice_id"]
        self.assertIsNotNone(notice, drafted)
        [(task,)] = self._q(
            "INSERT INTO spine.restore_reach_tasks (tenant_id, member_ref, "
            "notice_id, reason, high_need, opened_at) VALUES (%s, "
            "'unread-member-0', %s, 'unreached_timeout', true, now()) "
            "RETURNING task_id::text", T1, notice)
        self._sign_in()
        r = self.client.post(f"/api/console/notices/{notice}/reject",
                             json={"reason": "Fictional: the hall was not "
                                             "affected."})
        self.assertEqual(r.status_code, 200, r.text)
        r = self.client.post(f"/api/console/escalations/{task}/resolve",
                             json={"reason": "Fictional: reached by the "
                                             "hall's desk in person."})
        self.assertEqual(r.status_code, 200, r.text)
        self.client.cookies.clear()
        for literal in ("notice.rejected", "restore_reach.resolved"):
            self.assertTrue(self.staged(card, literal),
                            f"no {literal} on her card: not the state this "
                            "test is about")
        self.age(card, M + 1)
        self.beat(BUSINESS)
        self.assertIn(card, self.paged_cards(),
                      "a case-room or last-inch act was read as an open")


# ── F45 · D9 does not count a closed card ────────────────────────────────
class D9CountsNoClosedCard(_Campus):
    roster = False

    def test_F45_D9_counts_only_reports_that_still_wait(self):
        """PROPERTY (the reviewer's K10): a report closed as not the campus's
        no longer waits, so D9 does not count it."""
        kept, closed = self.web(), self.web(who="closed@example.edu")
        for c in (kept, closed):
            self.age(c, M + 1)
        self.beat(BUSINESS)
        self._sign_in()
        self.assertEqual(self.client.get("/api/console/unread").json()["unpaged"], 2)
        r = self.client.post(f"/api/console/cards/{closed}/not-campus",
                             json={"reason": "a fictional campus test"})
        self.assertEqual(r.status_code, 200, r.text)
        line = self.client.get("/api/console/unread").json()
        self.assertEqual(line["unpaged"], 1, line)
        self.assertIn("1 report(s)", line["line"])


# ── F46 · the text does not count a closed card; a page of closed ends ───
class TheTextCountsNoClosedCard(_HeldAndOpened):
    def test_F46_the_text_counts_only_reports_that_still_wait_and_a_page_of_closed_cards_ends(self):
        """PROPERTY (the reviewer's K11; decision 3): two reports are held by
        a freeze; a seat closes one as not the campus's; the text at the lift
        names one. A held page whose only report is closed ends at the next
        beat, and the lane drops it at once by its own count."""
        self.addCleanup(self._freeze, False)
        self._freeze(True)
        kept, closed = (self.web(who=f"{n}@example.edu") for n in ("k", "c"))
        for c in (kept, closed):
            self.age(c, M + 1)
        self.beat(None)
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{closed}/not-campus",
                             json={"reason": "a fictional campus test"})
        self.assertEqual(r.status_code, 200, r.text)
        self.client.cookies.clear()
        self._freeze(False)
        self.beat(None)
        texts = self.unread_texts()
        self.assertEqual(len(texts), 1)
        self.assertIn("1 member report(s) waited", texts[0],
                      "the text counted a closed report")
        # a second held page whose one report is closed while it is held
        self._freeze(True)
        alone = self.web(who="alone@example.edu")
        self.age(alone, M + 1)
        self.beat(None)
        page = [p for p in self.unread_pages()
                if self.batch_cards(p[1]) == {alone}]
        self.assertEqual(len(page), 1)
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{alone}/not-campus",
                             json={"reason": "a fictional campus test"})
        self.assertEqual(r.status_code, 200, r.text)
        lane = self.client.get("/api/console/dispatch").json()
        self.assertNotIn(page[0][0], [p["page_id"] for p in lane["pages"]],
                         "the lane lists a page whose one report was closed")
        self.client.cookies.clear()
        self._freeze(False)
        self.beat(None)
        self.assertEqual(len(self.unread_texts()), 1,
                         "a text went about a page of closed reports")
        self.assertEqual(self._q(
            "SELECT ended_at IS NOT NULL FROM spine.unread_batches WHERE "
            "tenant_id = %s AND batch_id = %s", T1, page[0][1]), [(True,)])


# ── F47 · a page whose last report is opened after its text ends ─────────
class APageEndsAfterItsText(_Campus):
    def test_F47_a_texted_page_whose_reports_are_then_opened_is_never_re_paged_or_sealed_stale(self):
        """PROPERTY (decision 3): the text named a report and a seat then
        opened it. The page ends at that open: past its ack clock it is
        neither paged again, nor sealed stale, nor sent to the manual path.
        It was texted, so it stays on the lane, its report marked opened,
        until a seat acknowledges it: the on-call who got the text finds
        what became of it."""
        card = self.web()
        self.age(card, M + 1)
        self.beat(BUSINESS)
        [page] = self.unread_pages()
        self.assertEqual(len(self.unread_texts()), 1)
        self.open_card(card)
        self.age_unread_pages(R + 1)
        self.beat(BUSINESS)
        self.assertEqual(len(self.unread_texts()), 1, "re-paged about a "
                         "report a seat had opened")
        self.assertEqual(self._q(
            "SELECT stale_sealed_at IS NULL FROM spine.pages WHERE "
            "tenant_id = %s AND page_id = %s", T1, page[0]), [(True,)],
            "a page nothing waits on was sealed stale")
        self.assertEqual(self._q(
            "SELECT count(*) FROM spine.page_deliveries WHERE tenant_id = %s "
            "AND page_id = %s", T1, page[0]), [(0,)])
        self._sign_in()
        lane = self.client.get("/api/console/dispatch").json()
        [row] = [p for p in lane["pages"] if p["page_id"] == page[0]]
        self.assertIsNone(row["manual_required_at"])
        [entry] = [u for u in lane["unread"] if u["page_id"] == page[0]]
        self.assertEqual([(c["card_id"], c["opened"], c["reason"])
                          for c in entry["cards"]], [(card, True, "")])
        owed = self.client.get("/api/console/pages/manual-required").json()
        self.assertNotIn(page[0], [p["page_id"] for p in owed["pages"]])
        r = self.client.post(f"/api/console/pages/{page[0]}/acknowledge",
                             json={})
        self.assertEqual(r.status_code, 200, r.text)
        lane = self.client.get("/api/console/dispatch").json()
        self.assertNotIn(page[0], [p["page_id"] for p in lane["pages"]])


# ── F48 · a page in its backup phase ends; its manual path never comes due ─
class APageEndsInItsBackupPhase(_Campus):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls._sign_in(SEAT)
        r = cls.client.put("/api/console/oncall/roster",
                           json={"primary_ref": ONCALL,
                                 "primary_endpoint": ONCALL_EP,
                                 "backup_ref": "oncall-unread-backup",
                                 "backup_endpoint": "+12015550148"})
        assert r.status_code == 200, r.text
        cls.client.cookies.clear()

    def test_F48_a_page_in_its_backup_phase_ends_at_the_open_and_its_manual_path_never_comes_due(self):
        """PROPERTY (decision 3, the reviewer's backup case): the page was
        texted, went unanswered past its ack clock and moved to the backup,
        who was texted; a seat then opens its report. The page ends: past the
        backup's own deadline it is not on the manual-path list, the delivery
        does not move it on, and the lane does not list it. The backup's
        deadline cannot be moved (the schema guards it), so the backup's ack
        clock is shortened through its own policy row to one minute and the
        witness waits on the database's clock for it."""
        self._q("UPDATE spine.send_policy SET value = '{\"minutes\": 1}', "
                "version = version + 1, ratified_by = 'the unread clock''s "
                "witness (#892); the ruled number differs' WHERE "
                "policy_key = 'oncall_backup_ack'")
        card = self.web()
        self.age(card, M + 1)
        self.beat(BUSINESS)
        [page] = self.unread_pages()
        self.age_unread_pages(R + 1)
        self.beat(BUSINESS)
        self.assertEqual(self._q(
            "SELECT phase FROM spine.page_deliveries WHERE tenant_id = %s AND "
            "page_id = %s", T1, page[0]), [("backup",)],
            "the page did not move to its backup: not the state this test is "
            "about")
        self.open_card(card)
        deadline = time.monotonic() + 150
        while True:
            [(past,)] = self._q("SELECT backup_deadline <= clock_timestamp() "
                                "FROM spine.page_deliveries WHERE tenant_id = "
                                "%s AND page_id = %s", T1, page[0])
            if past or time.monotonic() > deadline:
                break
            time.sleep(2)
        self.assertTrue(past, "the backup's ack clock never ran out")
        self.beat(BUSINESS)
        self.assertEqual(self._q(
            "SELECT phase FROM spine.page_deliveries WHERE tenant_id = %s AND "
            "page_id = %s", T1, page[0]), [("backup",)],
            "a page nothing waits on was moved on to the manual path")
        self._sign_in()
        owed = self.client.get("/api/console/pages/manual-required").json()
        self.assertNotIn(page[0], [p["page_id"] for p in owed["pages"]],
                         "the desk is sent to its manual path for a page "
                         "nothing waits on")
        lane = self.client.get("/api/console/dispatch").json()
        self.assertEqual([p["manual_required_at"] for p in lane["pages"]
                          if p["page_id"] == page[0]], [None],
                         "the lane asks for a manual-path record for a page "
                         "nothing waits on")


# ── F49 · a page already on the manual-path list leaves it at the open ──
class APageLeavesTheManualPathAtTheOpen(_Campus):
    def test_F49_a_page_on_the_manual_path_list_leaves_it_when_its_last_report_is_opened_and_a_record_made_stands(self):
        """PROPERTY (decision 3): with no backup, two unanswered pages past
        their ack clocks are on the manual-path list. For the first, a seat
        records what the campus's manual path did (the desk's act stands,
        kept). Then the seat opens both reports: the second page leaves the
        list, the first page's record is still there, and the lane asks a
        manual-path record for neither. They were texted, so the lane keeps
        them, each report marked opened, until a seat acknowledges them."""
        first = self.web(who="first@example.edu")
        self.age(first, M + 1)
        self.beat(BUSINESS)
        second = self.web(who="second@example.edu")
        self.age(second, M + 1)
        self.beat(BUSINESS)
        pages = self.unread_pages()
        self.assertEqual([self.batch_of(p) for p in pages],
                         [{first}, {second}])
        self.age_unread_pages(R + 1)
        self.beat(BUSINESS)
        self._sign_in()
        owed = self.client.get("/api/console/pages/manual-required").json()
        self.assertEqual(sorted(p["page_id"] for p in owed["pages"]),
                         sorted(p[0] for p in pages),
                         "not the state this test is about")
        r = self.client.post(f"/api/console/pages/{pages[0][0]}/manual-fallback",
                             json={"outcome": "attempted"})
        self.assertEqual(r.status_code, 200, r.text)
        for card in (first, second):
            r = self.client.post(f"/api/console/cards/{card}/open", json={})
            self.assertEqual(r.status_code, 200, r.text)
        owed = self.client.get("/api/console/pages/manual-required").json()
        self.assertNotIn(pages[1][0], [p["page_id"] for p in owed["pages"]],
                         "the desk is still sent to its manual path for a "
                         "page whose report a seat opened")
        self.assertEqual(self._q(
            "SELECT count(*) FROM spine.page_manual_fallbacks WHERE "
            "tenant_id = %s AND page_id = %s", T1, pages[0][0]), [(1,)],
            "the desk's manual-path record was lost")
        lane = self.client.get("/api/console/dispatch").json()
        listed = {p["page_id"]: p for p in lane["pages"]}
        for page in pages:
            self.assertIsNone(listed[page[0]]["manual_required_at"],
                              "the lane asks a manual-path record for a page "
                              "nothing waits on")
        self.assertTrue(all(c["opened"] for u in lane["unread"]
                            for c in u["cards"]))
        # every page that named them has ended: the two, and the re-page R
        # after them that named both
        self.assertEqual(self._q(
            "SELECT count(*) FILTER (WHERE ended_at IS NULL), count(*) FROM "
            "spine.unread_batches WHERE tenant_id = %s", T1), [(0, 3)])


# ── F50 / F51 · the delivery itself ends a page emptied between beats ────
class TheDeliveryEndsAPageEmptiedBetweenBeats(_HeldAndOpened):
    def test_F50_a_page_emptied_by_a_closed_card_before_its_try_is_not_texted_and_ends(self):
        """PROPERTY (decision 3): a held page's only report is closed as not
        the campus's after the organ's beat and before the delivery's pass
        (the delivery organ runs on its own here, as it does at the end of
        every beat). The delivery finds its count zero: no text, no try,
        and the page ENDS there."""
        self.addCleanup(self._freeze, False)
        self._freeze(True)
        card = self.web()
        self.age(card, M + 1)
        self.beat(None)
        [page] = self.unread_pages()
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{card}/not-campus",
                             json={"reason": "a fictional campus test"})
        self.assertEqual(r.status_code, 200, r.text)
        self.client.cookies.clear()
        self._freeze(False)
        from packages.spine import page_delivery
        out = page_delivery.beat(self.conn, tenant_id=T1, wire=self.wire)
        self.assertEqual(self.wire.sent, [], f"a text went about nothing: {out}")
        self.assertEqual(self._q(
            "SELECT count(*) FROM spine.page_delivery_attempts WHERE "
            "tenant_id = %s AND page_id = %s", T1, page[0]), [(0,)])
        self.assertEqual(self._q(
            "SELECT ended_at IS NOT NULL FROM spine.unread_batches WHERE "
            "tenant_id = %s AND batch_id = %s", T1, page[1]), [(True,)],
            "the delivery found nothing waiting and did not end the page")


class TheBackupIsNotTextedAboutNothing(_HeldAndOpened):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls._sign_in(SEAT)
        r = cls.client.put("/api/console/oncall/roster",
                           json={"primary_ref": ONCALL,
                                 "primary_endpoint": ONCALL_EP,
                                 "backup_ref": "oncall-unread-backup",
                                 "backup_endpoint": "+12015550148"})
        assert r.status_code == 200, r.text
        cls.client.cookies.clear()

    def test_F51_the_backup_is_not_texted_about_a_page_nothing_waits_on(self):
        """PROPERTY (decision 3, the reviewer's K9): the page was texted, went
        unanswered past its ack clock and moved to its backup while a send
        freeze held the backup's text; its only report is then closed. At
        the lift the delivery finds its count zero: the backup is not
        texted, and the page ends."""
        self.addCleanup(self._freeze, False)
        card = self.web()
        self.age(card, M + 1)
        self.beat(BUSINESS)
        [page] = self.unread_pages()
        self.assertEqual(len(self.wire.sent), 1)
        self._freeze(True)
        self.age_unread_pages(R + 1)
        self.beat(BUSINESS)
        self.assertEqual(self._q(
            "SELECT phase FROM spine.page_deliveries WHERE tenant_id = %s AND "
            "page_id = %s", T1, page[0]), [("backup",)],
            "not the state this test is about")
        self.assertEqual(len(self.wire.sent), 1, "the freeze did not hold")
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{card}/not-campus",
                             json={"reason": "a fictional campus test"})
        self.assertEqual(r.status_code, 200, r.text)
        self.client.cookies.clear()
        self._freeze(False)
        from packages.spine import page_delivery
        page_delivery.beat(self.conn, tenant_id=T1, wire=self.wire)
        self.assertEqual(len(self.wire.sent), 1,
                         "the backup was texted about a page nothing waits on")
        self.assertEqual(self._q(
            "SELECT ended_at IS NOT NULL FROM spine.unread_batches WHERE "
            "tenant_id = %s AND batch_id = %s", T1, page[1]), [(True,)])


# ── F52 · the beat ends a texted page emptied by a closed card ───────────
class TheBeatEndsAPageEmptiedByAClosedCard(_Campus):
    def test_F52_a_texted_page_whose_report_is_closed_is_never_sealed_stale(self):
        """PROPERTY (decision 3): the text named one report, which a seat
        then closed as not the campus's (no open, so nothing ends the page
        at that act). The organ's next beat ends it before the page lane
        runs: past its ack clock it is not sealed stale, not sent to the
        manual path, and not paged again."""
        card = self.web()
        self.age(card, M + 1)
        self.beat(BUSINESS)
        [page] = self.unread_pages()
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{card}/not-campus",
                             json={"reason": "a fictional campus test"})
        self.assertEqual(r.status_code, 200, r.text)
        self.client.cookies.clear()
        self.age_unread_pages(R + 1)
        self.beat(BUSINESS)
        self.assertEqual(self._q(
            "SELECT stale_sealed_at IS NULL FROM spine.pages WHERE "
            "tenant_id = %s AND page_id = %s", T1, page[0]), [(True,)],
            "a page nothing waits on was sealed stale")
        self.assertEqual(self._q(
            "SELECT count(*) FROM spine.page_deliveries WHERE tenant_id = %s "
            "AND page_id = %s", T1, page[0]), [(0,)])
        self.assertEqual(len(self.unread_texts()), 1)
        self._sign_in()
        owed = self.client.get("/api/console/pages/manual-required").json()
        self.assertNotIn(page[0], [p["page_id"] for p in owed["pages"]])


# ── F53 · a page does not end while its counted queue is in line ────────
class AQueueKeepsItsPageOwed(_Campus):
    def test_F53_a_page_whose_counted_queue_is_still_in_line_does_not_end(self):
        """PROPERTY (the reviewer's R6): a page that names a report and
        counted a queued one stays owed while the queued report is still in
        the door's queue, even once a seat opens the named report: past its
        ack clock it is sealed stale like any page nobody answered."""
        fillers = [self.web(f"filler {i}", who=f"q{i}@example.edu")
                   for i in range(20)]
        r = self.client.post("/api/reports",
                             json={"reporter_ref": "queued@example.edu",
                                   "content_text": "He is hitting me now"})
        self.assertEqual(r.json()["disposition"], "queued", r.text)
        self.age(fillers[0], M + 1)
        self.age_queued(M + 1)
        self.beat(BUSINESS)
        [page] = self.unread_pages()
        texts = self.unread_texts()
        self.assertEqual(len(texts), 1)
        self.assertIn("1 member report(s) waited", texts[0])
        self.assertIn("and 1 more wait in line", texts[0],
                      "not the state this test is about")
        self.open_card(fillers[0])
        self.assertEqual(self._q(
            "SELECT ended_at IS NULL FROM spine.unread_batches WHERE "
            "tenant_id = %s AND batch_id = %s", T1, page[1]), [(True,)],
            "the page ended while the queued report it counted is in line")
        self.age_unread_pages(R + 1)
        self.beat(BUSINESS)
        self.assertEqual(self._q(
            "SELECT stale_sealed_at IS NOT NULL FROM spine.pages WHERE "
            "tenant_id = %s AND page_id = %s", T1, page[0]), [(True,)],
            "a page whose queued report still waits was let off its ack "
            "clock")


# ── F54 · the beat ends a page before it takes a report in ───────────────
class TheBeatEndsBeforeItTakesIn(_HeldAndOpened):
    def test_F54_a_report_due_in_the_beat_a_closed_card_emptied_an_untried_page_gets_its_own_page(self):
        """PROPERTY (the reviewer's R13; failure mode 3.2): a held page's
        only report is closed as not the campus's, and in the next beat
        another report falls due. The beat ends the emptied page FIRST, so
        the new report gets a page of its own, with its own ack clock and
        its own text, and never rides the old page."""
        self.addCleanup(self._freeze, False)
        self._freeze(True)
        first = self.web(who="first@example.edu")
        self.age(first, M + 1)
        self.beat(None)
        [old] = self.unread_pages()
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{first}/not-campus",
                             json={"reason": "a fictional campus test"})
        self.assertEqual(r.status_code, 200, r.text)
        self.client.cookies.clear()
        later = self.web(who="later@example.edu")
        self.age(later, M + 1)
        self._freeze(False)
        self.beat(None)
        pages = self.unread_pages()
        self.assertEqual(len(pages), 2,
                         "the new report rode the page a closed card emptied")
        self.assertEqual(self.batch_cards(old[1]), {first})
        self.assertEqual(self.batch_cards(pages[1][1]), {later})
        texts = self.unread_texts()
        self.assertEqual(len(texts), 1)
        self.assertIn(pages[1][0], texts[0])
        self.assertEqual(self._q(
            "SELECT ended_at IS NOT NULL FROM spine.unread_batches WHERE "
            "tenant_id = %s AND batch_id = %s", T1, old[1]), [(True,)])


# ── F55 · the stale arm re-reads the end under the page's lock ───────────
class _HeldAfterTheStalePick(psycopg.Cursor):
    """A worker's cursor that, once the page lane's stale arm has picked its
    overdue pages, stops until told to go: the stand-in for an open landing
    between that pick and the seal."""

    reached = None
    go = None

    def execute(self, query, params=None, **kwargs):
        out = super().execute(query, params, **kwargs)
        cls = type(self)
        # the page lane's stale arm, and nothing else (the escalation
        # sweep's overdue reads run earlier in the beat)
        if (cls.go is not None and "ack_deadline < now()" in str(query)
                and "SELECT page_id, subject_kind, subject_id" in str(query)):
            cls.reached.set()
            cls.go.wait(120)
        return out


class TheStaleArmRereadsTheEnd(_Campus):
    def test_F55_an_open_between_the_stale_pick_and_the_seal_leaves_no_stale_seal(self):
        """PROPERTY (the reviewer's residual): the stale arm picks an overdue
        page, and before it seals, a seat opens the page's only report (the
        open ends the page). The arm re-reads the end under the page's lock
        and seals nothing: the record never says a page went stale after
        everything it named was opened."""
        card = self.web()
        self.age(card, M + 1)
        self.beat(BUSINESS)
        [page] = self.unread_pages()
        self.age_unread_pages(R + 1)
        held = self.second_connection(cursor_factory=_HeldAfterTheStalePick)
        self.addCleanup(held.close)
        _HeldAfterTheStalePick.reached = threading.Event()
        _HeldAfterTheStalePick.go = threading.Event()
        errors = []

        def run():
            try:
                self.beat(BUSINESS, conn=held)
            except Exception as exc:  # noqa: BLE001 — reported below
                errors.append(repr(exc))
        worker_thread = threading.Thread(target=run)
        worker_thread.start()
        try:
            self.assertTrue(_HeldAfterTheStalePick.reached.wait(120),
                            "the stale arm never picked its pages")
            self.open_card(card)
        finally:
            _HeldAfterTheStalePick.go.set()
            worker_thread.join(120)
            _HeldAfterTheStalePick.go = None
        self.assertEqual(errors, [])
        self.assertEqual(self._q(
            "SELECT ended_at IS NOT NULL FROM spine.unread_batches WHERE "
            "tenant_id = %s AND batch_id = %s", T1, page[1]), [(True,)],
            "not the state this test is about: the open did not end it")
        self.assertEqual(self._q(
            "SELECT stale_sealed_at IS NULL FROM spine.pages WHERE "
            "tenant_id = %s AND page_id = %s", T1, page[0]), [(True,)],
            "the stale arm sealed a page after everything it named was "
            "opened")
        self.assertEqual(self._q(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s "
            "AND literal = 'page.stale_escalated' AND payload->>'page_id' = "
            "%s", T1, page[0]), [(0,)])


# ── F56 · the queue's read says whether its open can succeed ────────────
class TheQueueSaysWhereTheOpenCanSucceed(_Campus):
    def test_F56_the_queue_marks_a_report_no_ordinary_door_marked_as_not_openable(self):
        """PROPERTY: the queue's read says, for each row, whether the open
        can succeed (an ordinary member door marked the report) and whether
        it was already opened. A `member_web` report with no door mark (a
        row from before this change, or a later door) is not openable, so
        the console does not offer an open that can only miss."""
        from packages.spine.intake.damper import submit_report
        out = submit_report(
            self.conn, tenant_id=T1, source_channel="member_web",
            reporter_ref="elsewhere@example.edu",
            verification_tier="unverified",
            content_text="He is hitting me", occurred_at=None,
            provenance={"source": "member_web", "chain": "direct"})
        unmarked, marked = out["card_id"], self.web()
        self._sign_in()
        rows = {r["card_id"]: r for r in
                self.client.get("/api/console/queue").json()["rows"]}
        self.assertEqual((rows[marked]["openable"], rows[marked]["opened"]),
                         (True, False))
        self.assertEqual(rows[unmarked]["openable"], False,
                         "the queue offers an open that can only miss")
        r = self.client.post(f"/api/console/cards/{marked}/open", json={})
        self.assertEqual(r.status_code, 200, r.text)
        rows = {r["card_id"]: r for r in
                self.client.get("/api/console/queue").json()["rows"]}
        self.assertTrue(rows[marked]["opened"],
                        "after a re-read the queue does not say it was opened")


# ── F36 · the wire is never blamed for the database ──────────────────────
class TheWireIsNotBlamed(_Campus):
    def test_F36_a_database_error_reading_the_text_is_the_databases_never_the_wires(self):
        """PROPERTY (decision 6): the text's counts are read before the try
        is recorded, under the page's lock, never inside the wire's call: a
        database error there is raised as the database's own, no try is
        written, nothing is sent, and the next pass sends."""
        card = self.web()
        self.age(card, M + 1)
        self.beat(BUSINESS, wire=None)
        [page] = self.unread_pages()
        from packages.spine import page_delivery
        holder = self.second_connection()
        self.addCleanup(holder.close)
        holder.autocommit = False
        # a table only the text's count reads (the delivery's own selects
        # read the batches, to skip a page that ended, but not the opens)
        holder.execute("LOCK TABLE spine.open_clocks IN ACCESS EXCLUSIVE MODE")
        self._q("SET lock_timeout = '300ms'")
        try:
            with self.assertRaises(psycopg.errors.LockNotAvailable,
                                   msg="the database's error was reported "
                                       "as the wire's"):
                page_delivery.beat(self.conn, tenant_id=T1, wire=self.wire)
        finally:
            self._q("RESET lock_timeout")
            holder.rollback()
        self.assertEqual(self._q(
            "SELECT count(*) FROM spine.page_delivery_attempts WHERE "
            "tenant_id = %s AND page_id = %s", T1, page[0]), [(0,)],
                         "a try was recorded for a text never handed to the "
                         "wire")
        self.assertEqual(self.unread_texts(), [])
        page_delivery.beat(self.conn, tenant_id=T1, wire=self.wire)
        self.assertEqual(len(self.unread_texts()), 1)


# ── F6 · her own acts are never an open ───────────────────────────────────
class HerOwnActs(_Campus):
    def test_F6_her_own_acts_are_never_an_open(self):
        """PROPERTY: her report and her contest through her receipt are her
        acts, not a seat's; they never stop her clock."""
        r = self.client.post("/api/reports",
                             json={"reporter_ref": "her@example.edu",
                                   "content_text": "He is hitting me"})
        self.assertEqual(r.status_code, 200, r.text)
        card, receipt = r.json()["card_id"], r.json()["receipt"]
        c = self.client.post(f"/r/{receipt}",
                             data={"why": "nobody has answered me"})
        self.assertEqual(c.status_code, 200, c.text[:300])
        self.assertTrue(self.staged(card, "appeal.opened"))
        self.age(card, M + 1)
        self.beat(BUSINESS)
        self.assertIn(card, self.paged_cards())


# ── F7 · no session, another campus ───────────────────────────────────────
class SessionsAndCampuses(_Campus):
    def test_F7_no_session_and_another_campus_get_nothing(self):
        """PROPERTY: her words and the open answer only a witnessed seat of
        this campus; no session and another campus's session get the flat
        401, and a card this campus does not hold gets the flat 404."""
        from packages.spine.api import session
        card = self.web()
        read, act = f"/api/console/cards/{card}/report", f"/api/console/cards/{card}/open"
        self.assertEqual(self.client.get(read).status_code, 401)
        self.assertEqual(self.client.post(act, json={}).status_code, 401)
        other = session.mint_token(str(uuid.uuid4()),
                                   "00000000-0000-4000-8000-0000000000ff")
        self.client.cookies.set(session.SESSION_COOKIE, other)
        r = self.client.get(read)
        self.assertEqual(r.status_code, 401, r.text)
        self.assertNotIn("hitting", r.text.lower())
        self.assertEqual(self.client.post(act, json={}).status_code, 401)
        self.client.cookies.clear()
        self._sign_in()
        ghost = str(uuid.uuid4())
        self.assertEqual(self.client.get(
            f"/api/console/cards/{ghost}/report").status_code, 404)
        self.assertEqual(self.client.post(
            f"/api/console/cards/{ghost}/open", json={}).status_code, 404)
        self.assertEqual(self.staged(card, "card.opened"), [])


# ── F8 · the words read goes through the shield ───────────────────────────
class TheShield(_Campus):
    def test_F8_the_words_read_goes_through_the_shielded_projection(self):
        """PROPERTY: the words read is the queue's own shielded projection:
        her words for a seat; withheld when her report is elevated; a flat
        miss for a closed card; and it writes nothing."""
        plain, shielded = self.web(who="p@example.edu"), self.web(
            "He is outside my door", who="s@example.edu")
        self._q("UPDATE spine.reports SET shield_level = 'elevated' WHERE "
                "tenant_id = %s AND card_id = %s", T1, shielded)
        self._sign_in()
        r = self.client.get(f"/api/console/cards/{plain}/report")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertTrue(r.json()["words"].startswith("He is hitting me"))
        self.assertFalse(r.json()["withheld"])
        r = self.client.get(f"/api/console/cards/{shielded}/report")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertIsNone(r.json()["words"])
        self.assertTrue(r.json()["withheld"])
        self.assertNotIn("outside my door", r.text)
        closed = self.client.post(f"/api/console/cards/{plain}/not-campus",
                                  json={"reason": "a fictional campus test"})
        self.assertEqual(closed.status_code, 200, closed.text)
        self.assertEqual(self.client.get(
            f"/api/console/cards/{plain}/report").status_code, 404)
        self.assertEqual(self.staged(shielded, "card.opened"), [])


# ── F10 · a model routing the card does not stop the clock ────────────────
class ModelRoutingIsNoOpen(_Campus):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        from packages.spine.tests import test_living_loop as living
        living.prepare_living_campus(cls)
        cls._sign_in(SEAT)
        r = cls.client.put("/api/console/oncall/roster",
                           json={"primary_ref": ONCALL,
                                 "primary_endpoint": ONCALL_EP})
        assert r.status_code == 200, r.text
        cls.client.cookies.clear()

    def test_F10_a_model_routing_the_card_does_not_stop_it(self):
        """PROPERTY: the stand-in model understands and ROUTES her card to a
        desk (a machine's act); nobody has opened it, so it is paged."""
        from packages.spine.tests import test_living_loop as living
        card = self.web("He is hitting me in Loop Hall")
        stand_in = living.LivingLoop._understanding(self)
        worker.beat(self.conn, tenant_id=T1, adapter=self.wire,
                    understanding=stand_in, window_at=lambda _n: BUSINESS,
                    now=living.NOW, send_clock=BEAT_AT)
        base = self._q("SELECT base, resolve FROM spine.cards WHERE "
                       "tenant_id = %s AND card_id = %s", T1, card)
        self.assertEqual(base, [("active", "owner_assigned")],
                         "the stand-in did not route her card")
        self.age(card, M + 1)
        self.beat(BUSINESS)
        self.assertIn(card, self.paged_cards())


# ── F14 / F15 · the emergency's own page, acknowledged or not ─────────────
class EmergencyPause(_Campus):
    def test_F15_then_F14_the_pause_lasts_only_while_its_page_stands(self):
        """PROPERTY: while her emergency's own page is unacknowledged and
        inside its ack clock, this clock does not page her twice; once the
        on-call acknowledges it WITHOUT claiming the episode, nothing else
        will page her before 240 minutes, so this clock does."""
        card = self.sms("my roommate is not breathing", number="+12015550131")
        self.beat(BUSINESS)
        emergency = self._q("SELECT page_id::text FROM spine.pages WHERE "
                            "tenant_id = %s AND card_id = %s AND "
                            "subject_kind = 'emergency_handoff'", T1, card)
        self.assertEqual(len(emergency), 1, "the handoff did not page")
        self.age(card, M + 1)
        self.beat(BUSINESS)
        self.assertNotIn(card, self.paged_cards(),
                         "paged twice while her emergency page stands")
        self._sign_in()
        r = self.client.post(f"/api/console/pages/{emergency[0][0]}/acknowledge",
                             json={})
        self.assertEqual(r.status_code, 200, r.text)
        self.beat(BUSINESS)
        self.assertIn(card, self.paged_cards(),
                      "an acknowledged, unclaimed emergency went silent")


# ── F37 · a seat's claim of the emergency pauses this clock ──────────────
class AClaimPauses(_Campus):
    def test_F37_a_seats_claim_of_her_emergency_pauses_this_clock(self):
        """PROPERTY (decision 3): the pause follows a human's claim, read from
        the claim's own record (0127's `claim_requests`), never the owner
        column the machine writes. A seat that takes the episode over
        through the claim route holds her emergency: once its page is
        acknowledged, this clock does not page her again while the claim
        stands (the handoff's own lane owns her)."""
        from packages.spine.tests.test_governed_handoff import (
            handoff_body, handoff_fold)
        self._sign_in()
        r = self.client.post("/api/console/emergency-handoff/artifacts",
                             json=handoff_body(self))
        self.assertEqual(r.status_code, 201, r.text)
        handoff_fold(self)
        got = self.client.post("/api/reports", json={
            "content_text": "There is a fire near the fictional science hall"})
        self.assertEqual(got.status_code, 200, got.text)
        data = got.json()
        self.assertTrue(data["emergency_redirect"], data)
        card = data["card_id"]
        shown = self.client.post(
            f"/api/reports/{data['report_id']}/deflection-rendered",
            json={"render_token": data["render_token"]})
        self.assertEqual(shown.status_code, 200, shown.text)
        handoff_fold(self)
        self.client.cookies.clear()
        self.beat(BUSINESS)
        [(episode, page)] = self._q(
            "SELECT h.episode_id::text, p.page_id::text FROM "
            "spine.emergency_handoffs h JOIN spine.pages p ON p.tenant_id = "
            "h.tenant_id AND p.subject_kind = 'emergency_handoff' AND "
            "p.subject_id = h.episode_id WHERE h.tenant_id = %s AND "
            "h.card_id = %s", T1, card)
        # the designated owner becomes unavailable; another seat takes the
        # episode over by the claim route, in her own name
        back = ("UPDATE spine.operators SET active = true WHERE tenant_id = "
                "%s AND handle = %s")
        self.addCleanup(self._q, back, T1, SEAT)
        self._q("UPDATE spine.operators SET active = false WHERE tenant_id = "
                "%s AND handle = %s", T1, SEAT)
        self._sign_in(OTHER_SEAT)
        claim = self.client.post(
            f"/api/console/emergency-handoffs/{episode}/claim",
            json={"request_id": str(uuid.uuid4()),
                  "reason": "Fictional custody after the owner became "
                            "unavailable."})
        self.assertEqual(claim.status_code, 200, claim.text)
        ack = self.client.post(f"/api/console/pages/{page}/acknowledge",
                               json={})
        self.assertEqual(ack.status_code, 200, ack.text)
        self.client.cookies.clear()
        self._q(back, T1, SEAT)
        self.assertEqual(self._q(
            "SELECT claim_requests <> '{}'::jsonb FROM spine.emergency_handoffs "
            "WHERE tenant_id = %s AND episode_id = %s", T1, episode), [(True,)])
        control = self.web(who="control@example.edu")
        for c in (card, control):
            self.age(c, M + 1)
        self.beat(BUSINESS)
        self.assertEqual(self.paged_cards(), {control},
                         "paged while a seat holds her emergency by its claim "
                         "(or the clock paged nothing at all)")


# ── F38 · past its ack clock, her emergency page pauses nothing ──────────
class APauseThatOutlivesItsPage(_Campus):
    def test_F38_an_emergency_page_past_its_ack_clock_pauses_nothing_even_unsealed(self):
        """PROPERTY (decision 3; the reviewer's OWN_3): the pause for her
        emergency's own page lasts only while that page is inside its ack
        clock. Past it and unacknowledged, this clock pages her even when
        the handoff's own stale seal is not written (here: refused for the
        beat, a stand-in for that pass failing); otherwise a failing handoff
        pass would silence her for ever. An emergency page's stamps cannot
        be moved (0127's guard holds them), so its ack clock is shortened
        through its own policy row to one minute, as the walk shortens its
        clock, and the witness waits on the database's clock for it."""
        self._q("UPDATE spine.send_policy SET value = '{\"minutes\": 1}', "
                "version = version + 1, ratified_by = 'the unread clock''s "
                "witness (#892); the ruled number is 30' WHERE policy_key = "
                "'oncall_page_ack'")
        card = self.sms("my roommate is not breathing", number="+12015550132")
        self.beat(BUSINESS)
        [(page,)] = self._q("SELECT page_id::text FROM spine.pages WHERE "
                            "tenant_id = %s AND card_id = %s AND "
                            "subject_kind = 'emergency_handoff'", T1, card)
        deadline = time.monotonic() + 150
        while True:
            [(past,)] = self._q("SELECT now() > ack_deadline FROM spine.pages "
                                "WHERE tenant_id = %s AND page_id = %s",
                                T1, page)
            if past or time.monotonic() > deadline:
                break
            time.sleep(2)
        self.assertTrue(past, "the emergency page's ack clock never ran out")
        self._q("CREATE FUNCTION pg_temp.no_stale_seal() RETURNS trigger "
                "LANGUAGE plpgsql AS $$ BEGIN IF NEW.subject_kind = "
                "'emergency_handoff' AND NEW.stale_sealed_at IS DISTINCT FROM "
                "OLD.stale_sealed_at THEN RAISE EXCEPTION 'a stand-in: the "
                "handoff pass seals nothing this beat'; END IF; RETURN NEW; "
                "END $$")
        self._q("CREATE TRIGGER no_stale_seal BEFORE UPDATE ON spine.pages "
                "FOR EACH ROW EXECUTE FUNCTION pg_temp.no_stale_seal()")
        self.age(card, M + 1)
        try:
            self.beat(BUSINESS)
        finally:
            self._q("DROP TRIGGER no_stale_seal ON spine.pages")
        self.assertEqual(self._q(
            "SELECT acked_at IS NULL, stale_sealed_at IS NULL FROM spine.pages "
            "WHERE tenant_id = %s AND page_id = %s", T1, page), [(True, True)],
            "the stand-in did not hold her page unanswered and unsealed")
        self.assertIn(card, self.paged_cards(),
                      "an emergency page past its ack clock paused this clock "
                      "for ever")


# ── F39 · the batch-ordering race ─────────────────────────────────────────
class _HeldAtTheCampusLock(psycopg.Cursor):
    """A worker's cursor that stops just before the unread organ takes its
    campus lock, until told to go: the stand-in for a worker the scheduler
    set aside between its transaction's start and that lock."""

    reached = None
    go = None

    def execute(self, query, params=None, **kwargs):
        cls = type(self)
        if (cls.go is not None and isinstance(params, (tuple, list))
                and params and str(params[0]).endswith(":unread")):
            cls.reached.set()
            cls.go.wait(120)
        return super().execute(query, params, **kwargs)


class TheBatchOrderRace(_Campus):
    def test_F39_a_worker_held_before_the_lock_still_texts_the_report_it_batches(self):
        """PROPERTY (decision 8): batches are ordered by when they were
        written under the campus lock, never by when their worker's
        transaction began. A worker that began its transaction before
        another worker's batch, and took the lock after it, writes the
        newest batch: its report is paged and texted in that worker's own
        beat. (With the transaction's start as the order, its batch sorts
        behind the other's, is never paged, and dangles unpaged.)"""
        first = self.web(who="first@example.edu")
        self.age(first, M + 1)
        held = self.second_connection(cursor_factory=_HeldAtTheCampusLock)
        self.addCleanup(held.close)
        _HeldAtTheCampusLock.reached = threading.Event()
        _HeldAtTheCampusLock.go = threading.Event()
        errors = []

        def run():
            try:
                self.beat(BUSINESS, conn=held)
            except Exception as exc:  # noqa: BLE001 — reported below
                errors.append(repr(exc))
        worker_thread = threading.Thread(target=run)
        worker_thread.start()
        try:
            self.assertTrue(_HeldAtTheCampusLock.reached.wait(120),
                            "the held worker never reached the campus lock")
            self.beat(BUSINESS)  # the other worker pages first
            self.assertEqual(self.paged_cards(), {first})
            second = self.web(who="second@example.edu")
            self.age(second, M + 1)
        finally:
            _HeldAtTheCampusLock.go.set()
            worker_thread.join(120)
            _HeldAtTheCampusLock.go = None
        self.assertEqual(errors, [])
        # (as sets: the page lane's own row is stamped with its writer's
        # transaction start, so the held worker's page sorts first by it)
        pages = self.unread_pages()
        self.assertEqual(sorted(sorted(self.batch_of(p)) for p in pages),
                         sorted([[first], [second]]),
                         "the held worker's batch was never paged")
        texts = self.unread_texts()
        self.assertEqual(len(texts), 2,
                         "the report the held worker batched waited a beat")
        self.assertIn("1 member report(s)", texts[1])
        self.assertEqual(self._q("SELECT count(*) FROM spine.unread_batches "
                                 "WHERE tenant_id = %s AND page_id IS NULL",
                                 T1), [(0,)], "a batch dangles unpaged")


# ── F16 · one poisoned card does not withhold the page ────────────────────
class OnePoisonedCard(_Campus):
    def test_F16_one_poisoned_card_does_not_withhold_the_page(self):
        """PROPERTY: the batch and its page commit before any card's seal; a
        card whose seal cannot be written is named and retried, never the
        reason the on-call is not told."""
        good, bad = self.web(who="g@example.edu"), self.web(who="b@example.edu")
        for c in (good, bad):
            self.age(c, M + 1)
        self._q("CREATE FUNCTION pg_temp.poison() RETURNS trigger LANGUAGE "
                "plpgsql AS $$ BEGIN IF NEW.literal = 'report.stale_escalated' "
                f"AND NEW.card_id = '{bad}' THEN RAISE EXCEPTION 'poisoned "
                "card'; END IF; RETURN NEW; END $$")
        self._q("CREATE TRIGGER poison BEFORE INSERT ON spine.event_staging "
                "FOR EACH ROW EXECUTE FUNCTION pg_temp.poison()")
        try:
            out = self.beat(BUSINESS)
        finally:
            self._q("DROP TRIGGER poison ON spine.event_staging")
        self.assertEqual(len(self.unread_pages()), 1, f"withheld: {out}")
        self.assertEqual(self.paged_cards(), {good, bad})
        self.assertEqual(len(self.unread_texts()), 1)
        self.assertTrue(self.staged(good, "report.stale_escalated"))
        self.assertIn(bad, out["unread"]["failed"])
        # the text named her all the same: her failed seal is no reason to
        # text the on-call about her again at every beat
        self.beat(BUSINESS)
        self.assertEqual(len(self.unread_texts()), 1,
                         "a card whose seal failed was texted again inside R")


# ── F17 · two workers, one page ───────────────────────────────────────────
class TwoWorkers(_Campus):
    def test_F17_two_workers_one_page(self):
        """PROPERTY: two beats on two connections at once write one batch and
        one page (the organ's campus lock and one page per subject)."""
        card = self.web()
        self.age(card, M + 1)
        conns = [self.second_connection() for _ in range(2)]
        errors = []

        def run(c):
            try:
                self.beat(BUSINESS, conn=c)
            except Exception as exc:  # noqa: BLE001 — reported below
                errors.append(repr(exc))
        threads = [threading.Thread(target=run, args=(c,)) for c in conns]
        for t in threads:
            t.start()
        for t in threads:
            t.join(120)
        for c in conns:
            c.close()
        self.assertEqual(errors, [])
        self.assertEqual(len(self.unread_pages()), 1)
        self.assertEqual(self._q("SELECT count(*) FROM spine.unread_batches "
                                 "WHERE tenant_id = %s", T1), [(1,)])
        self.assertLessEqual(len(self.unread_texts()), 1)
        self.assertEqual(len(self.staged(card, "report.stale_escalated")), 1,
                         "two workers sealed one card's clock twice")


# ── F18 · terminal cards are skipped ──────────────────────────────────────
class TerminalSkipped(_Campus):
    def test_F18_terminal_cards_are_skipped(self):
        """PROPERTY: a card already at a terminal (here: turned away as not
        the campus's, by a seat) is not paged, while an open card aged the
        same in the same beat is."""
        card, control = self.web(), self.web(who="control@example.edu")
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{card}/not-campus",
                             json={"reason": "a fictional campus test"})
        self.assertEqual(r.status_code, 200, r.text)
        for c in (card, control):
            self.age(c, M + 1)
        self.beat(BUSINESS)
        self.assertEqual(self.paged_cards(), {control})


# ── F19 · no on-call contact: never silence ───────────────────────────────
class NoContact(_Campus):
    roster = False

    def test_F19_no_contact_batches_shows_D9_and_pages_when_a_contact_exists(self):
        """PROPERTY: with no on-call contact, the batch and its seals are
        still made, every signed-in seat's console line says so with the
        count (D9), and the first beat after a contact exists pages."""
        card = self.web()
        self.age(card, M + 1)
        out = self.beat(BUSINESS)
        self.assertEqual(self.unread_pages(), [])
        self.assertEqual(out["unread"].get("unconfigured"), "oncall_contact")
        self.assertTrue(self.staged(card, "report.stale_escalated"))
        # a second report falls due on a later beat, still with no contact:
        # it joins the batch nobody could be paged about
        later = self.web(who="later@example.edu")
        self.age(later, M + 1)
        self.beat(BUSINESS)
        self.assertTrue(self.staged(later, "report.stale_escalated"))
        self._sign_in()
        line = self.client.get("/api/console/unread")
        self.assertEqual(line.status_code, 200, line.text)
        self.assertEqual(line.json()["unpaged"], 2)
        self.assertIn("2 report", line.json()["line"])
        r = self.client.put("/api/console/oncall/roster",
                            json={"primary_ref": ONCALL,
                                  "primary_endpoint": ONCALL_EP})
        self.assertEqual(r.status_code, 200, r.text)
        self.beat(BUSINESS)
        self.assertEqual(self.paged_cards(), {card, later})
        texts = self.unread_texts()
        self.assertEqual(len(texts), 1)
        self.assertIn("2 member report(s)", texts[0])
        self.assertIsNone(self.client.get("/api/console/unread").json()["line"])
        self.client.cookies.clear()
        self.assertEqual(self.client.get("/api/console/unread").status_code, 401)


# ── F20 · delivered in the beat that wrote it ─────────────────────────────
class DeliveredInTheSameBeat(_Campus):
    def test_F20_the_page_is_delivered_in_the_beat_that_wrote_it(self):
        """PROPERTY: the organ runs right after the emergency handoff, and its
        page is delivered by a delivery pass in the same beat, not left to
        the beat's last organ."""
        card = self.web()
        self.age(card, M + 1)
        out = self.beat(BUSINESS)
        keys = list(out)
        self.assertLess(keys.index("emergency_handoff"), keys.index("unread"))
        self.assertEqual(keys.index("unread") + 1, keys.index("unread_delivery"),
                         f"no delivery right after the organ: {keys}")
        self.assertEqual(out["unread_delivery"].get("accepted"), 1, out)


# ── F21 / F22 · only the two ordinary doors ───────────────────────────────
class OnlyTheOrdinaryDoors(_Campus):
    def test_F21_only_the_two_ordinary_doors_are_clocked_and_read(self):
        """PROPERTY: the clock and the words read key on the door value only
        `create_report` and `sms_inbound` set, never on the channel alone: a
        `member_web` report from any other route (no public one exists today;
        #838's chosen door will be one) gets no clock and no words."""
        from packages.spine.intake.damper import submit_report
        out = submit_report(
            self.conn, tenant_id=T1, source_channel="member_web",
            reporter_ref="elsewhere@example.edu",
            verification_tier="unverified",
            content_text="He is hitting me", occurred_at=None,
            provenance={"source": "member_web", "chain": "direct"})
        other = out["card_id"]
        ordinary = self.web()
        for c in (other, ordinary):
            self.age(c, M + 1)
        self.beat(BUSINESS)
        self.assertEqual(self.paged_cards(), {ordinary})
        self._sign_in()
        self.assertEqual(self.client.get(
            f"/api/console/cards/{other}/report").status_code, 404)
        self.assertEqual(self.client.post(
            f"/api/console/cards/{other}/open", json={}).status_code, 404)


# ── F1 · her report can never be refused by its clock ─────────────────────
class ClockSkewNeverLosesHer(_Campus):
    def test_F1_app_clock_ahead_her_report_is_saved_and_paged(self):
        """PROPERTY: with the application's clock 3 s ahead of the database
        (host skew), both doors save her report and the clock pages it."""
        from packages.spine.api import app as appmod
        real = appmod.datetime

        class Ahead(real):
            @classmethod
            def now(cls, tz=None):
                return real.now(tz) + timedelta(seconds=3)
        appmod.datetime = Ahead
        try:
            web, text = self.web(), self.sms()
        finally:
            appmod.datetime = real
        for c in (web, text):
            self.age(c, M + 1)
        self.beat(BUSINESS)
        self.assertEqual(self.paged_cards(), {web, text})


class DrainedRowNeverLosesHer(_Campus):
    def test_F2_a_drained_row_ahead_of_the_database_is_saved_and_paged(self):
        """PROPERTY: a report queued at the door's cap whose arrival stamp is
        10 s ahead of the database is drained into her card (not
        dead-lettered) and paged at M from her arrival."""
        from packages.spine.intake import worker as intake_worker
        for i in range(20):
            self.web(f"filler {i}", who=f"f{i}@example.edu")
        r = self.client.post("/api/reports",
                             json={"reporter_ref": "queued@example.edu",
                                   "content_text": "He is hitting me now"})
        self.assertEqual(r.json()["disposition"], "queued", r.text)
        self._q("UPDATE spine.intake_overflow SET payload = jsonb_set(payload, "
                "'{provenance,time}', to_jsonb((now() + interval '10 seconds')"
                "::text)) WHERE tenant_id = %s AND drained_at IS NULL", T1)
        self._q("UPDATE spine.reports SET received_at = received_at - "
                "interval '2 minutes' WHERE tenant_id = %s", T1)
        intake_worker.drain_tick(self.conn, tenant_id=T1)
        rows = self._q("SELECT card_id::text FROM spine.reports WHERE "
                       "tenant_id = %s AND content_text = %s", T1,
                       "He is hitting me now")
        self.assertEqual(len(rows), 1, "her queued report was lost at drain")
        card = rows[0][0]
        self.assertEqual(self._q("SELECT count(*) FROM spine.staging_quarantine "
                                 "WHERE tenant_id = %s", T1), [(0,)])
        self.age(card, M + 1)
        self.beat(BUSINESS)
        self.assertIn(card, self.paged_cards())


# ── F3 · queued reports are counted on the page ───────────────────────────
class QueuedAreCounted(_Campus):
    def test_F3_queued_reports_are_counted_on_the_page(self):
        """PROPERTY: a report still waiting in the door's queue past M is not
        a card and cannot be opened, so the page counts it."""
        for i in range(20):
            self.web(f"filler {i}", who=f"q{i}@example.edu")
        r = self.client.post("/api/reports",
                             json={"reporter_ref": "queued@example.edu",
                                   "content_text": "He is hitting me now"})
        self.assertEqual(r.json()["disposition"], "queued", r.text)
        self._q("UPDATE spine.intake_overflow SET enqueued_at = enqueued_at - "
                "make_interval(mins => %s), payload = jsonb_set(payload, "
                "'{provenance,time}', to_jsonb((now() - make_interval(mins => "
                "%s))::text)) WHERE tenant_id = %s AND drained_at IS NULL",
                M + 1, M + 1, T1)
        self.beat(BUSINESS)
        rows = self._q("SELECT queued_count FROM spine.unread_batches WHERE "
                       "tenant_id = %s", T1)
        self.assertEqual(rows, [(1,)])
        texts = self.unread_texts()
        self.assertEqual(len(texts), 1)
        self.assertIn("1 more", texts[0])


class QueuedAreTextedOncePerR(_Campus):
    def test_F3b_a_queued_report_is_texted_once_and_a_newly_due_one_at_its_own_beat(self):
        """PROPERTY: a report still in the door's queue carries no card, so
        no batch names it by id: a text counts it once, it is not counted
        on a new text at every beat, a queued report that falls due later
        causes a text at its own beat, and R after the newest text the
        queue is counted again."""
        for i in range(20):
            self.web(f"filler {i}", who=f"q{i}@example.edu")
        for n in ("q1", "q2"):
            r = self.client.post("/api/reports",
                                 json={"reporter_ref": f"{n}@example.edu",
                                       "content_text": f"He is hitting me now {n}"})
            self.assertEqual(r.json()["disposition"], "queued", r.text)
        self.age_queued(M + 1, "He is hitting me now q1")
        self.beat(BUSINESS)
        texts = self.unread_texts()
        self.assertEqual(len(texts), 1)
        self.assertIn("1 more", texts[0])
        self.beat(BUSINESS)
        self.assertEqual(len(self.unread_texts()), 1,
                         "the same queued report texted again at the next beat")
        # five minutes on (every stamp of the world so far), and the second
        # queued report falls due
        self.age_unread_pages(5)
        self.age_queued(5, "He is hitting me now q1")
        self.age_queued(M + 1, "He is hitting me now q2")
        self.beat(BUSINESS)
        texts = self.unread_texts()
        self.assertEqual(len(texts), 2,
                         "a newly due queued report waited behind a standing text")
        self.assertIn("2 more", texts[1])
        self.beat(BUSINESS)
        self.assertEqual(len(self.unread_texts()), 2)
        self.age_unread_pages(R + 1)
        self.age_queued(R + 1)
        self.beat(BUSINESS)
        texts = self.unread_texts()
        self.assertEqual(len(texts), 3, "the queue went silent after its text")
        self.assertIn("2 more", texts[2])


# ── F25 · an open cannot be taken back; a clock row cannot be removed ─────
class TheRecordHolds(_Campus):
    def test_F25_an_open_cannot_be_taken_back_and_a_clock_row_cannot_be_deleted(self):
        """PROPERTY: an open, once recorded, stands; a clock row cannot be
        deleted or truncated to return a card to silence."""
        card = self.web()
        self._sign_in()
        self.assertEqual(self.client.post(f"/api/console/cards/{card}/open",
                                          json={}).status_code, 200)
        for stmt in ("UPDATE spine.open_clocks SET opened_at = NULL, "
                     "opened_by = NULL WHERE card_id = %s",
                     "UPDATE spine.open_clocks SET opened_by = 'someone-else' "
                     "WHERE card_id = %s",
                     "DELETE FROM spine.open_clocks WHERE card_id = %s"):
            with self.assertRaises(psycopg.Error, msg=stmt):
                self._q(stmt, card)
        with self.assertRaises(psycopg.Error):
            self._q("TRUNCATE spine.open_clocks")
        self.assertEqual(self._q("SELECT opened_by FROM spine.open_clocks "
                                 "WHERE card_id = %s", card), [(SEAT,)])


# ── F26 · what she is told does not change in this slice ──────────────────
class HerRepliesUnchanged(_Campus):
    def test_F26_her_replies_are_unchanged(self):
        """PROPERTY: slice one tells her nothing new: the text reply and the
        web answer are today's, byte for byte."""
        r = self.client.post("/webhooks/sms/inbound",
                             json={"from_number": "+12015550139",
                                   "body": "He is hitting me"})
        self.assertEqual(r.json(), {
            "reply": "Your report was received. If this is an emergency, "
                     "call 911 or campus safety now.",
            "disposition": "admitted", "emergency_redirect": False})
        w = self.client.post("/api/reports",
                             json={"reporter_ref": "w@example.edu",
                                   "content_text": "He is hitting me"}).json()
        self.assertEqual((w["disposition"], w["emergency_redirect"]),
                         ("admitted", False))
        self.assertEqual(sorted(w), sorted([
            "disposition", "card_id", "report_id", "appeal_id", "words", "mark",
            "emergency_redirect", "safety_line_elevated", "receipt",
            "render_token"]))


if __name__ == "__main__":
    unittest.main()
