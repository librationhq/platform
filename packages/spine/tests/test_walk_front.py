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
import sys
import pathlib
import unittest
from datetime import datetime, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.walk import understand_and_route  # noqa: E402
from packages.spine.route.resolve import Assignment  # noqa: E402
from packages.spine.understand.contracts import STEPS  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
#: A business-hours moment; `calendar_window` is passed explicitly (the
#: caller's clock+policy input), so NOW only drives the deadline math.
NOW = datetime(2026, 8, 5, 14, 0, tzinfo=timezone.utc)
#: 0005 seeds this taxonomy; `access.vertical_transport` is a leaf with
#: `routing = true`, so a confident U2 on it does NOT need an operator.
TAXONOMY = "issue-taxonomy/v0"


def _confident(step, **over):
    """Canned confident U1-U8, MATCHED to the seeded campus: U2 routes
    (`access.vertical_transport`), U3 resolves a clear winner that
    `route_to`'s a seat (`asset-elev-aspen-3` → `seat-vertical-transport`,
    proven in test_route). `**over` mutates one step to force the
    un-confident path."""
    base = {"rationale": "because", "confidence": 0.9}
    return {**{
        "u1": {**base, "campus_relevant": True, "emergency_like": False,
               "person_implicating": False},
        "u2": {**base, "leaf": "access.vertical_transport"},
        "u3": {**base, "graph_release_ref": "synthetic-campus-ontology/v0",
               "candidates": [
                   {"entity_ref": "asset-elev-aspen-3", "rank": 1,
                    "score": 0.95},
                   {"entity_ref": "asset-elev-aspen-2", "rank": 2,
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

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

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

    def _run(self, card, over=None):
        return understand_and_route(
            self.conn, tenant_id=T1, card_id=card, call=self._call(over),
            prompts=self._prompts(), input_refs=["report:stub"],
            model_for=lambda s: ("stub-model", "v0"),
            taxonomy_release=TAXONOMY, calendar_window="business_hours",
            now=NOW)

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


if __name__ == "__main__":
    unittest.main()
