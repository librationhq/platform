"""THE ATTACK ON THE CORPUS GRADER'S U5 LEG (pull request #1025), by a reviewer who built none of it.

#1025 makes the grader's structural-skip check read the production pair (`not_dispatched` + `no_recall_producer`), so
a refusal or a timeout carrying the skip's kind is no longer graded as the step nobody asked. The attack held that on
the candidate. It found one OPEN defect beside it, which the change neither makes nor reaches, and which issue #1026
records: the grader's U5 leg also reads the PACKET-WIDE outage-cause list, so when another step truly fails to start
(the OS refuses its thread, `not_dispatched` with no kind) a correctly authored case is graded a U5 disagreement while
U5 itself was correctly skipped. An evaluation can therefore reject correct handling of a card.

THE DOOR. Every run is the real `run_pipeline` through `corpus_harness.run` on the fictional fixture database, and the
verdict is `corpus_harness.disagreements`, the public scorer `grade_live` also calls. The one seam injected is the one
the pipeline names for it: `pipeline._spawn` refuses U7's thread, as the OS does. Fictional data only: the committed
fictional case `ch.sms.lighting.01`, re-authored to expect what the machine does with that failure.
"""
import contextlib
import unittest

import psycopg

from packages.spine.tests import corpus_harness as H
from packages.spine.tests import db_util
from packages.spine.understand import pipeline as P

T = db_util.TENANT


@contextlib.contextmanager
def _u7_thread_refused():
    real_spawn = P._spawn

    def refusing_spawn(call, step, prompt, slot):
        if step == "u7":
            raise RuntimeError("fictional: can't start new thread")
        return real_spawn(call, step, prompt, slot)
    P._spawn = refusing_spawn
    try:
        yield
    finally:
        P._spawn = real_spawn


class AnotherStepsLaunchFailureIsNotU5s(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
        base = next(c for c in H.load() if c["id"] == "ch.sms.lighting.01")
        cls.case = {**base, "id": "ch.sms.lighting.01.u7_not_started",
                    "expect": {**base["expect"], "route": "triage_review",
                               "degraded": ["u7"],
                               "abstained": {"u7": {"cause": "not_dispatched"}}},
                    "expect_model": {k: v for k, v in base["expect_model"].items()
                                     if k != "u7"}}
        H.validate(cls.case)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _run(self):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) RETURNING card_id", (T,))
            card_id = str(cur.fetchone()[0])
        with _u7_thread_refused():
            out = H.run(self.conn, self.case, tenant_id=T, card_id=card_id)
        with self.conn.cursor() as cur:
            cur.execute("SELECT step, output FROM spine.ai_runs WHERE card_id = %s", (card_id,))
            rows = dict(cur.fetchall())
            cur.execute("SELECT payload FROM spine.event_staging WHERE card_id = %s "
                        "AND literal = 'understand.pipeline_degraded'", (card_id,))
            payload = cur.fetchone()[0]
        return out, rows, payload

    def test_the_machine_records_U7_failing_and_U5_skipped(self):
        """The premise, held by the record: the case's expectation is what the machine did."""
        out, rows, payload = self._run()
        self.assertEqual(out["route"], "triage_review")
        self.assertEqual(out["degraded"], ["u7"])
        self.assertEqual(out["causes"], ["not_dispatched"])
        self.assertTrue(P._structurally_skipped(out["claims"]["u5"]))
        self.assertEqual((rows["u5"]["cause"], rows["u5"]["failure_kind"]),
                         ("not_dispatched", P.NO_INPUT_KIND))
        self.assertEqual((rows["u7"]["cause"], rows["u7"].get("failure_kind")), ("not_dispatched", None))
        self.assertEqual(payload["steps_degraded"], ["u7"])
        self.assertEqual(payload["cause"], ["not_dispatched"])
        # Every other leg of the grader already agrees: the one disagreement is U5's, which the mark below names.
        self.assertEqual([m for m in H.disagreements(self.case, out) if ": u5 — " not in m], [])

    @unittest.expectedFailure
    def test_a_correct_case_is_graded_correct_when_another_step_fails_to_start(self):
        """U5 was skipped as the law says and did not cause the outage, so the correct case has no disagreement.

        Today the grader says `u5 — a step nobody asked was published as a degraded pass / an outage cause`, because
        it reads `out["causes"]`, the whole packet's list, where U7's `not_dispatched` sits.

        EXPECTED_FAILURE: #1026, the corpus grader's U5 leg attributes another step's real `not_dispatched` to a correctly skipped U5
        EXPECTED_FAILURE_PATH: packages/spine/tests/corpus_harness.py
        """
        out, _, _ = self._run()
        self.assertEqual(H.disagreements(self.case, out), [])


if __name__ == "__main__":
    unittest.main()
