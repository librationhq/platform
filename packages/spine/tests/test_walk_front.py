"""G-22 seam 1b — the FRONT SEAM of the walking skeleton.

A report card walks understand→route: `run_pipeline` (§5.1's U1-U8, a
STUBBED `call` — no real model) → the confident-path move
(understanding→triaged) → `route_card` → an owned, routed card carrying
the `entities` 1a will assess. The campus (graph + seats + taxonomy) is
the migration-seeded Meridian Ridge world (0032 / 0005), so this witness
seeds only a card and canned claims that MATCH it — never a hand-built
fixture of the producer's output (a door burned that lesson into 1a).

**ONLY THE CONFIDENT PATH.** A `triage_review` card (U1 gated, U2
un-routable, U3 ambiguous, or any abstention) is the pipeline's to park
for a NAMED HUMAN (`operator_ratify`); 1b leaves it there — the machine
never auto-routes a card it was not confident about, and that human
surface does not exist yet.
"""
import os
import sys
import pathlib
import unittest
from datetime import datetime, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.walk import understand_and_route  # noqa: E402
from packages.spine.route.resolve import Assignment  # noqa: E402
from packages.spine.understand.contracts import STEPS  # noqa: E402
from packages.spine.understand.health_store import (  # noqa: E402
    DbProviderHealth, health_provider)
from packages.spine.understand.pipeline import BREAKER  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
#: A business-hours moment; `calendar_window` is passed explicitly (the
#: caller's clock+policy input), so NOW only drives the deadline math.
NOW = datetime(2026, 8, 5, 14, 0, tzinfo=timezone.utc)
#: 0005 seeds this taxonomy; `access.vertical_transport` is a leaf with
#: `routing = true`, so a confident U2 on it does NOT need an operator.
TAXONOMY = "issue-taxonomy/v0"


def _confident(step, **over):
    """Canned confident U1-U8, matched to the seeded campus: U2 routes
    (`access.vertical_transport`), U3 resolves a clear winner that
    `route_to`'s a seat (`asset-elev-aspen-3` → `seat-vertical-transport`,
    proven in test_route). `**over` mutates one step to force the
    un-confident path.

    **THE WORD "MATCHED" WAS A CLAIM THIS FIXTURE DID NOT MEET, AND IT
    SAID SO IN CAPITALS.** The discarded rank-2 alternative was
    `asset-elev-aspen-2` — a lift 0032 never seeded (the campus has
    exactly one: `asset-elev-aspen-3`). Only rank 1 was ever real, and
    the docstring asserting otherwise is precisely why nothing looked.
    Rank 2 is now `bldg-aspen`, the building the lift is `located_in` by
    a real 0032 edge — the golden case's own cure, which set its
    discarded alternative to the same thing for the same reason."""
    base = {"rationale": "because", "confidence": 0.9}
    return {**{
        "u1": {**base, "campus_relevant": True, "emergency_like": False,
               "person_implicating": False},
        "u2": {**base, "leaf": "access.vertical_transport"},
        "u3": {**base, "graph_release_ref": "meridian-ridge-graph/v0",
               "candidates": [
                   {"entity_ref": "asset-elev-aspen-3", "rank": 1,
                    "score": 0.95},
                   {"entity_ref": "bldg-aspen", "rank": 2,
                    "score": 0.20}]},
        "u4": {**base, "urgency": "urgent", "safety_adjacent": False,
               "person_implicating": False},
        "u5": {**base},
        "u6": {**base},
        "u7": {**base, "issue_description": "the elevator is down"},
        "u8": {**base},
    }[step], **over}


class FrontSeam(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
        # the piece-2 surface, for the fires-test: the walk records into the
        # DURABLE breaker and THIS endpoint is what a member's browser reads.
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def setUp(self):
        # each test owns a CLOSED breaker: the outage test leaves the durable
        # circuit open, and an open circuit skips every step of the next
        # test's walk (breaker_open), parking its confident card.
        with self.conn.cursor() as cur:
            cur.execute("DELETE FROM spine.provider_health")

    def _health(self):
        # the DURABLE breaker (required by the walk), under the ONE key —
        # `health_provider(conn)`, the ROUTED provider since D-094 — the
        # same state §5.1a(iii)'s surface reads.
        return DbProviderHealth(
            lambda: psycopg.connect(db_util.DSN, autocommit=True),
            provider=health_provider(self.conn))

    def _received_card(self):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                        "RETURNING card_id, base", (T1,))
            card_id, base = cur.fetchone()
        self.assertEqual(base, "received", "a new card must start received")
        return str(card_id)

    def _prompts(self):
        return {s: f"prompt for {s}" for s in STEPS}

    def _call(self, over=None):
        over = over or {}

        def call(step, prompt, on_progress):
            return _confident(step, **over.get(step, {}))
        return call

    def _run(self, card, over=None, call=None):
        return understand_and_route(
            self.conn, tenant_id=T1, card_id=card,
            call=call or self._call(over),
            prompts=self._prompts(), input_refs=["report:stub"],
            model_for=lambda s: ("stub-model", "v0"),
            taxonomy_release=TAXONOMY, calendar_window="business_hours",
            now=NOW, health=self._health())

    # ── the seam: a confident report card, understood and routed ──
    def test_a_CONFIDENT_report_card_walks_UNDERSTAND_to_ROUTED(self):
        card = self._received_card()
        out = self._run(card)

        self.assertEqual(out["route"], "continue")
        self.assertIsInstance(
            out["outcome"], Assignment,
            "a confident, resolvable card must route to an owner")
        self.assertEqual(out["outcome"].owner_ref, "seat-vertical-transport")
        # the inputs 1a will assess rode through from the sealed claims
        self.assertEqual(out["entities"], ["asset-elev-aspen-3"])
        self.assertEqual(out["issue_class"], "access.vertical_transport")

        with self.conn.cursor() as cur:
            cur.execute("SELECT base FROM spine.cards WHERE card_id = %s",
                        (card,))
            self.assertEqual(cur.fetchone()[0], "active",
                             "routing_success moves triaged → active")
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE "
                        "card_id = %s AND literal = 'route.resolved'", (card,))
            self.assertEqual(cur.fetchone()[0], 1, "route.resolved not sealed")
            # 1b's move RIDES the pipeline's one `pipeline_completed` seal —
            # it must not re-seal (a second one for one card the console
            # would read).
            cur.execute(
                "SELECT count(*) FROM spine.event_staging WHERE card_id = %s "
                "AND literal = 'understand.pipeline_completed'", (card,))
            self.assertEqual(
                cur.fetchone()[0], 1,
                "understand.pipeline_completed is sealed more than once — "
                "the move re-sealed instead of riding the pipeline's event")

    # ── the fork: an un-confident card is the human's, not auto-routed ──
    def test_a_TRIAGE_REVIEW_card_is_LEFT_for_a_human(self):
        card = self._received_card()
        out = self._run(card, over={"u1": {"campus_relevant": False}})

        self.assertEqual(out["route"], "triage_review")
        self.assertIsNone(out["outcome"],
                          "a card the machine was not confident about was "
                          "auto-routed — the guessed-entity case one layer up")
        with self.conn.cursor() as cur:
            cur.execute("SELECT base FROM spine.cards WHERE card_id = %s",
                        (card,))
            self.assertEqual(cur.fetchone()[0], "triage_review",
                             "the pipeline parks the un-confident card for a "
                             "named human, and 1b leaves it there")

    def test_a_PHANTOM_top_candidate_never_reaches_ROUTE_CARD(self):
        """**THE ASYMMETRY THAT MAKES U3's PHANTOM GRAVER THAN U8's, WITNESSED
        AT THE SEAM WHERE IT BITES.** `understand_and_route` hands
        `route_card` U3's TOP-RANKED `entity_ref` and nothing else (the
        lower ranks are the alternatives the model discarded). A phantom
        there matches no `route_to` edge and finds no people: a routing
        exception or an empty audience, on the step that decides who is
        told. The pipeline's seam refuses the resolution first, so the walk
        stops before `route_card` and the card is a named human's.
        """
        card = self._received_card()
        out = self._run(card, over={"u3": {"candidates": [
            {"entity_ref": "bldg-phantom", "rank": 1, "score": 0.95}]}})

        self.assertEqual(out["route"], "triage_review")
        self.assertIsNone(out["outcome"],
                          "a phantom entity reached `route_card` — it matches "
                          "no edge and finds no people, QUIETLY")
        u3 = out["claims"]["u3"]
        self.assertEqual(u3.cause, "invalid_output")
        self.assertEqual(u3.failure_kind, "unknown_entity")

    # ── §5.1a(iii) END TO END: a real outage ELEVATES the 911 line ──
    def test_a_provider_OUTAGE_during_walks_FIRES_the_interstitial(self):
        """THE OLD TRIPWIRE'S DEBT, PAID AND WITNESSED LIVE. The debt was:
        a production caller of `run_pipeline` exists, so the breaker can
        hold state, so "under an open breaker the intake surfaces elevate
        the 911 line to a prominent interstitial" is DUE. This is the
        whole loop, through the REAL machinery: walks against a DEAD
        provider (the call raises) record failures into the DURABLE
        breaker (piece 1, under the ONE key of piece 3a) until it opens —
        and the piece-2 endpoint a member's browser would read then says
        ELEVATE (no browser reads it yet: nothing under `web/` names it;
        the capability ledger's G-A14-f). No layer is faked; drift in any
        of them (the key, the table, the endpoint) reddens this."""
        # two-sided: with a healthy record, the line is NOT elevated —
        # a permanent interstitial is one nobody reads.
        r = self.client.get("/api/intake/safety-posture")
        self.assertFalse(r.json()["elevate_safety_line"],
                         "elevated before any outage")

        def dead_provider(step, prompt, on_progress):
            raise ConnectionError("the provider is down")

        # successive cards fail their walks; each walk records at least
        # U1's failure. The breaker's floor is min_samples — after enough,
        # the circuit opens DURABLY (visible to every process).
        for _ in range(BREAKER["min_samples"] + 1):
            card = self._received_card()
            out = self._run(card, call=dead_provider)
            self.assertEqual(out["route"], "triage_review",
                             "a card the machine could not understand was "
                             "not parked for a human")
        self.assertTrue(self._health().is_open,
                        "an outage across walks did not open the durable "
                        "breaker — nothing the surface reads accumulated")

        r = self.client.get("/api/intake/safety-posture")
        self.assertTrue(
            r.json()["elevate_safety_line"],
            "the breaker is open and the surface was NOT told to elevate "
            "the 911 line — the interstitial the tripwire owed never fires")

    # ── F-010 (A) · THE SEALED RUN IS A REAL ROW, AND IT IS U2's ─────────
    def test_the_ROUTING_SEAL_names_the_REAL_AI_RUN_that_chose_the_LEAF(
            self):
        """**THE WHOLE POINT OF THE RUN REFERENCE, AND THE ONLY PLACE IT
        CAN BE PROVED.** The founder's ruling 22 of 2026-09-02 asks the
        routing seal to carry the run's reference *"so a backfill is
        provable"* — and a reference that names no row proves nothing. A
        witness that only checks the key came back with the string it was
        handed would pass on a fabricated token; this one resolves the
        sealed id against `spine.ai_runs`, the immutable table, and
        insists the row it finds is the U2 step of THIS card.

        U2 is the step the leaf comes from: `understand_and_route` hands
        `route_card` `u2.leaf`. A seal naming U3's run, or the newest run
        of any step, would be a provenance pointer aimed at the wrong
        evidence — which is worse than none, because it reads as proof.
        This is also the witness that the reference is not recovered by a
        later SELECT: `run_pipeline` returns the ids it already holds."""
        card = self._received_card()
        out = self._run(card)
        self.assertEqual(out["route"], "continue")
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT payload->>'issue_class', payload->>'issue_class_run' "
                "FROM spine.event_staging WHERE card_id = %s "
                "AND literal = 'route.resolved'", (card,))
            leaf, run = cur.fetchone()
            self.assertEqual(leaf, "access.vertical_transport",
                             "the seal does not carry the leaf the walk "
                             "routed on")
            self.assertIsNotNone(run, "the routing seal named no run — a "
                                      "backfill has nothing to prove "
                                      "itself against")
            cur.execute("SELECT step FROM spine.ai_runs WHERE card_id = %s "
                        "AND run_id = %s", (card, run))
            row = cur.fetchone()
            self.assertIsNotNone(
                row, "the sealed run id resolves to NO row in ai_runs: the "
                     "reference is a token, not a provenance pointer")
            self.assertEqual(
                row[0], "u2",
                "the seal names a run of the wrong step — the leaf is "
                "U2's, and a pointer aimed at other evidence reads as "
                "proof while proving nothing")
            # AND IT IS THIS CARD'S OWN PASS, not a neighbour's: the
            # ai_runs read above is already scoped to `card`, so a run id
            # belonging to another card would have failed the row check.
            cur.execute("SELECT count(*) FROM spine.ai_runs WHERE "
                        "card_id = %s AND step = 'u2'", (card,))
            self.assertEqual(cur.fetchone()[0], 1,
                             "this pass sealed more than one u2 run; the "
                             "witness above would no longer pin WHICH")


if __name__ == "__main__":
    unittest.main()
