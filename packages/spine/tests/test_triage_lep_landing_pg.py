"""Ruling 264 on a live PostgreSQL 18: a card in an uncertain language that
the machine has not read goes ahead of earlier ordinary cards on the console's
queue: from its arrival until U1, the step that reads the report, has answered,
and for good if it landed at its deadline. A card with a live emergency hold
goes ahead of every other card, whatever its first words were (#1810).

Every report enters by `POST /api/reports`, every card is landed or concluded by
the real `run_pipeline`, and every order is read from `GET /api/console/queue`.
The mind is a stub. While a card is held it has not answered, so the landing is
the only thing recorded about the pass; `_land` checks that, because an outage
sealed for the card would lift it by itself. No other ending here seals an
outage's cause. The monthly limit is reached by replacing the pipeline's question
to the meter (`test_spend.py` proves the meter), so no test spends the campus's
month for the others.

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

from packages.spine import appeal, worker  # noqa: E402
from packages.spine.api import app as app_mod  # noqa: E402
from packages.spine.api.session import SESSION_COOKIE, mint_token  # noqa: E402
from packages.spine.intake import damper  # noqa: E402
from packages.spine.store.envelope import shred_envelope  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.triage.order import triage_order  # noqa: E402
from packages.spine.understand import pipeline as P  # noqa: E402
from packages.spine.understand.contracts import STEPS  # noqa: E402

T1 = db_util.TENANT
LANDED = "understand.card_landed"
COMPLETED = "understand.pipeline_completed"
DEGRADED = "understand.pipeline_degraded"
#: U1's clean answer that sends the card to a person: nothing abstained.
NOT_CAMPUS = {"rationale": "fictional", "confidence": 0.9,
              "campus_relevant": False, "emergency_like": False,
              "person_implicating": False}
#: U1 read the report, and the pass goes on to the later steps.
READ = {**NOT_CAMPUS, "campus_relevant": True}
#: Off every step's contract: sealed `invalid_output`.
UNUSABLE = {}
#: The model declines in the contract's own shape.
HEDGED = {"abstained": True, "cause": "low_confidence"}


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
        # Every report here is admitted; the throttle is another test's subject.
        admission = mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 500})
        admission.start()
        cls.addClassCleanup(admission.stop)
        cls.conn = cls._connect()
        cls.addClassCleanup(cls.conn.close)
        operator_id = cls.conn.execute(
            "SELECT operator_id::text FROM spine.operators "
            "WHERE tenant_id = %s AND handle = 'dean-rivera'", (T1,)).fetchone()[0]
        cls.client = TestClient(
            app_mod.app, cookies={SESSION_COOKIE: mint_token(operator_id, T1)})
        cls.addClassCleanup(cls.client.close)

    @staticmethod
    def _connect():
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        return conn

    def setUp(self):
        # Longer than any hold below, so no step of a held pass abstains.
        budgets = mock.patch.dict(P.BUDGETS, {"first_progress_seconds": 25.0})
        budgets.start()
        self.addCleanup(budgets.stop)
        self.answer = threading.Event()
        self.passes, self.errors = [], []
        self.addCleanup(self._let_the_mind_answer)

    def _file(self, text):
        r = self.client.post("/api/reports", json={"content_text": text})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "admitted", r.text)
        return r.json()

    def _report(self, text):
        return self._file(text)["card_id"]

    def _alarm(self, filed, words):
        """An emergency written through the receipt of a report already read."""
        self._end_degraded(filed["card_id"], READ)
        r = self.client.post("/api/reports", json={
            "content_text": words, "appeal": {"receipt": filed["receipt"]}})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertTrue(r.json()["emergency_redirect"], r.text)
        self.assertEqual(self._overlay(filed), "engaged")
        return r.json()["appeal_id"]

    def _overlay(self, filed):
        return self.conn.execute(
            "SELECT overlay FROM spine.cards WHERE tenant_id = %s "
            "AND card_id = %s", (T1, filed["card_id"])).fetchone()[0]

    def _rendered(self, filed):
        """Her page showed the guidance."""
        r = self.client.post(
            f"/api/reports/{filed['report_id']}/deflection-rendered",
            json={"render_token": filed["render_token"]})
        self.assertEqual(r.status_code, 200, r.text)

    def _confirmed(self, filed):
        """A named person has her."""
        r = self.client.post(
            f"/api/console/cards/{filed['card_id']}/handoff-confirmed",
            json={"reason": "The fictional safety desk reached her"})
        self.assertEqual(r.status_code, 200, r.text)

    def _pass(self, card, call, prompts=None):
        with self._connect() as conn:
            P.run_pipeline(
                conn, tenant_id=T1, card_id=card, call=call,
                prompts=prompts or {s: f"stand-in prompt {s}" for s in STEPS},
                input_refs=["report:1"], taxonomy_release="issue-taxonomy/v0",
                model_for=lambda step: ("claude-haiku-4-5", "20251001"))

    def _state(self, card):
        with self._connect() as conn:
            base = conn.execute(
                "SELECT base FROM spine.cards WHERE tenant_id = %s "
                "AND card_id = %s", (T1, card)).fetchone()[0]
            words = conn.execute(
                "SELECT literal FROM spine.event_staging WHERE tenant_id = %s "
                "AND card_id = %s AND literal = ANY(%s) ORDER BY literal",
                (T1, card, [LANDED, COMPLETED, DEGRADED]),
            ).fetchall()
        return base, [w for (w,) in words]

    def _land(self, card):
        """Run the pass with a mind that has not answered, until the card's
        deadline puts it in front of an operator."""
        P.BUDGETS["card_landing_seconds"] = 0.2

        def held(step, prompt, on_progress):
            self.answer.wait(20)
            on_progress()
            return NOT_CAMPUS

        def run():
            try:
                self._pass(card, held)
            except BaseException as exc:  # noqa: BLE001 — asserted when joined
                self.errors.append(exc)

        thread = threading.Thread(target=run, daemon=True)
        self.passes.append(thread)
        thread.start()
        until = time.monotonic() + 10
        while (self._state(card)[0] != "triage_review"
               and time.monotonic() < until):
            time.sleep(0.05)
        self.assertEqual(self._state(card), ("triage_review", [LANDED]))

    def _answer(self, card, u1, later=HEDGED, prompts=None):
        """Run the pass to its end, long before the deadline. The later steps
        decline, which counts as an answer; three unusable ones would open the
        pass's own breaker, an outage's cause."""
        P.BUDGETS["card_landing_seconds"] = 60.0

        def prompt_answer(step, prompt, on_progress):
            on_progress()
            return u1 if step == "u1" else later

        self._pass(card, prompt_answer, prompts)

    def _conclude_in_time(self, card):
        self._answer(card, NOT_CAMPUS)
        self.assertEqual(self._state(card), ("triage_review", [COMPLETED]))

    def _end_degraded(self, card, u1):
        self._answer(card, u1)
        self.assertEqual(self._state(card), ("triage_review", [DEGRADED]))

    def _end_at_the_monthly_limit(self, card):
        with mock.patch.object(P, "spend_ceiling_reached", return_value=True):
            self._answer(card, READ)
        self.assertEqual(self._state(card), ("triage_review", [DEGRADED]))

    def _fail_at(self, card, failing):
        """The pass dies while the prompt of this step is being built."""
        def prompts(step, card_so_far):
            if step == failing:
                raise RuntimeError("fictional failure")
            return f"stand-in prompt {step}"

        with self.assertRaisesRegex(RuntimeError, "fictional failure"):
            self._answer(card, READ, prompts=prompts)

    def _end_on_an_error(self, card, failing):
        self._fail_at(card, failing)
        self.assertEqual(self._state(card), ("triage_review", [DEGRADED]))

    def _killed(self, card, at):
        """A killed process lands nothing: the card keeps only the rows of the
        steps before this one, and the worker runs it again."""
        with mock.patch.object(P, "_land_for_a_human"):
            self._fail_at(card, at)
        self.assertEqual(self._state(card), ("understanding", []))

    def _erase(self, card):
        """Her words are destroyed before any pass, so the worker starts none."""
        dek = self.conn.execute(
            "SELECT dek_id::text FROM spine.dek_registry WHERE tenant_id = %s "
            "AND card_id = %s", (T1, card)).fetchone()[0]
        shred_envelope(self.conn, tenant_id=T1, dek_id=dek)

    def _stand_down(self, mode_id):
        r = self.client.post(f"/api/console/send-posture/serious-event/{mode_id}/stand-down",
                             json={"reason": "The fictional drill is over"})
        self.assertEqual(r.status_code, 200, r.text)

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

    def test_a_lep_card_whose_pass_ended_unread_goes_ahead(self):
        endings = {
            "limit": self._end_at_the_monthly_limit,
            "error": lambda card: self._end_on_an_error(card, "u1"),
            "unusable": lambda card: self._end_degraded(card, UNUSABLE),
            "hedged": lambda card: self._end_degraded(card, HEDGED),
        }
        ordinary = {
            "limit": self._report("The clock in room 14 is ten minutes slow."),
            "error": self._report("The bench by the west path has a loose board."),
            "unusable": self._report("The blinds in room 21 do not close."),
            "hedged": self._report("The vending machine on the first floor is empty."),
        }
        lep = {
            "limit": self._report("La luz del pasillo no funciona desde ayer."),
            "error": self._report("El ascensor del edificio no sube al tercer piso."),
            "unusable": self._report("La fuente del patio no tiene agua."),
            "hedged": self._report("La silla de la biblioteca está rota."),
        }
        emergency = self._report("There is smoke in the stairwell of Birch Hall.")
        for name, end in endings.items():
            end(ordinary[name])
            end(lep[name])
        self._end_at_the_monthly_limit(emergency)
        self.assertEqual(
            self._queue(emergency=emergency,
                        **{f"ordinary_{n}": c for n, c in ordinary.items()},
                        **{f"lep_{n}": c for n, c in lep.items()}),
            [("emergency", "tripwire_lexicon", 1, False)]
            + [(f"lep_{n}", "lep_low_confidence", 2, True) for n in endings]
            + [(f"ordinary_{n}", "normal", 3, False) for n in endings])

    def test_a_lep_card_that_no_pass_has_read_yet_goes_ahead(self):
        cards = {
            "ordinary_waiting": self._report("The lamp on desk 5 of the library flickers."),
            "ordinary_killed": self._report("The coat hooks in room 17 are loose."),
            "lep_waiting": self._report("La máquina de café no funciona."),
            "lep_killed": self._report("El reloj del pasillo está parado."),
            "lep_erased": self._report("La lámpara de la escalera parpadea."),
        }
        self._erase(cards["lep_erased"])
        self._killed(cards["ordinary_killed"], "u1")
        self._killed(cards["lep_killed"], "u1")
        expected = [("lep_waiting", "lep_low_confidence", 2, True),
                    ("lep_killed", "lep_low_confidence", 2, True),
                    ("lep_erased", "lep_low_confidence", 2, True),
                    ("ordinary_waiting", "normal", 3, False),
                    ("ordinary_killed", "normal", 3, False)]
        self.assertEqual(self._queue(**cards), expected)

        # Serious-event mode suspends the machine: the worker's own round reads
        # no report, and the order stands.
        r = self.client.post("/api/console/send-posture/serious-event/activate",
                             json={"reason": "Fictional drill on Cedar Hall", "ttl_minutes": 30})
        self.assertEqual(r.status_code, 200, r.text)
        self.addCleanup(self._stand_down, r.json()["episodes"][0]["mode_id"])
        with self._connect() as conn:
            now = conn.execute("SELECT clock_timestamp()").fetchone()[0]
            told = worker._understand(conn, tenant_id=T1, understanding=None, now=now)
        self.assertIsNotNone(told.get("suspended_by_serious_event_mode"), told)
        self.assertEqual(self._state(cards["lep_waiting"]), ("received", []))
        self.assertEqual(self._queue(**cards), expected)

        # Once U1 has read a card it takes its ordinary place.
        self._end_degraded(cards["lep_waiting"], READ)
        self.assertEqual(self._queue(**cards),
                         [*expected[1:], ("lep_waiting", "lep_low_confidence", 3, False)])

    def test_a_lep_card_that_was_read_stays_in_arrival_order(self):
        cards = {
            "ordinary": self._report("The printer in room 30 is out of paper."),
            "later_steps_hedged": self._report("La puerta del baño no cierra bien."),
            "error_after_u1": self._report("El grifo de la cocina no cierra."),
            "killed_after_u1": self._report("La mesa del comedor está rota."),
        }
        self._end_at_the_monthly_limit(cards["ordinary"])
        self._end_degraded(cards["later_steps_hedged"], READ)
        self._end_on_an_error(cards["error_after_u1"], "u2")
        self._killed(cards["killed_after_u1"], "u2")
        self.assertEqual(
            self._queue(**cards),
            [(name, "normal" if name == "ordinary" else "lep_low_confidence", 3, False)
             for name in cards])

    def test_a_pass_that_did_not_read_counts_after_a_killed_one_that_did(self):
        cards = {
            "ordinary": self._report("The door sign of room 8 has fallen off."),
            "lep": self._report("La pantalla del aula no se enciende."),
        }
        for card in cards.values():
            self._killed(card, "u2")
            self._end_at_the_monthly_limit(card)
        self.assertEqual(self._queue(**cards),
                         [("lep", "lep_low_confidence", 2, True),
                          ("ordinary", "normal", 3, False)])

    def test_a_live_emergency_stands_first_until_a_person_confirms_the_handoff(self):
        taken_over = self._file("There is smoke in the boiler room of Loop Hall.")
        self._end_at_the_monthly_limit(taken_over["card_id"])
        self._rendered(taken_over)
        self._confirmed(taken_over)
        ordinary = self._report("The tap in room 19 of Loop Hall drips.")
        hers = self._file("The lift in Loop Hall stops between floors sometimes.")
        appeal_id = self._alarm(hers, "Someone is trapped in the Loop Hall lift right now.")
        cards = {
            "taken_over": taken_over["card_id"],
            "ordinary": ordinary,
            "hers": hers["card_id"],
            "lep": self._report("La lámpara de la entrada no enciende."),
            "words": self._report("There is smoke in the kitchen of Loop Hall."),
        }
        words = ("words", "tripwire_lexicon", 1, False)
        rest = [("taken_over", "tripwire_lexicon", 1, False),
                ("lep", "lep_low_confidence", 2, True),
                ("ordinary", "normal", 3, False)]
        live = [("hers", "normal", 1, False), words, *rest]
        self.assertEqual(self._queue(**cards), live)

        def listed():
            return [(c["card_id"], c["tier"], c["floored"])
                    for c in triage_order(self.conn, tenant_id=T1)
                    if c["card_id"] in (hers["card_id"], taken_over["card_id"])]
        both = [(filed["card_id"], "tripwire_lexicon", False) for filed in (hers, taken_over)]
        self.assertEqual(listed(), both)

        # Her appeal is answered too. The hold is live.
        self._rendered(hers)
        holder = self.conn.execute(
            "SELECT routed_to FROM spine.appeals WHERE tenant_id = %s "
            "AND appeal_id = %s", (T1, appeal_id)).fetchone()[0]
        appeal.answer_appeal(self.conn, tenant_id=T1, appeal_id=appeal_id,
                             by=holder, outcome="covered",
                             reason="The fictional record was checked")
        self.assertEqual(self._overlay(hers), "contact_attempted")
        self.assertEqual(self._queue(**cards), live)
        self.assertEqual(listed(), both)

        # What is left is the report of her first words.
        self._confirmed(hers)
        self.assertEqual(self._queue(**cards),
                         [words, *rest, ("hers", "normal", 3, False)])

    def test_a_live_emergency_is_on_the_page_behind_200_older_ordinary_cards(self):
        older = [self._report(f"The lamp on shelf {n} of the archive flickers.")
                 for n in range(200)]
        # Closed again, so the other tests' cards stay on the page of 200.
        self.addCleanup(
            self.conn.execute, "UPDATE spine.cards SET base = 'closed_not_campus' "
            "WHERE tenant_id = %s AND card_id = ANY(%s::uuid[])", (T1, older))
        hers = self._file("The lift in Cedar Hall is slow in the mornings.")
        self._alarm(hers, "Someone is trapped in the Cedar Hall lift right now.")
        self.assertEqual(
            self._queue(lep=self._report("La alfombra de la sala está mojada."),
                        words=self._report("There is smoke in the archive of Cedar Hall."),
                        hers=hers["card_id"]),
            [("hers", "normal", 1, False),
             ("words", "tripwire_lexicon", 1, False),
             ("lep", "lep_low_confidence", 2, True)])


if __name__ == "__main__":
    unittest.main()
