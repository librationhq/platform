"""A LATE DRAFT ASKS THE RECORD FOR A PERSON'S CLAIMS ONCE, NOT AT EVERY PASS.

A card that a person carried out of triage lost its draft, and `_redraft_owed`
comes back to it at every pass, also while somebody holds it or no sentence
fits it. No index finds a sealed event by its card, so asking the record for
the person's claims costs a walk over all of it: the older the campus, the
later the next pass begins for everybody.

Fictional data only.
"""
import contextlib
import json
import time
import unittest
from unittest import mock

import psycopg

from packages.spine import worker
from packages.spine.notify import draft
from packages.spine.notify.templates import NoLawfulTemplate
from packages.spine.store.fold import fold_staging
from packages.spine.tests import db_util
from packages.spine.tests import test_living_loop as loop
from packages.spine.tests import test_owed_draft_is_found_again_pg as owed
from packages.spine.triage.ratify import ratify

T1, SEAT, LOST = owed.T1, owed.SEAT, owed.A_PASSING_ERROR


class LateDraftAsksOncePgTest(owed.Campus, unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls._open()

    def setUp(self):
        super().setUp()
        self.enterContext(mock.patch.object(
            worker, "_undisturbed_since", time.monotonic() - 9999))

    def _fold(self):
        return fold_staging(self.conn, tenant_id=T1)["sealed"]

    @contextlib.contextmanager
    def _held(self, *cards):
        with psycopg.connect(db_util.DSN) as other:
            other.execute("SELECT 1 FROM spine.cards WHERE card_id = "
                          "ANY(%s::uuid[]) FOR UPDATE", (list(cards),))
            yield

    def _step(self):
        return worker._redraft_owed(self.worker, tenant_id=T1, now=loop.NOW)

    def _read_by_a_step(self):
        """What the late step answers, and how many rows of the sealed record
        it read, once the sessions have handed in their counts."""
        def so_far():
            for conn in (self.conn, self.worker):
                conn.execute("SELECT pg_stat_force_next_flush()")
            return self._sql(
                "SELECT seq_tup_read + idx_tup_fetch FROM "
                "pg_stat_user_tables WHERE relid = 'spine.events'::regclass"
            )[0][0]
        before = so_far()
        return self._step(), so_far() - before

    def test_only_the_first_late_try_of_a_worker_walks_the_record(self):
        """Two cards with a class each; the draft keeps it."""
        self._sql(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) SELECT %s, gen_random_uuid(), 'claim.ratified', %s "
            "FROM generate_series(1, 300)", T1, json.dumps({
                "urgency": "routine",
                "_actor": {"type": "human", "ref": SEAT}}))
        cards = {self._ratified("critical", True): ("critical", True),
                 self._ratified("routine", False): ("routine", False)}
        with mock.patch.object(worker, "_redraft_owed", return_value={}), \
                mock.patch.object(draft, "compose_notice", side_effect=LOST):
            self._pass()
        self._fold()
        record = self._sql("SELECT count(*) FROM spine.events "
                           "WHERE tenant_id = %s", T1)[0][0]
        self.assertGreater(record, 300)

        read = {}
        with self._held(*cards):
            out, first = self._read_by_a_step()
            self.assertEqual(sorted(out["held"]), sorted(cards))
            self.assertGreaterEqual(first, record, "what this test counts")
            out, read["held"] = self._read_by_a_step()
            self.assertEqual(sorted(out["held"]), sorted(cards))
        with mock.patch.object(worker, "select_and_fill",
                               side_effect=NoLawfulTemplate("none")):
            out, read["no words"] = self._read_by_a_step()
        self.assertEqual(sorted(f["card_id"] for f in out["failures"]),
                         sorted(cards))
        out, read["drafted"] = self._read_by_a_step()
        self.assertEqual({card: [d[1:3] for d in self._drafts(card)]
                          for card in cards},
                         {card: [said] for card, said in cards.items()}, out)
        self.assertLess(max(read.values()), record,
                        f"rows of the record read by one late step: {read}")

    def test_it_asks_again_when_the_card_has_come_further(self):
        """A second confirmation still waits for the fold at one late try and
        is sealed at the next: its class and its place count from then on."""
        card = self._ratified("critical", True)
        self._fold()
        real = worker._route_ratified

        def route(conn, **how):
            ratify(self.conn, tenant_id=T1, card_id=card,
                   issue_class="utility.electric_power", entity_ref=loop.ANNEX,
                   urgency="elevated", safety_adjacent=False, actor_ref=SEAT,
                   reason="it is the annex, and less than we thought")
            return real(conn, **how)
        with mock.patch.object(worker, "_route_ratified", route), \
                mock.patch.object(worker, "_redraft_owed", return_value={}), \
                mock.patch.object(worker, "_seal", return_value={}), \
                self._drafting(LOST):
            self._pass()
        lost, told = worker._lost_draft, []

        def noted(conn, **how):
            told.append(lost(conn, **how))
            return told[-1]
        with mock.patch.object(worker, "_lost_draft", noted):
            with self._held(card):
                self.assertEqual(self._step()["held"], [card])
            self._fold()
            self._step()
        self.assertEqual([(t["urgency"], t["entities"]) for t in told],
                         [("critical", [loop.HALL]),
                          ("elevated", [loop.ANNEX])])


if __name__ == "__main__":
    unittest.main()
