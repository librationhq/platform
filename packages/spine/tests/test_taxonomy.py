# G-14 piece 3 · U2's binding to the RATIFIED taxonomy release. RED-FIRST.
#
# THE FINDING THAT DROVE THIS: `pipeline.py` hardcoded `leaf ==
# "unknown"` — the exact second source of truth for a vocabulary the
# release already owns that `contracts.py` had refused to create,
# reintroduced one file over, deciding whether a card reaches a person.
#
# The witness that kills it is `test_the_non_routing_leaf_is_read_from_
# the_RELEASE_not_the_string`: a scratch release marks a REAL routing
# leaf non-routing AND marks `unknown` routing. Only an implementation
# that reads the COLUMN can satisfy both halves — a hardcoded string
# fails the first, and a check inverted to compensate fails the second.
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.understand import contracts as C  # noqa: E402
from packages.spine.understand import pipeline as P  # noqa: E402
from packages.spine.understand import runs as R  # noqa: E402
from packages.spine.understand import taxonomy as X  # noqa: E402

T = db_util.TENANT
RATIFIED = "issue-taxonomy/v0"

#: A deliberately ABSURD release. It exists to prove the code reads the
#: `routing` COLUMN and not the string "unknown", so it inverts both:
#: a real routing leaf is marked non-routing, and `unknown` is marked
#: routing. Naming it absurd rather than pretending it is a plausible
#: vocabulary — its only job is to be data no hardcode can predict.
SCRATCH = "test-taxonomy/v0"


def _claim(step, **over):
    base = {"rationale": "because", "confidence": 0.8}
    shape = {
        "u1": {**base, "campus_relevant": True, "emergency_like": False,
               "person_implicating": False},
        "u2": {**base, "leaf": "access.entrance"},
        # A CLEAR WINNER, gap 0.61 against `min_candidate_gap` 0.15.
        # Without it §5.1's U3 ambiguity gate routes every card to an
        # operator and every routing assertion below means nothing.
        # The ids are 0032's (F-3): `building:aspen-*` resolved to nodes
        # the migration never seeded, so the seam now refuses them and
        # the same assertions would mean nothing for a second reason.
        "u3": {**base, "graph_release_ref": "meridian-ridge-graph/v0",
               "candidates": [
                   {"entity_ref": "bldg-aspen", "rank": 1,
                    "score": 0.92},
                   {"entity_ref": "bldg-cedar", "rank": 2,
                    "score": 0.31}]},
        "u4": {**base, "urgency": "routine", "safety_adjacent": False,
               "person_implicating": False},
        "u5": {**base},
        "u6": {**base},
        "u7": {**base, "issue_description": "a door"},
        "u8": {**base},
    }[step]
    return {**shape, **over}


class TaxonomyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
            # Release rows are INSERT-only (0005's ENABLE ALWAYS trigger),
            # so this seeds once and never edits.
            cur.execute(
                "INSERT INTO spine.releases VALUES (%s, 'taxonomy', "
                "'test fixture', '2026-08-01', 'deliberately absurd') "
                "ON CONFLICT DO NOTHING", (SCRATCH,))
            cur.execute(
                "INSERT INTO spine.taxonomy_leaves VALUES "
                "(%s,'access.entrance','access',false), "
                "(%s,'unknown','unknown',true) "
                "ON CONFLICT DO NOTHING", (SCRATCH, SCRATCH))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                        "RETURNING card_id", (T,))
            self.card = str(cur.fetchone()[0])

    def _q(self, sql, *params):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def _run(self, release=RATIFIED, **over):
        def call(step, prompt, on_progress):
            on_progress()
            return _claim(step, **(over if step == "u2" else {}))
        return P.run_pipeline(
            self.conn, tenant_id=T, card_id=self.card, call=call,
            prompts={s: f"prompt for {s}" for s in C.STEPS},
            input_refs=["report:1"], taxonomy_release=release,
            model_for=lambda step: ("claude-haiku-4-5", "20251001"))

    # ── the leaf must come FROM the release ───────────────────────────
    def test_an_off_release_leaf_ABSTAINS_and_seals_no_completion(self):
        """A leaf nothing ratified is not a richer answer, it is an
        unvalidated one — and `ai_runs` cannot be repaired after."""
        self._run(leaf="utility.plasma_conduit")
        literal, cause = self._q(
            "SELECT literal, payload->>'cause' FROM spine.event_staging "
            "WHERE card_id = %s AND payload->>'step' = 'u2'", self.card)[0]
        self.assertEqual(literal, "understand.abstained")
        self.assertEqual(cause, "invalid_output")
        # and the invented leaf is nowhere in the unerasable row
        out = self._q("SELECT output FROM spine.ai_runs WHERE card_id = %s "
                      "AND step = 'u2'", self.card)[0][0]
        self.assertNotIn("leaf", out)
        self.assertNotIn("plasma", str(out))

    def test_EVERY_ratified_leaf_is_accepted(self):
        """The guard must not be tighter than the release either — a
        validator that only admitted `unknown` would pass the test above
        and reject all 36 real classes."""
        leaves = X.load_release(self.conn, RATIFIED)
        self.assertEqual(len(leaves), 37)  # 36 routing + unknown
        for leaf in leaves:
            parsed = R.parse_response("u2", _claim("u2", leaf=leaf), leaves)
            self.assertIsInstance(parsed, C.U2Classification, leaf)

    # ── the ROUTING question is asked of the release ──────────────────
    def test_the_non_routing_leaf_is_read_from_the_RELEASE_not_the_string(self):
        """THE ONE THAT KILLS THE HARDCODE, in both directions."""
        # a REAL leaf the scratch release marks non-routing → a person
        self.assertEqual(self._run(SCRATCH)["route"], "triage_review")
        # and the converse, on a fresh card: `unknown` marked ROUTING
        # must NOT route on the leaf alone. A hardcoded `== "unknown"`
        # fails here; an implementation inverted to pass the first half
        # fails here too.
        self.setUp()
        self.assertEqual(self._run(SCRATCH, leaf="unknown")["route"],
                         "continue")

    def test_the_ratified_unknown_still_reaches_an_operator(self):
        """The behaviour §5.1 names, now as a consequence of the data."""
        self.assertEqual(self._run(leaf="unknown")["route"], "triage_review")

    # ── the release is an INPUT, never an ancestor ────────────────────
    def test_the_release_rides_input_refs_but_NEVER_the_shield_ancestry(self):
        """`source_refs` is X-2's shield ancestry, resolved at read time
        from every ancestor's CURRENT level. A release id has no shield
        level, so it must not appear there — and both lists were the
        same object until this piece."""
        self._run()
        inputs, ancestry = self._q(
            "SELECT input_refs, source_refs FROM spine.ai_runs "
            "WHERE card_id = %s AND step = 'u2'", self.card)[0]
        self.assertIn(f"taxonomy:{RATIFIED}", inputs)
        self.assertNotIn(f"taxonomy:{RATIFIED}", ancestry)
        # every OTHER step is untouched — u2's input is u2's alone
        u1_inputs = self._q("SELECT input_refs FROM spine.ai_runs WHERE "
                            "card_id = %s AND step = 'u1'", self.card)[0][0]
        self.assertNotIn(f"taxonomy:{RATIFIED}", u1_inputs)

    # ── no silent default, on either axis ─────────────────────────────
    def test_an_unknown_release_RAISES_rather_than_abstaining_every_card(self):
        """Returning `{}` would abstain every card in the system while
        looking exactly like a quiet day."""
        with self.assertRaises(ValueError):
            X.load_release(self.conn, "nope/v9")

    def test_a_missing_release_is_REFUSED_not_defaulted(self):
        """Its own witness rather than a third assertion bolted onto
        `test_a_missing_model_pin_or_prompt_is_REFUSED_not_defaulted` —
        that test names two arguments and should keep meaning exactly
        those two."""
        def call(step, prompt, on_progress):
            on_progress()
            return _claim(step)
        with self.assertRaises(TypeError):
            P.run_pipeline(self.conn, tenant_id=T, card_id=self.card,
                           call=call,
                           prompts={s: "p" for s in C.STEPS},
                           input_refs=["report:1"],
                           model_for=lambda s: ("m", "v"))

    def test_u2_without_a_release_RAISES_rather_than_sealing_unchecked(self):
        """The law the door already wrote for `model_for`: a caller who
        forgets must not seal a permanent record nobody validated."""
        with self.assertRaises(ValueError):
            R.record_step(self.conn, tenant_id=T, card_id=self.card,
                          step="u2", model_id="m", model_version="v",
                          prompt="p", input_refs=["report:1"],
                          response=_claim("u2"))


if __name__ == "__main__":
    unittest.main()
