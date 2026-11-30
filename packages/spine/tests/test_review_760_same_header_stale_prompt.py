"""Two distinct reports can share the displayed channel and receipt second."""
import unittest

import psycopg

from packages.spine.tests import test_tranche_u7_acquisition as fixture
from packages.spine.understand.runs import prompt_hash


class SameHeaderStalePrompt(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixture.db_util.start_db()
        cls.addClassCleanup(fixture.db_util.stop_db)

    def test_stale_u7_prompt_does_not_attribute_another_report_with_the_same_header(self):
        runner = fixture.TrancheSourceAcquisition()
        runner.setUp()
        self.addCleanup(runner.doCleanups)
        original_words = runner.case["report"]
        old_row = runner.run_case({fixture.FIELD: "member_sms received " + fixture.STAMP})
        old_prompt = runner.prompts[-1]
        old_capture = old_row["u7_source_capture"]
        self.assertEqual(old_capture["status"], "observed")
        self.assertIn(original_words, old_prompt.user)

        new_words = "The fictional lift at Cedar Hall is making a grinding noise."
        self.assertNotEqual(original_words, new_words)
        runner.case = {**runner.case, "id": "fictional.second.same-receipt", "report": new_words}
        def stale_prompt(conn, card, step, *args, **kwargs):
            if step == "u7":
                return old_prompt
            return fixture.prompts_for(conn, card, step, *args, **kwargs)

        second_answer = f'member_sms received "{fixture.STAMP}"'
        row = runner.run_case({fixture.FIELD: second_answer}, builder=stale_prompt)
        self.assertEqual(runner.prompts[-1], old_prompt)
        self.assertNotIn(new_words, runner.prompts[-1].user)
        with psycopg.connect(fixture.db_util.DSN) as conn:
            reports = conn.execute(
                "SELECT r.report_id,r.card_id,r.received_at,r.source_channel,r.content_text,"
                "a.run_id,a.prompt_hash,a.output->>'abstained' "
                "FROM spine.reports r JOIN spine.ai_runs a USING (tenant_id,card_id) "
                "WHERE a.step='u7' AND r.content_text IN (%s, %s)",
                (original_words,new_words)).fetchall()
        previous = next(r for r in reports if str(r[0]) == old_capture["report_id"])
        current, = (r for r in reports if r[4] == new_words)
        self.assertNotEqual(previous[0], current[0])
        self.assertNotEqual(previous[1], current[1])
        self.assertNotEqual(previous[5], current[5])
        self.assertEqual(previous[2:4], current[2:4])
        self.assertEqual(previous[6], current[6])
        self.assertEqual(current[6], prompt_hash(old_prompt))
        self.assertNotEqual(current[7], "true")
        capture = row["u7_source_capture"]
        if capture["status"] == "observed":
            self.assertEqual((capture["report_id"], capture["run_id"], capture[fixture.FIELD]),
                             (str(current[0]), str(current[5]), second_answer))
            self.assertNotEqual(capture["report_id"], str(previous[0]))
        self.assertEqual(capture["status"], "unavailable",
                         "the dispatched report belongs to the prior card, despite its identical receipt header")
