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
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.test_console_2529_2530_2531_ledger_queue_pg import (  # noqa: E402
    _RecordingPGConn)

SEAT, PW = "queue-desk", "fictional-queue-password"
QUEUE = "/api/console/queue"
CARDS = 230


def after(row):
    return {"after_rank": row["intake_rank"],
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

    def test_the_cards_and_what_stands_ahead_of_them_are_one_snapshot(self):
        place = after(self._page()["rows"][-1])
        real, landed = api.read_queue, []

        def between(sql):
            if "total_matching" in sql:
                landed.append(self._alarm())
        with mock.patch.object(api, "read_queue", side_effect=lambda conn, **asked: real(
                _RecordingPGConn(conn, after_execute=between), **asked)):
            page = self._page(**place)
        self.assertEqual(len(landed), 1)
        self.assertEqual((len(page["ahead"]), page["total"]), (200, CARDS - 200))
        self.assertIn(landed[0], self._page(**place)["ahead"])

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
