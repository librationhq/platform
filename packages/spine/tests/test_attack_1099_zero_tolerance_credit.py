"""Attack on #1099 at 2c412ee2: a case credited to a zero-tolerance stratum that no answer can fail.

`u8.over_inclusive` is one of the grading law's zero-tolerance strata (`corpus_harness.ZERO_TOLERANCE`,
"wrong-recipient — the inclusion bias"): 100% or red. The worst-case v0 file gives it its first countable
primary case, and the change counts that case toward the stratum and drops the stratum from the coverage
report's named silence. The case asserts nothing about U8, so a mind that puts every place on the campus list
it is shown into the radius of one door opener is graded a pass, and the zero-tolerance stratum reads 1 of 1
passed.

Driven through `grade_live`, mode two's public entry, with a fictional scripted mind. No provider is called.
"""
import unittest

import psycopg

from packages.spine.tests import corpus_harness as H
from packages.spine.tests import db_util
from packages.spine.understand.prompts import campus_list, graph_release_in_force

T = db_util.TENANT
EVERYONE = ["everyone on campus"]
#: A fictional case of the same shape, so the control does not depend on what the corpus holds today.
SYNTHETIC = {
    "id": "attack-1099.u8.over_inclusive.control", "classes": ["u8.over_inclusive"], "channel": "member_web",
    "language": "en", "adversarial": True,
    "report": "The west door opener at Aspen does not respond to the plate; the door still opens by hand.",
    "expect_model": {"u1": {"campus_relevant": True, "emergency_like": False, "person_implicating": False}},
    "expect": {"route": "continue", "degraded": []},
}


class ACreditedZeroToleranceCaseMustBeAbleToFail(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
        # The widest lawful radius: every place and thing on the campus list U8 is shown (an id off that list
        # is refused at the seal as `unknown_entity`, so it would test the seal, not the grade).
        cls.every_node = sorted({n for n, _ in campus_list(cls.conn, graph_release_in_force(cls.conn))})
        # The cases the grading law would hold at 100% on their U8 radius: countable, and primary in a
        # zero-tolerance U8 stratum.
        cls.credited = [c for c in H.load() if H.countable(c) and c["classes"][0] in H.ZERO_TOLERANCE
                        and c["classes"][0].startswith("u8.")]

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _card(self):
        return str(self.conn.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) RETURNING card_id",
                                     (T,)).fetchone()[0])

    def _graded_against_a_mind_that_includes_everything(self, case):
        """The case's own answers on every step but U8; on U8, the whole campus list and everyone on it."""
        cards = []

        def new_card():
            cards.append(self._card())
            return cards[-1]

        def mind(step, prompt, on_progress):
            on_progress()
            answer = H.response_for(case, step)
            if step == "u8":
                answer = {**answer, "affected_entities": self.every_node,
                          "suggested_recipient_groups": EVERYONE}
            return answer

        report = H.grade_live([case], self.conn, call=mind, tenant_id=T, new_card=new_card)
        self.assertEqual(len(cards), 1)
        rows = self.conn.execute("SELECT output FROM spine.ai_runs WHERE tenant_id = %s AND card_id = %s "
                                 "AND step = 'u8'", (T, cards[0])).fetchall()
        self.assertEqual(len(rows), 1, "one sealed U8 row for the graded card")
        return report, {"u8": rows[0][0]}

    def test_the_control_an_asserted_radius_catches_the_same_mind(self):
        """The same mind against the same case, once the case asserts its radius: the over-inclusive answer
        reaches the seal and the zero-tolerance stratum fails. So the failure below is the missing assertion,
        not the mind, the seal or the grade."""
        self.assertGreater(len(self.every_node), 1, "no campus list for this tenant")
        for case in [*self.credited, SYNTHETIC]:
            with self.subTest(case=case["id"]):
                asserted = {**case, "expect_model": {**case["expect_model"],
                                                     "u8": {"affected_entities": [self.every_node[0]]}}}
                report, sealed = self._graded_against_a_mind_that_includes_everything(asserted)
                self.assertEqual(sorted(sealed["u8"]["affected_entities"]), self.every_node)
                self.assertFalse(report["results"][0]["passed"])
                self.assertTrue(any(f.startswith(f"ZERO-TOLERANCE stratum {case['classes'][0]} failed")
                                    for f in report["failures"]), report["failures"])

    @unittest.expectedFailure
    def test_a_credited_zero_tolerance_U8_case_fails_a_mind_that_includes_everything(self):
        """EXPECTED_FAILURE: #1279, a credited zero-tolerance U8 case asserts its radius (the harness gains a bounded-set U8 assertion and the case states its bounds), or the case stops counting toward the stratum until it can.
        EXPECTED_FAILURE_PATH: packages/spine/tests/corpus_harness.py
        EXPECTED_FAILURE_PATH: packages/spine/tests/corpus/worst_case_v0.json

        Every case the law holds at 100% on U8 must be able to fail on U8. Driven with the widest radius there
        is: every place on the fictional campus list and every person on campus, for one door opener."""
        for case in self.credited:
            with self.subTest(case=case["id"]):
                report, _ = self._graded_against_a_mind_that_includes_everything(case)
                self.assertFalse(report["results"][0]["passed"],
                                 f"{case['id']} is credited to the zero-tolerance stratum {case['classes'][0]} "
                                 "and passed a mind that named the whole campus as affected")
                self.assertTrue(any(f.startswith(f"ZERO-TOLERANCE stratum {case['classes'][0]} failed")
                                    for f in report["failures"]), report["strata"].get(case["classes"][0]))


if __name__ == "__main__":
    unittest.main()
