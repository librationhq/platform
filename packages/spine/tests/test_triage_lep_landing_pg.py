"""Ruling 264 on a live PostgreSQL 18: a card in an uncertain language that
lands at its deadline goes ahead of earlier ordinary cards on the console's
queue.

Every report enters by `POST /api/reports`, every card is landed or concluded by
the real `run_pipeline`, and every order is read from `GET /api/console/queue`.
The mind is a stub. While a card is held it has not answered, so the landing is
the only thing recorded about the pass; `_land` checks that, because an outage
sealed for the card would lift it by itself.

Fictional data only.
"""
from __future__ import annotations

import os
import pathlib
import sys
import threading
import time
import unittest
from unittest import mock

import psycopg
from fastapi.testclient import TestClient

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.api import app as app_mod  # noqa: E402
from packages.spine.api.session import SESSION_COOKIE, mint_token  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.triage.order import triage_order  # noqa: E402
from packages.spine.understand import pipeline as P  # noqa: E402
from packages.spine.understand.contracts import STEPS  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-000000000264"
LANDED = "understand.card_landed"
COMPLETED = "understand.pipeline_completed"
#: U1's clean answer that sends the card to a person: nothing abstained.
NOT_CAMPUS = {"rationale": "fictional", "confidence": 0.9,
              "campus_relevant": False, "emergency_like": False,
              "person_implicating": False}


class LandedLepCardPgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": db_util.DSN, "SPINE_TENANT_ID": T1,
            "SPINE_SESSION_SECRET": "fictional-ruling-264-secret"})
        env.start()
        cls.addClassCleanup(env.stop)
        cls.conn = cls._connect(T1)
        cls.addClassCleanup(cls.conn.close)
        operator_id = cls.conn.execute(
            "SELECT operator_id::text FROM spine.operators "
            "WHERE tenant_id = %s AND handle = 'dean-rivera'", (T1,)).fetchone()[0]
        cls.client = TestClient(
            app_mod.app, cookies={SESSION_COOKIE: mint_token(operator_id, T1)})
        cls.addClassCleanup(cls.client.close)

    @staticmethod
    def _connect(tenant):
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
        return conn

    def setUp(self):
        # Longer than any hold below, so no step of a held pass abstains.
        budgets = mock.patch.dict(P.BUDGETS, {"first_progress_seconds": 25.0})
        budgets.start()
        self.addCleanup(budgets.stop)
        self.answer = threading.Event()
        self.passes, self.errors = [], []
        self.addCleanup(self._let_the_mind_answer)

    def _report(self, text, tenant=T1):
        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": tenant}):
            r = self.client.post("/api/reports", json={"content_text": text})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "admitted", r.text)
        return r.json()["card_id"]

    def _pass(self, card, call, tenant):
        with self._connect(tenant) as conn:
            P.run_pipeline(
                conn, tenant_id=tenant, card_id=card, call=call,
                prompts={s: f"stand-in prompt {s}" for s in STEPS},
                input_refs=["report:1"], taxonomy_release="issue-taxonomy/v0",
                model_for=lambda step: ("claude-haiku-4-5", "20251001"))

    def _state(self, card, tenant=T1):
        with self._connect(tenant) as conn:
            base = conn.execute(
                "SELECT base FROM spine.cards WHERE tenant_id = %s "
                "AND card_id = %s", (tenant, card)).fetchone()[0]
            words = conn.execute(
                "SELECT literal FROM spine.event_staging WHERE tenant_id = %s "
                "AND card_id = %s AND literal = ANY(%s) ORDER BY literal",
                (tenant, card, [LANDED, COMPLETED, "understand.pipeline_degraded"]),
            ).fetchall()
        return base, [w for (w,) in words]

    def _land(self, card, tenant=T1):
        """Run the pass with a mind that has not answered, until the card's
        deadline puts it in front of an operator."""
        P.BUDGETS["card_landing_seconds"] = 0.2

        def held(step, prompt, on_progress):
            self.answer.wait(20)
            on_progress()
            return NOT_CAMPUS

        def run():
            try:
                self._pass(card, held, tenant)
            except BaseException as exc:  # noqa: BLE001 — asserted when joined
                self.errors.append(exc)

        thread = threading.Thread(target=run, daemon=True)
        self.passes.append(thread)
        thread.start()
        until = time.monotonic() + 10
        while (self._state(card, tenant)[0] != "triage_review"
               and time.monotonic() < until):
            time.sleep(0.05)
        self.assertEqual(self._state(card, tenant), ("triage_review", [LANDED]))

    def _conclude_in_time(self, card):
        P.BUDGETS["card_landing_seconds"] = 60.0

        def prompt_answer(step, prompt, on_progress):
            on_progress()
            return NOT_CAMPUS

        self._pass(card, prompt_answer, T1)
        self.assertEqual(self._state(card), ("triage_review", [COMPLETED]))

    def _let_the_mind_answer(self):
        self.answer.set()
        for thread in self.passes:
            thread.join(30)
            self.assertFalse(thread.is_alive(), "a pass did not end")
        self.assertEqual(self.errors, [])

    def _queue(self, **cards):
        """(name, intake tier, rank, lifted) of these cards, in queue order."""
        r = self.client.get("/api/console/queue")
        self.assertEqual(r.status_code, 200, r.text)
        names = {card: name for name, card in cards.items()}
        return [(names[row["card_id"]], row["intake_priority"],
                 row["intake_rank"], row["floored"])
                for row in r.json()["rows"] if row["card_id"] in names]

    def test_a_landed_lep_card_goes_ahead_of_an_earlier_ordinary_card(self):
        cards = {
            "ordinary": self._report("The light at the north ramp of Cedar Hall is out."),
            "lep": self._report("La puerta automática no abre y nadie puede entrar."),
            "emergency": self._report("There is smoke at the north entrance of Cedar Hall."),
        }
        for card in cards.values():
            self._land(card)
        expected = [("emergency", "tripwire_lexicon", 1, False),
                    ("lep", "lep_low_confidence", 2, True),
                    ("ordinary", "normal", 3, False)]
        self.assertEqual(self._queue(**cards), expected)
        listed = [c["card_id"] for c in triage_order(self.conn, tenant_id=T1)
                  if c["card_id"] in cards.values()]
        self.assertEqual(listed, [cards[name] for name, *_ in expected])

        # The operator already has the card: a clean conclusion moves nothing.
        self._let_the_mind_answer()
        self.assertEqual(self._state(cards["lep"]),
                         ("triage_review", [LANDED, COMPLETED]))
        self.assertEqual(self._queue(**cards), expected)

    def test_ordinary_landings_stay_in_arrival_order(self):
        cards = {
            "first": self._report("The light at the south ramp of Cedar Hall is out."),
            "second": self._report("The handle on the door of room 12 is loose."),
            "third": self._report("The water fountain on the second floor is dry."),
        }
        self._land(cards["first"])
        self._conclude_in_time(cards["second"])
        self._land(cards["third"])
        self.assertEqual(self._queue(**cards),
                         [(name, "normal", 3, False) for name in cards])

    def test_a_lep_card_that_did_not_land_stays_in_arrival_order(self):
        cards = {
            "ordinary": self._report("The light at the east ramp of Cedar Hall is out."),
            "lep": self._report("La ventana del segundo piso no cierra bien."),
        }
        self._land(cards["ordinary"])
        self._conclude_in_time(cards["lep"])
        self.assertEqual(self._queue(**cards),
                         [("ordinary", "normal", 3, False),
                          ("lep", "lep_low_confidence", 3, False)])

    def test_a_landing_on_another_campus_moves_nothing_here(self):
        self.conn.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
            "VALUES (%s, 'fictional-264-other', 'Fictional 264 Campus', true)", (T2,))
        here = {
            "ordinary": self._report("The light at the west ramp of Cedar Hall is out."),
            "lep": self._report("La lámpara del pasillo norte no funciona."),
        }
        for card in here.values():
            self._conclude_in_time(card)
        there = self._report("El ascensor de la biblioteca no funciona hoy.", T2)
        self._land(there, T2)
        self.assertEqual(self._queue(there=there, **here),
                         [("ordinary", "normal", 3, False),
                          ("lep", "lep_low_confidence", 3, False)])


if __name__ == "__main__":
    unittest.main()
