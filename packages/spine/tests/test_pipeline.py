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
            input_refs=["report:1"], health=health,
            model_for=lambda step: ("claude-haiku-4-5", "20251001"))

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
        for _ in range(P.BREAKER["min_samples"]):
            health.record(False)
        self.assertTrue(health.is_open)
        clock[0] += P.BREAKER["open_seconds"] + 1
        self.assertFalse(health.is_open, "a permanently open circuit is an "
                                         "outage the system inflicts on itself")

    def test_a_SUCCESS_may_never_open_the_circuit(self):
        # At a sample floor of two, one error was exactly 50%, so the
        # SECOND call opened the circuit whatever it said — a healthy
        # response opened it. One transient 503 then cost a card its
        # work-order packet, its clarify draft and its impact hypothesis.
        health = P.ProviderHealth()
        health.record(False)
        health.record(True)
        self.assertFalse(health.is_open,
                         "a healthy call opened the circuit")

    def test_RECOVERY_closes_the_circuit(self):
        # `record` only ever SET `opened_at`, so twenty consecutive
        # successes left it open and only the wall clock could clear it
        # — with a shared health state, the next card's eight steps
        # skipped against a provider that was fine.
        health = P.ProviderHealth()
        for _ in range(4):
            health.record(False)
        self.assertTrue(health.is_open)
        for _ in range(10):
            health.record(True)
        self.assertFalse(health.is_open,
                         "a circuit only the wall clock can close is an "
                         "outage the system inflicts on itself")

    def test_an_open_circuit_skips_the_NEXT_ROUND_immediately(self):
        # §5.1's word is "immediately". The first version's rounds ran
        # SERIALLY, so a circuit that opened partway through round 2 let
        # three more steps be CALLED anyway, burning their full budgets
        # — 12 of a measured 16 seconds. With the round submitted as a
        # unit the boundary is what this witnesses, and it is the
        # boundary that carries the cost.
        called = []
        health = P.ProviderHealth()
        def call(step, prompt, on_progress):
            called.append(step)
            on_progress()
            if step == "u1":
                return _claim(step)
            raise RuntimeError("provider down")
        self._run(call, health=health)
        after_open = [s for s in called if s in ("u6", "u7", "u8")]
        self.assertEqual(after_open, [],
                         f"steps {after_open} were called after the "
                         "circuit had already opened")

    def test_the_u1_gate_is_NOT_bypassed_when_round_one_is_skipped(self):
        # The gate check sat after a `continue`, so a breaker-skipped
        # round 1 jumped past it: seven model calls and seven UNERASABLE
        # ai_runs rows — including a drafted work-order packet — on a
        # report U1 exists to stop.
        clock = [1000.0]
        health = P.ProviderHealth(clock=lambda: clock[0])
        for _ in range(P.BREAKER["min_samples"]):
            health.record(False)
        called = []
        def call(step, prompt, on_progress):
            called.append(step)
            on_progress()
            return _claim(step)
        out = self._run(call, health=health)
        self.assertEqual(called, [], "the circuit was open — nothing may "
                                     "have been called at all")
        self.assertEqual(len(out["claims"]), 1,
                         "U1 gates even when it was SKIPPED, not answered")

    def test_the_degraded_cause_is_the_real_cause(self):
        # §5.1 created `{cause}` to carry the cause. A constant
        # "abstention" is a tautology — and §5.1a(iv) changes the
        # REPORTER-FACING intake surface when the breaker is open, so a
        # reader that cannot tell a breaker from bad JSON cannot act.
        def call(step, prompt, on_progress):
            on_progress()
            if step == "u1":
                return _claim(step)
            return {"nonsense": True}
        out = self._run(call)
        self.assertIn("invalid_output", out["causes"])
        payload = self._q("SELECT payload FROM spine.event_staging "
                          "WHERE card_id = %s AND literal = "
                          "'understand.pipeline_degraded'", self.card)[0][0]
        self.assertIn("invalid_output", payload["cause"])
        self.assertNotEqual(payload["cause"], "abstention")

    # ── §5.1's OTHER routing rules, which abstention does not cover ───
    def test_unknown_no_match_and_low_confidence_reach_an_operator(self):
        # §5.1's table: "`unknown` or low confidence → triage_review";
        # "Ambiguity above threshold → operator disambiguation task;
        # never a guessed entity." These are schema MEMBERS, not
        # Registry thresholds — routing only on abstention returned them
        # as `continue`, reaching no operator at all.
        for label, mutate in (
                ("u2 unknown", lambda s, c: c.update(leaf="unknown")
                    if s == "u2" else None),
                ("u3 no_match", lambda s, c: c.update(no_match=True)
                    if s == "u3" else None),
                ("low confidence", lambda s, c: c.update(confidence=0.01))):
            with self.subTest(label):
                with self.conn.cursor() as cur:
                    cur.execute("INSERT INTO spine.cards (tenant_id) VALUES "
                                "(%s) RETURNING card_id", (T,))
                    self.card = str(cur.fetchone()[0])
                def call(step, prompt, on_progress, _m=mutate):
                    on_progress()
                    c = _claim(step)
                    _m(step, c)
                    return c
                self.assertEqual(self._run(call)["route"], "triage_review",
                                 f"{label} reached no operator")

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

    def test_the_rounds_are_actually_PARALLEL(self):
        # Claimed in three places and true in none: the first version
        # blocked on each future before returning, so peak concurrency
        # was 1 and eight serial steps blew both of §8.1's numbers.
        live, peak, lock = [0], [0], threading.Lock()
        def call(step, prompt, on_progress):
            with lock:
                live[0] += 1
                peak[0] = max(peak[0], live[0])
            on_progress()
            time.sleep(0.15)
            with lock:
                live[0] -= 1
            return _claim(step)
        self._run(call)
        self.assertGreater(peak[0], 1,
                           "round 2 ran its four steps one after another "
                           "— the DAG the law sizes its budget on is not "
                           "the DAG that was built")

    def test_a_degraded_LATER_round_still_frees_the_card_in_time(self):
        # THE PROMISE, measured where it actually lives. The first
        # timing test hung EVERY step, so U1 abstained, the gate broke,
        # and it timed exactly one budget — never reaching the rounds
        # where the breach was.
        P.BUDGETS["first_progress_seconds"] = 0.4
        try:
            def call(step, prompt, on_progress):
                if step == "u1":
                    on_progress()
                    return _claim(step)
                time.sleep(30)            # rounds 2 and 3 hang
                return _claim(step)
            started = time.monotonic()
            out = self._run(call)
            elapsed = time.monotonic() - started
        finally:
            P.BUDGETS["first_progress_seconds"] = 4.0
        self.assertLess(elapsed, 3.0,
                        f"the card waited {elapsed:.1f}s — a whole round "
                        "must share ONE first-progress deadline, not "
                        "serialise four of them")
        self.assertEqual(len(out["claims"]), 8, "nothing may be lost")

    def test_a_missing_model_pin_or_prompt_is_REFUSED_not_defaulted(self):
        # Silent defaults wrote ("fake-model","v0") and sha256(b"") into
        # a table that is immutable-at-rest, so a caller who forgot
        # sealed a permanent falsehood into the row §6.6 and AC-9 make
        # the answer to "what did the system know at time T?".
        def call(step, prompt, on_progress):
            on_progress()
            return _claim(step)
        with self.assertRaises(TypeError):
            P.run_pipeline(self.conn, tenant_id=T, card_id=self.card,
                           call=call, prompts={"u1": "p"},
                           input_refs=["report:1"])
        with self.assertRaises(ValueError):
            P.run_pipeline(self.conn, tenant_id=T, card_id=self.card,
                           call=call, prompts={}, input_refs=["report:1"],
                           model_for=lambda s: ("m", "v"))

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
