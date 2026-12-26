"""ATTACK on the fold that stops (round 1). What did the worker's later steps
get for free while a fold always emptied the staging table?

Until now every due event was sealed or filed when `fold_staging` came back, so
the two steps right behind it could read the chain as the whole story. A
stopped fold leaves healthy, newer events waiting and the pass goes on:

  * the terminal step may close a card over a proof its own newest events
    are not in;
  * the routing step may act on a ratification a human has already replaced.

And the fold's own two promises: a release broken for every event costs none,
a malformed event is filed at once.

Every refusal here is one the database gives ONE event of ANOTHER card, once.
Fictional data only.
"""
import json
import os
import unittest
import uuid
from unittest import mock

import psycopg

from packages.spine import worker
from packages.spine.store import fold
from packages.spine.tests import db_util
from packages.spine.tests import test_attestation_source as source
from packages.spine.tests import test_distress_floor_2581_pg as distress
from packages.spine.triage.ratify import ratify

_TRIGGER = """
CREATE OR REPLACE FUNCTION public.atk_refuse() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER AS $$
DECLARE code text := NULLIF(current_setting('atk.refuse', true), '')::jsonb
                     ->> (NEW.payload->>'mark');
BEGIN
    IF code IS NOT NULL THEN
        RAISE EXCEPTION USING ERRCODE = code, MESSAGE = 'a fictional refusal';
    END IF;
    RETURN NEW;
END $$;
CREATE OR REPLACE TRIGGER atk_refuse BEFORE INSERT ON spine.events
    FOR EACH ROW EXECUTE FUNCTION public.atk_refuse();
"""


def _plant():
    with psycopg.connect(db_util.DSN, autocommit=True) as admin:
        admin.execute(_TRIGGER)


def _refuse(conn, **codes):
    conn.execute("SELECT set_config('atk.refuse', %s, false)",
                 (json.dumps(codes),))


def _another_cards_event(tenant, mark):
    with psycopg.connect(db_util.DSN, autocommit=True) as admin:
        admin.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) VALUES (%s, gen_random_uuid(), 'notice.drafted', %s)",
            (tenant, json.dumps({"mark": mark})))


class ACardClosesOnlyOverItsWholeStory(source.AttestationExport,
                                       unittest.TestCase):
    def _worker(self):
        conn = self._app_connection()
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                     (source.fixtures.T,))
        return conn

    def _beat(self, conn):
        return worker.beat(conn, tenant_id=source.fixtures.T,
                           sign=self.signer,
                           trusted_ca_pem=self.ca.read_bytes(),
                           claimant="fictional-attack-worker")

    def _walk(self, code):
        _plant()
        tenant = source.fixtures.T
        conn = self._worker()
        # a routed card whose class a named human ratified, sealed and anchored
        card, _run = self._route()
        self.fixture._stage(card, "claim.ratified", {
            "issue_class": "condition.security_hardware",
            "entities": ["asset-x"], "urgency": "routine",
            "safety_adjacent": False,
            "ratification_reason": "the fixture's operator checked the issue",
            "_actor": {"type": "human", "ref": source.fixtures.HANDLE}})
        # the chain step alone: a whole pass would draft the work order that
        # the fixture's own walk drafts below
        worker._seal(conn, tenant_id=tenant, sign=self.signer,
                     trusted_ca_pem=self.ca.read_bytes())
        # another card's event, then this card's work and its attestation
        # through the console's own route
        mark = "e-" + uuid.uuid4().hex[:8]
        _another_cards_event(tenant, mark)
        self._post_attestation(card, ratified=True)
        self._complete_protect(card)
        if code:
            _refuse(conn, **{mark: code})
        second = self._beat(conn)
        _refuse(conn)
        rows = self.fixture._q(
            "SELECT literal, folded FROM spine.event_staging WHERE "
            "tenant_id = %s AND card_id = %s ORDER BY created_at, staging_seq",
            tenant, card)
        base = self.fixture._q("SELECT base FROM spine.cards WHERE card_id = %s",
                               card)[0][0]
        third = self._beat(conn)
        covered = self.fixture._q(
            "SELECT f.seq, c.seq_to, (SELECT max(v.seq) FROM spine.events v "
            " WHERE v.card_id = f.card_id AND v.literal = "
            " 'verification.confirmed') FROM spine.events f JOIN "
            "spine.checkpoints c ON c.checkpoint_id = "
            "(f.payload->>'checkpoint_id')::uuid WHERE f.card_id = %s AND "
            "f.literal = 'card.proof_finalized'", card)
        print(f"\n[{code}] errors of the pass: {second['errors']}\n"
              f"  terminal: {second.get('terminal')}\n  card: {base}\n"
              f"  its events after that pass: {rows}\n"
              f"  next pass: chain {third.get('chain')} terminal "
              f"{third.get('terminal')} errors {third['errors']}\n"
              f"  (proof_finalized seq, its checkpoint ends at, "
              f"verification.confirmed seq): {covered}", flush=True)
        return base, rows, covered

    def test_control_nothing_refused(self):
        base, rows, covered = self._walk(None)
        self.assertEqual(base, "resolved")
        [(_final, ends, confirmed)] = covered
        self.assertGreaterEqual(ends, confirmed)

    def test_a_card_never_closes_over_a_proof_its_confirmation_is_not_in(self):
        for code in ("40P01", "42501"):
            with self.subTest(code=code):
                _base, _rows, covered = self._walk(code)
                [(final, ends, confirmed)] = covered
                self.assertGreaterEqual(
                    ends, confirmed,
                    f"the card's seal (seq {final}) says its proof was made; "
                    f"that proof ends at seq {ends}, before the confirmation "
                    f"that closed the card (seq {confirmed})")


class TheRoutingStepReadsTheNewestRatification(
        distress.DistressFloor2581LivePg):
    def _ratify(self, card, **over):
        ratify(self.conn, tenant_id=distress.T1, card_id=card, **{
            "actor_ref": "ops-lead@example.edu",
            "issue_class": "access.entrance", "entity_ref": "entr-aspen-west",
            "urgency": "routine", "safety_adjacent": False,
            "reason": "Fictional first reading: a squeaking door.", **over})

    def _walk(self, code):
        _plant()
        card = self._normal_report("Aspen Hall west door squeaks.")["card_id"]
        self._seed_membership(f"atk-{uuid.uuid4().hex[:8]}@example.edu")
        self._admin_q(distress.T1, "UPDATE spine.cards SET base = "
                      "'triage_review' WHERE tenant_id = %s AND card_id = %s",
                      distress.T1, card)
        mark = "r-" + uuid.uuid4().hex[:8]
        self._ratify(card)
        _another_cards_event(distress.T1, mark)
        self._ratify(card, urgency="critical", safety_adjacent=True,
                     reason="Fictional second reading: the door is stuck shut "
                            "and people are inside.")
        if code:
            _refuse(self.conn, **{mark: code})
        out = worker.beat(self.conn, tenant_id=distress.T1,
                          window_at=lambda _now: "business_hours",
                          now=distress.FIXED_NOW,
                          claimant="fictional-attack-worker")
        _refuse(self.conn)
        got = self._q("SELECT urgency, safety_adjacent, template_id FROM "
                      "spine.notices WHERE tenant_id = %s AND card_id = %s",
                      distress.T1, card)
        again = worker.beat(self.conn, tenant_id=distress.T1,
                            window_at=lambda _now: "business_hours",
                            now=distress.FIXED_NOW,
                            claimant="fictional-attack-worker")
        later = self._q("SELECT urgency, safety_adjacent, template_id FROM "
                        "spine.notices WHERE tenant_id = %s AND card_id = %s",
                        distress.T1, card)
        print(f"\n[{code}] errors {out['errors']}\n  chain {out['chain']} "
              f"ratified {out['ratified']}\n  notice: {got}\n  next pass: "
              f"chain {again['chain']} ratified {again['ratified']} notice "
              f"{later}", flush=True)
        return got

    def test_control_the_newest_ratification_wins(self):
        [(urgency, adjacent, _t)] = self._walk(None)
        self.assertEqual((urgency, adjacent), ("critical", True))

    def test_a_replaced_ratification_is_never_routed(self):
        for code in ("40P01", "42501"):
            with self.subTest(code=code):
                got = self._walk(code)
                self.assertNotIn(("routine", False),
                                 [(u, a) for u, a, _t in got],
                                 "the notice was drafted on the reading a "
                                 "named human had already replaced")


class WhatTheFoldItselfClaims(unittest.TestCase):
    """The fold's own two promises: a release broken for EVERY event costs
    none of them, and a malformed event is filed at once."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def setUp(self):
        self.admin = self.enterContext(
            psycopg.connect(db_util.DSN, autocommit=True))
        self.campus = str(uuid.uuid4())
        self.admin.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
            "synthetic) VALUES (%s, %s, 'Fictional Attack Campus', true)",
            (self.campus, f"attack-{self.campus[:8]}"))

    def _worker(self, **connect):
        conn = psycopg.connect(db_util.DSN, autocommit=True, **connect)
        self.addCleanup(conn.close)
        conn.execute("SET ROLE spine_app")
        conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                     (self.campus,))
        return conn

    def _stage(self, literal, payload):
        self.admin.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) VALUES (%s, gen_random_uuid(), %s, %s)",
            (self.campus, literal, json.dumps(payload)))

    def _fold(self, conn):
        try:
            return fold.fold_staging(conn, tenant_id=self.campus)
        except fold.FoldStopped as exc:
            return {**exc.report, "stopped": type(exc.__cause__).__name__}

    def test_a_repair_in_the_middle_of_a_look_costs_no_event(self):
        """The release is broken for every event: the deployed role lost its
        right to write the chain. The operator gives it back while the fold is
        looking past the first refused event."""
        for n in range(1, 7):
            self._stage("notice.drafted", {"mark": f"e{n}"})
        admin, tries = self.admin, []

        class Repaired(psycopg.Cursor):
            def execute(self, query, params=None, **kw):
                if str(query).startswith("INSERT INTO spine.events"):
                    tries.append(1)
                    if len(tries) == 6:  # two folds, then the look's 4th
                        admin.execute("GRANT INSERT ON spine.events "
                                      "TO spine_app")
                return super().execute(query, params, **kw)

        conn = self._worker(cursor_factory=Repaired)
        admin.execute("REVOKE INSERT ON spine.events FROM spine_app")
        self.addCleanup(admin.execute,
                        "GRANT INSERT ON spine.events TO spine_app")
        with mock.patch.object(fold, "_GIVE_UP_AFTER_S", 0, create=True):
            got = [self._fold(conn) for _ in range(3)]
        filed = [m for (m,) in admin.execute(
            "SELECT staging_row->'payload'->>'mark' FROM "
            "spine.staging_quarantine WHERE tenant_id = %s ORDER BY 1",
            (self.campus,)).fetchall()]
        print(f"\nrepair in the middle of a look: folds {got}, filed as "
              f"poison: {filed}", flush=True)
        self.assertEqual(filed, [], "healthy events were given up although "
                                    "the release was broken for all of them")

    def test_a_malformed_event_never_holds_the_chain(self):
        """A value of the wrong JSON type. The server says "no such operator
        uuid = smallint" (42883), and the table reads that as the release's
        fault."""
        whole = {"class": "operator_attestation", "leaf": "condition.pest",
                 "issue_class_run": str(uuid.uuid4()), "leaf_proof_version": 1,
                 "_leaf_source_staging_id": str(uuid.uuid4()),
                 "_actor": {"type": "human", "ref": "fictional-dean"}}
        for name, literal, payload in (
                ("the source's id is a number", "verification.class_selected",
                 {**whole, "_leaf_source_staging_id": 5}),
                ("the class is a number", "verification.confirmed",
                 {**whole, "_class_selection_staging_id": str(uuid.uuid4()),
                  "class": 5})):
            with self.subTest(name):
                conn = self._worker()
                self._stage(literal, payload)
                self._stage("notice.drafted", {"mark": "healthy"})
                got = self._fold(conn)
                print(f"\n{name}: {got}", flush=True)
                self.setUp()  # the next case has a campus of its own
                self.assertEqual(got, {"sealed": 1, "quarantined": 1})


for _name in dir(distress.DistressFloor2581LivePg):
    if _name.startswith("test_"):   # the fixture's own tests stay in its file
        setattr(TheRoutingStepReadsTheNewestRatification, _name, None)

if __name__ == "__main__":
    unittest.main()
