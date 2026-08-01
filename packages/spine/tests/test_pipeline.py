# G-14 · §5.1's DAG and its FAST-FAIL BREAKER. RED-FIRST.
#
# Every law here is witnessed against a FAKE model that hangs, stalls,
# raises or refuses — which needs no credential and is the only honest
# way to witness a breaker anyway. X-12's finding is the one to keep in
# view: the FIRST hung call could ride the 30s backstop while the
# breaker was still closed, so a system whose only defence is a timeout
# blows its ≤5s promise on the very first failure.
import pathlib
import sys
import threading
import time
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.understand import contracts as C  # noqa: E402
from packages.spine.understand import pipeline as P  # noqa: E402

T = db_util.TENANT


def _claim(step):
    """A lawful response for each step, as a plain dict — the shape a
    model actually returns, so the parse is exercised end to end."""
    base = {"rationale": "because", "confidence": 0.8}
    return {
        "u1": {**base, "campus_relevant": True, "emergency_like": False,
               "person_implicating": False},
        "u2": {**base, "leaf": "access.entrance"},
        "u3": {**base, "graph_release_ref": "synthetic-campus-ontology/v0"},
        "u4": {**base, "urgency": "routine", "safety_adjacent": False,
               "person_implicating": False},
        "u5": {**base},
        "u6": {**base},
        "u7": {**base, "issue_description": "a door"},
        "u8": {**base},
    }[step]


class PipelineTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        # `spine.ai_runs` is immutable-at-rest: isolation is a fresh
        # card per test, never a truncation.
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                        "RETURNING card_id", (T,))
            self.card = str(cur.fetchone()[0])

    def _q(self, sql, *params):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def _run(self, call, health=None):
        return P.run_pipeline(
            self.conn, tenant_id=T, card_id=self.card, call=call,
            prompts={s: f"prompt for {s}" for s in C.STEPS},
            input_refs=["report:1"], health=health)

    # ── the DAG ───────────────────────────────────────────────────────
    def test_all_eight_steps_run_and_are_sealed(self):
        def call(step, prompt, on_progress):
            on_progress()
            return _claim(step)
        out = self._run(call)
        self.assertEqual(len(out["claims"]), 8)
        self.assertEqual(out["route"], "continue")
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.ai_runs WHERE card_id = %s",
                    self.card)[0][0], 8,
            "every step must leave its own envelope (§5.1)")

    def test_u1_GATES_everything_when_it_abstains(self):
        def call(step, prompt, on_progress):
            on_progress()
            if step == "u1":
                raise RuntimeError("provider said no")
            return _claim(step)
        out = self._run(call)
        self.assertIsInstance(out["claims"]["u1"], C.Abstained)
        self.assertEqual(len(out["claims"]), 1,
                         "U1 gates everything — nothing may be built on a "
                         "step that never answered")
        self.assertEqual(out["route"], "triage_review")

    def test_a_not_campus_verdict_stops_before_the_model_works_further(self):
        # §5.1: the disposition is OPERATOR-ratified — the AI proposes,
        # a human owns the verdict — so no further model work is owed.
        def call(step, prompt, on_progress):
            on_progress()
            c = _claim(step)
            if step == "u1":
                c["campus_relevant"] = False
            return c
        out = self._run(call)
        self.assertEqual(len(out["claims"]), 1)
        self.assertEqual(out["route"], "triage_review")

    # ── the fast-fail breaker ─────────────────────────────────────────
    def test_a_hung_call_is_abandoned_inside_the_FIRST_PROGRESS_budget(self):
        # X-12's finding: the FIRST hung call could ride the 30s
        # backstop while the breaker was still closed. AC-5 begins
        # breaker-CLOSED and times the first failure.
        P.BUDGETS["first_progress_seconds"] = 0.3
        try:
            def call(step, prompt, on_progress):
                time.sleep(30)                 # never reports progress
                return _claim(step)
            started = time.monotonic()
            out = self._run(call)
            elapsed = time.monotonic() - started
        finally:
            P.BUDGETS["first_progress_seconds"] = 4.0
        self.assertIsInstance(out["claims"]["u1"], C.Abstained)
        self.assertEqual(out["claims"]["u1"].cause, "first_progress")
        self.assertLess(elapsed, 5.0,
                        "the card waited on the 30s BACKSTOP — the "
                        "backstop is never the detection mechanism")

    def test_the_breaker_opens_and_later_steps_are_SKIPPED_not_silent(self):
        # §5.1: "breaker open ⇒ U-steps are skipped immediately." A
        # skipped step is still SEALED, so the record says what the
        # system did not do.
        health = P.ProviderHealth()
        def call(step, prompt, on_progress):
            on_progress()
            if step == "u1":
                return _claim(step)
            raise RuntimeError("provider down")
        out = self._run(call, health=health)
        self.assertTrue(health.is_open, "repeated failures must open it")
        causes = {s: c.cause for s, c in out["claims"].items()
                  if isinstance(c, C.Abstained)}
        self.assertIn("breaker_open", causes.values(),
                      "a later round must be skipped, not retried")
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.ai_runs WHERE card_id = %s",
                    self.card)[0][0], 8,
            "a SKIPPED step is still sealed — skipped is not silent")

    def test_the_breaker_starts_CLOSED(self):
        # AC-5's own words. A breaker that starts open would hide the
        # first failure it exists to bound.
        self.assertFalse(P.ProviderHealth().is_open)

    def test_the_breaker_reopens_the_circuit_after_its_window(self):
        clock = [1000.0]
        health = P.ProviderHealth(clock=lambda: clock[0])
        health.record(False); health.record(False)
        self.assertTrue(health.is_open)
        clock[0] += P.BREAKER["open_seconds"] + 1
        self.assertFalse(health.is_open, "a permanently open circuit is an "
                                         "outage the system inflicts on itself")

    # ── nothing is ever lost ──────────────────────────────────────────
    def test_a_degraded_run_still_reaches_the_operator_with_its_claims(self):
        # §5.1: "the system degrades to a good inbox, never to silence."
        def call(step, prompt, on_progress):
            on_progress()
            if step == "u3":
                return {"nonsense": True}       # off-contract
            return _claim(step)
        out = self._run(call)
        self.assertEqual(out["route"], "triage_review")
        self.assertIn("u3", out["degraded"])
        self.assertIsInstance(out["claims"]["u3"], C.Abstained)
        self.assertEqual(out["claims"]["u3"].cause, "invalid_output")
        # …and everything gathered so far is still there, as claims.
        self.assertIsInstance(out["claims"]["u2"], C.U2Classification)
        self.assertEqual(len(out["claims"]), 8)

    def test_the_pipeline_seals_its_own_verdict(self):
        def call(step, prompt, on_progress):
            on_progress()
            return _claim(step)
        self._run(call)
        literals = [r[0] for r in self._q(
            "SELECT literal FROM spine.event_staging WHERE card_id = %s",
            self.card)]
        self.assertIn("understand.pipeline_completed", literals)

    def test_a_degraded_pipeline_seals_DEGRADED_not_completed(self):
        def call(step, prompt, on_progress):
            on_progress()
            if step == "u6":
                raise RuntimeError("nope")
            return _claim(step)
        self._run(call)
        literals = [r[0] for r in self._q(
            "SELECT literal FROM spine.event_staging WHERE card_id = %s",
            self.card)]
        self.assertIn("understand.pipeline_degraded", literals)
        self.assertNotIn("understand.pipeline_completed", literals)


if __name__ == "__main__":
    unittest.main()
