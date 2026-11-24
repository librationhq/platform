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
measured from its `sent_at`, so a witness stands in elapsed time by moving
those stamps earlier through the test's owner connection
(`test_appeal_clock.py`'s precedent, #634). Nothing here waits on a wall
clock; the beat's own clock (`now`, `send_clock`) is passed in.

Every identity, campus, seat and number here is fictional.
"""
import json
import os
import pathlib
import sys
import threading
import unittest
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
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
        self._q("UPDATE spine.pages SET sent_at = sent_at - make_interval("
                "mins => %s), ack_deadline = ack_deadline - make_interval("
                "mins => %s) WHERE tenant_id = %s AND subject_kind = "
                "'unread_reports'", minutes, minutes, T1)

    def second_connection(self):
        """Another worker's connection to this class's database (the class
        built it in `setUpClass`), its campus set as the worker's is."""
        c = psycopg.connect(db_util.DSN, autocommit=True)
        with c.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        return c

    def beat(self, window=BUSINESS, conn=None):
        return worker.beat(conn or self.conn, tenant_id=T1, adapter=self.wire,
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


# ── F13 · at most one text per R; never absorbed into an old batch ────────
class OneTextPerR(_Campus):
    def test_F13_at_most_one_text_per_R_and_never_absorbed_into_an_old_batch(self):
        """PROPERTY: a card due while a page sent less than R ago stands is
        absorbed into it (no new text); after R a new batch and one new
        text carry every still-unopened card."""
        first = self.web(who="first@example.edu")
        self.age(first, M + 1)
        self.beat(BUSINESS)
        self.assertEqual(len(self.unread_texts()), 1)
        self.age_unread_pages(R - 20)
        second = self.web(who="second@example.edu")
        self.age(second, M + 1)
        self.beat(BUSINESS)
        pages = self.unread_pages()
        self.assertEqual(len(pages), 1, "a second page inside R")
        self.assertEqual(len(self.unread_texts()), 1, "a second text inside R")
        self.assertEqual(self.batch_cards(pages[0][1]), {first, second},
                         "the due card was not absorbed into the standing batch")
        self.age_unread_pages(21)
        third = self.web(who="third@example.edu")
        self.age(third, M + 1)
        self.beat(BUSINESS)
        pages = self.unread_pages()
        self.assertEqual(len(pages), 2)
        self.assertEqual(len(self.unread_texts()), 2)
        self.assertEqual(self.batch_cards(pages[1][1]), {first, second, third},
                         "a new batch must carry every still-unopened card")


# ── F11 · forty reports, one text ─────────────────────────────────────────
class FortyIsOneText(_Campus):
    def test_F11_forty_due_cards_are_one_text(self):
        """PROPERTY: every card due in one beat rides one page and one text
        (the door's cap admits 20 a minute per door, so 20 + 20)."""
        cards = [self.web(f"report {i}", who=f"m{i}@example.edu")
                 for i in range(20)]
        cards += [self.sms(f"text {i}", number=f"+120155501{i + 50:02d}")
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


# ── F5 · a seat's act on the card is an open; the open act itself ─────────
class SeatActsOpen(_Campus):
    def test_F5_a_seats_act_on_the_card_is_an_open(self):
        """PROPERTY: any act a witnessed seat seals on her card (here: the
        dispatcher's assignment) stops the clock, as the explicit open does;
        the open is sealed in the seat's name."""
        assigned, opened, untouched = (self.web(who=f"{n}@example.edu")
                                       for n in ("a", "b", "c"))
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{assigned}/assign",
                             json={"assignee_ref": OTHER_SEAT,
                                   "ack_minutes": 60})
        self.assertEqual(r.status_code, 200, r.text)
        r = self.client.post(f"/api/console/cards/{opened}/open", json={})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["opened_by"], SEAT)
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
        self.assertEqual(self.paged_cards(), {untouched},
                         "a card a seat acted on or opened was paged")

    def test_F5b_the_open_set_is_the_ledgers_seat_set_less_the_page_lane(self):
        """PROPERTY: what counts as a seat's act is the ledger's own seat
        classification (`console/ledger.py`), less the page lane's answers
        (an acknowledgment answers a page, it reads no report), never a
        list kept beside it; her own acts are never in it."""
        from packages.spine import unread
        from packages.spine.console import ledger
        self.assertEqual(
            unread.SEAT_OPEN_LITERALS,
            frozenset(l for l in ledger.SEAT_ACT_LITERALS
                      if not l.startswith("page.")))
        self.assertTrue(ledger.MEMBER_ACT_LITERALS.isdisjoint(
            unread.SEAT_OPEN_LITERALS))
        self.assertIn("card.opened", ledger.SEAT_ACT_LITERALS)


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
        self._sign_in()
        line = self.client.get("/api/console/unread")
        self.assertEqual(line.status_code, 200, line.text)
        self.assertEqual(line.json()["unpaged"], 1)
        self.assertIn("1 report", line.json()["line"])
        r = self.client.put("/api/console/oncall/roster",
                            json={"primary_ref": ONCALL,
                                  "primary_endpoint": ONCALL_EP})
        self.assertEqual(r.status_code, 200, r.text)
        self.beat(BUSINESS)
        self.assertEqual(self.paged_cards(), {card})
        self.assertEqual(len(self.unread_texts()), 1)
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
