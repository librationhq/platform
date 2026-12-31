"""#1484: `GET /api/console/queue` goes on after the last card shown, so a card beyond the first page
can be reached. Driven through the route by a signed-in seat of a fictional campus."""
import json
import os
import pathlib
import sys
import threading
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.api import app as api  # noqa: E402
from packages.spine.api.session import SESSION_COOKIE  # noqa: E402
from packages.spine.console import queue  # noqa: E402
from packages.spine.console.queue import read_queue  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.test_console_2529_2530_2531_ledger_queue_pg import (  # noqa: E402
    _RecordingPGConn)

SEAT, PW = "queue-desk", "fictional-queue-password"
QUEUE = "/api/console/queue"
CARDS = 230


def after(row):
    return {"after_rank": 0 if row["overlay"] in ("engaged", "contact_attempted") else row["intake_rank"],
            "after_created_at": row["card_created_at"],
            "after_card_id": row["card_id"]}


def ids(page):
    return [row["card_id"] for row in page["rows"]]


class TheQueueGoesOnAfterItsFirstPage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        self.tenant = str(uuid.uuid4())
        self.enterContext(mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": db_util.DSN, "SPINE_TENANT_ID": self.tenant,
            "SPINE_SESSION_SECRET": "fictional-queue-secret"}))
        self.conn.execute("INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                          "VALUES (%s, %s, 'Queue College (synthetic)', true)",
                          (self.tenant, f"queue-{self.tenant}"))
        self.conn.execute("SELECT set_config('app.tenant_id', %s, false)", (self.tenant,))
        self.conn.execute("INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                          "VALUES (%s, %s, 'Queue Desk', crypt(%s, gen_salt('bf')))",
                          (self.tenant, SEAT, PW))
        # Oldest first, as the queue shows them. The very last one is shielded.
        self.cards = [self._card(f"Lamp {n} is out", minutes_ago=CARDS - n,
                                 shield="elevated" if n == CARDS - 1 else "default")
                      for n in range(CARDS)]
        from fastapi.testclient import TestClient
        self.client = TestClient(api.app)
        r = self.client.post("/api/console/session/login", json={"handle": SEAT, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

    def _card(self, words, *, minutes_ago=0, priority="normal", shield="default"):
        with self.conn.transaction():
            card = self.conn.execute(
                "INSERT INTO spine.cards (tenant_id, created_at) VALUES "
                "(%s, now() - make_interval(mins => %s)) RETURNING card_id::text",
                (self.tenant, minutes_ago)).fetchone()[0]
            self._report(card, words, priority, shield)
        return card

    def _report(self, card, words, priority, shield="default"):
        self.conn.execute("INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                          "verification_tier, shield_level, content_text, provenance, intake_priority) "
                          "VALUES (%s, %s, 'member_web', 'unverified', %s, %s, '{}', %s)",
                          (self.tenant, card, shield, words, priority))

    def _alarm(self):
        return self._card("There is smoke in the stairwell", priority="tripwire_lexicon")

    def _emergency_words(self, cards):
        for card in cards:
            self._report(card, "There is smoke here", "tripwire_lexicon")

    def _overlay(self, state, cards):
        self.conn.execute("UPDATE spine.cards SET overlay = %s WHERE tenant_id = %s "
                          "AND card_id = ANY(%s::uuid[])", (state, self.tenant, cards))

    def _page(self, **params):
        r = self.client.get(QUEUE, params=params)
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def _sealed_pages(self):
        return [sorted(payload["subjects"].get("card", [])) for (payload,) in self.conn.execute(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
            "AND payload->>'route' = %s ORDER BY created_at",
            (self.tenant, f"GET {QUEUE}")).fetchall()]

    def test_the_second_page_follows_the_first_as_a_page_of_its_own(self):
        first = self._page()
        self.assertEqual((ids(first), first["total"]), (self.cards[:200], CARDS))
        second = self._page(**after(first["rows"][-1]))
        self.assertEqual((ids(second), second["total"]), (self.cards[200:], CARDS - 200))
        self.assertEqual((second["rows"][-1]["content_withheld"], second["rows"][-1]["content_text"]),
                         (True, None), "the shield does not hold on a later page")
        end = self._page(**after(second["rows"][-1]))
        self.assertEqual((end["rows"], end["total"], sorted(end["ahead"])),
                         ([], 0, sorted(self.cards)))
        self.assertEqual(self._sealed_pages(),
                         [sorted(ids(page)) for page in (first, second, end)],
                         "each page served is one access record of the cards on it")

    def test_a_later_page_names_what_came_or_rose_ahead_and_not_what_closed_or_fell(self):
        shown = ids(first := self._page())
        place = after(first["rows"][-1])

        def missing():
            return sorted(set(self._page(**place)["ahead"]) - set(shown))
        self.assertEqual(missing(), [], "nothing happened")
        self.conn.execute("UPDATE spine.cards SET base = 'closed_not_campus' "
                          "WHERE tenant_id = %s AND card_id = %s", (self.tenant, shown[0]))
        self.assertEqual(missing(), [], "one of hers was closed")
        self.conn.execute("UPDATE spine.cards SET created_at = now() "
                          "WHERE tenant_id = %s AND card_id = %s", (self.tenant, shown[1]))
        self.assertEqual(missing(), [], "one of hers fell to the end")
        rose = self.cards[210]
        self._report(rose, "Now there is smoke here too", "tripwire_lexicon")
        self.assertEqual(missing(), [rose], "a card she has not seen rose")
        came = self._alarm()
        self.assertEqual(missing(), sorted([rose, came]), "all four at once")
        page = self._page(**place)
        self.assertIn(shown[1], ids(page))
        self.assertEqual(len(page["ahead"]) + page["total"], CARDS, "closed one, came one")

    def test_an_emergency_that_begins_between_two_pages_is_on_the_second(self):
        cards = self.cards
        self._emergency_words(cards[1:210])
        self._overlay("engaged", cards[209:210])
        first = self._page()
        self.assertEqual(ids(first), [cards[209], *cards[1:200]])
        self.assertEqual({row["intake_rank"] for row in first["rows"]}, {1})
        # One is older than her place, one is behind it in rank 1, one is ordinary.
        self._overlay("engaged", [cards[0], cards[205], cards[220]])
        second = self._page(**after(first["rows"][-1]))
        self.assertEqual([card for card in ids(second) if card not in ids(first)],
                         [cards[0], cards[205], cards[220], *cards[200:205], *cards[206:209],
                          *cards[210:220], *cards[221:]])
        self.assertEqual(set(second["ahead"]) - set(ids(first)), set())
        self.assertEqual(len(second["ahead"]) + second["total"], CARDS)

    def test_after_a_page_of_running_emergencies_the_older_cards_behind_them_come(self):
        cards = self.cards
        self._emergency_words(cards[:210])
        self._overlay("handoff_confirmed", cards[:5])
        self._overlay("engaged", cards[5:210])
        first = self._page()
        self.assertEqual(ids(first), cards[5:205])
        self._overlay("handoff_confirmed", cards[204:205])
        second = self._page(**after(first["rows"][-1]))
        self.assertEqual([card for card in ids(second) if card not in ids(first)],
                         [*cards[205:210], *cards[:5], *cards[210:]])
        self.assertEqual((second["ahead"], second["total"]), ([], CARDS))

    def test_a_place_in_the_order_of_arrival_loses_no_card(self):
        """Such a place was given out before running emergencies stood first."""
        cards = self.cards
        self._emergency_words(cards[:210])
        self._overlay("engaged", [cards[199], cards[204]])
        came = self.conn.execute("SELECT created_at FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                                 (self.tenant, cards[199])).fetchone()[0]
        page = self._page(after_rank=1, after_created_at=came.isoformat(), after_card_id=cards[199])
        self.assertEqual(sorted(set(ids(page)) - set(cards[:200])), sorted(cards[200:]))
        self.assertEqual(set(page["ahead"]) - set(cards[:200]), set())
        self.assertEqual(len(page["ahead"]) + page["total"], CARDS)

    def test_running_emergencies_that_come_again_keep_no_other_card_from_the_page(self):
        cards = self.cards
        self._emergency_words(cards[:12])
        self._overlay("engaged", cards[6:11])
        shown, place = [], None
        while len(shown) < 20:
            page = read_queue(self.conn, tenant_id=self.tenant, limit=4, after=place)
            new = [row.card_id for row in page.rows if row.card_id not in shown]
            self.assertGreaterEqual(len(new), 4, "she pressed for cards she has")
            shown, place = shown + new, page.rows[-1]
            self.assertEqual(page.total - len(page.rows), CARDS - len(shown))
        self.assertEqual(shown[:20], [*cards[6:11], *cards[:6], *cards[11:20]])

    def test_a_page_has_a_bound_and_every_card_comes(self):
        cards, pages, place = self.cards, [], None
        self._emergency_words(cards[:55])
        self._overlay("handoff_confirmed", cards[:5])
        self._overlay("engaged", cards[5:55])
        self.enterContext(mock.patch.object(queue, "_MOST_ROWS", 40, create=True))
        for _ in range(12):
            page = read_queue(self.conn, tenant_id=self.tenant, limit=20, after=place)
            pages.append([row.card_id for row in page.rows])
            self.assertEqual(len(page.ahead or []) + page.total, CARDS)
            place = page.rows[-1]
        self.assertEqual(page.total, len(page.rows), "nothing is left behind the last page")
        order = [*cards[5:55], *cards[:5], *cards[55:]]
        # On the second page the first 20 come again; from then on the last 20 up to her place.
        self.assertEqual(pages, [order[:20], order[:40], order[20:60],
                                 *(order[30:50] + order[n:n + 20] for n in range(60, CARDS, 20))])

    def test_with_more_than_the_bound_running_a_new_one_is_drawn_or_named(self):
        cards, shown, place = self.cards, [], None
        self._emergency_words(cards[1:51])
        self._overlay("engaged", cards[1:51])
        self.enterContext(mock.patch.object(queue, "_MOST_ROWS", 40, create=True))

        def press():
            nonlocal place
            page = read_queue(self.conn, tenant_id=self.tenant, limit=20, after=place)
            shown.extend(row.card_id for row in page.rows if row.card_id not in shown)
            self.assertEqual(len(page.ahead or []) + page.total, CARDS)
            place = page.rows[-1]
            return [card for card in page.ahead or [] if card not in shown]
        for _ in range(2):
            self.assertEqual(press(), [])
        self._overlay("engaged", [cards[0]])
        self.assertEqual(press(), [cards[0]], "it arrived before all of them")
        self._overlay("engaged", [cards[200]])
        self.assertEqual(press(), [cards[0]])
        self.assertIn(cards[200], shown, "it arrived after all of them")
        self._overlay("handoff_confirmed", cards[1:51])
        self.assertEqual(press(), [])
        self.assertIn(cards[0], shown)

    def test_the_cards_and_what_stands_ahead_of_them_are_one_snapshot(self):
        place = after(self._page()["rows"][-1])
        real, landed = api.read_queue, []

        def between(sql):
            if "console.queue" in sql and not landed:
                landed.extend([self._alarm(), self._card("The last lamp is out")])
        with mock.patch.object(api, "read_queue", side_effect=lambda conn, **asked: real(
                _RecordingPGConn(conn, after_execute=between), **asked)):
            page = self._page(**place)
        self.assertEqual((len(page["ahead"]), page["total"]), (200, CARDS - 200))
        alarm, lamp = landed
        self.assertIn(alarm, self._page(**place)["ahead"])
        self.assertIn(lamp, ids(self._page(**place)))

    def test_the_banner_of_a_later_page_speaks_of_the_whole_queue(self):
        place = after(self._page()["rows"][-1])
        self.assertIsNone(self._page(**place)["assist_banner"])
        self.conn.execute("INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES "
                          "(%s, %s, 'understand.pipeline_degraded', %s)",
                          (self.tenant, self.cards[5], json.dumps({
                              "cause": ["hard_timeout"], "steps_degraded": ["u1"], "gated_at_u1": False,
                              "_actor": {"type": "system_job", "ref": "understand.pipeline"}})))
        self.assertEqual(self._page(**place)["assist_banner"], self._page()["assist_banner"])
        self.assertIsNotNone(self._page(**place)["assist_banner"])

    def test_a_place_no_card_can_have_is_refused_and_nothing_is_read(self):
        last = after(self._page()["rows"][-1])
        for wrong in ({"after_rank": "first"}, {"after_rank": 2**31}, {"after_rank": None},
                      {"after_created_at": "yesterday"}, {"after_created_at": None},
                      {"after_created_at": "2026-08-01T04:00:00"},
                      {"after_created_at": "0001-01-01T00:00:00+01:00"},
                      {"after_card_id": "card-1"}, {"after_card_id": None}):
            with self.subTest(wrong=wrong):
                asked = {k: v for k, v in (last | wrong).items() if v is not None}
                self.assertEqual(self.client.get(QUEUE, params=asked).status_code, 422)
        self.assertEqual(len(self._sealed_pages()), 1)

    def test_a_later_page_needs_the_seat_too(self):
        last = after(self._page()["rows"][-1])
        self.client.cookies.delete(SESSION_COOKIE)
        self.assertEqual(self.client.get(QUEUE, params=last).status_code, 401)

    def test_only_the_question_for_more_cards_ends_by_its_time_limit(self):
        last = after(self._page()["rows"][-1])
        with (mock.patch.object(api, "NEXT_PAGE_STATEMENT_TIMEOUT", "200ms"),
              psycopg.connect(db_util.DSN) as holder):
            holder.execute("LOCK TABLE spine.cards IN ACCESS EXCLUSIVE MODE")
            self.assertEqual(self.client.get(QUEUE, params=last).status_code, 503)
            free = threading.Timer(1, holder.rollback)
            free.start()
            self.assertEqual(len(self._page()["rows"]), 200, "the first page has a limit now")
            free.join()
        self.assertEqual(ids(self._page(**last)), self.cards[200:], "she cannot ask again")


if __name__ == "__main__":
    unittest.main()
