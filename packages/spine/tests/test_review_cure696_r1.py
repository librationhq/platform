"""THE ATTACK ON ISSUE 696'S CHANGE, ROUND ONE: her page reads an appeal as
answered from the answer's columns of its row, and the application's own
role can still write those columns alone.

The change makes the transition into `answered` the schema's to judge: the
row's state becomes `answered` only together with its one sealed
`appeal.answered`. But her receipt page (`appeal.contests`, `appeal.receipt`,
both through `appeal._said`) does not read the state: it reads
`answer_class` and the staged answer's payload. 0004's CHECK binds
`answer_class` and `answered_by` only once the state is `answered`, 0112
guards them only once she is answered, and 0153 judges only the transition.
So the application's role (0116 grants it UPDATE) writes `answer_class` and
`answered_by` to her contest while it is still unanswered, and her page,
read with only her receipt, fails: `_said` reads the payload of an answer
that does not exist. Her contest is still unanswered in the record (listed,
escalated, paged); only her page is broken.

Fictional campus, seats and member only (`test_appeal_clock`'s). No clock is
read; nothing is held open by a wait.
"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests.test_appeal_answered_only_with_its_seal import (  # noqa: E402,E501
    HELD, MARK, ONCALL, T1, _Seal)
from packages.spine.tests.test_journey_1_member_reports import (  # noqa: E402
    _page_texts)


class TheAnswersColumnsWrittenAlone(_Seal):
    """The role writes the answer's columns to her unanswered appeal; her
    page, read with only her receipt, must still answer, and truly."""

    def _page(self, receipt):
        """Her page as a stranger's browser reads it: the server's error is
        an answer (500), not an exception raised into this test."""
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        client = TestClient(app, raise_server_exceptions=False)
        self.addCleanup(client.close)
        return client.get(f"/r/{receipt}")

    @unittest.expectedFailure
    def test_OPEN_her_page_still_answers_when_the_role_writes_the_answer_s_columns_to_her_unanswered_contest(self):  # noqa: E501
        """OPEN: the fault was there before this change (the same write and
        the same page fail on the base), and the change neither touches
        `_said` nor the columns' write; it waits for the rest of #696.
        EXPECTED_FAILURE: #696, her page reads an appeal as answered only from its answered state and its one sealed appeal.answered, or the schema refuses the answer's columns on an appeal that is not answered, so a write of answer_class alone never fails her page
        EXPECTED_FAILURE_PATH: packages/spine/appeal.py
        """
        app = self._app_login()
        mine = self._report("open-columns")
        aid = self._contest(mine, "Fictionally, nobody told me the annex "
                                  "was shut.")["appeal_id"]
        asked = self._unanchored("open-columns-q@example.edu",
                                 "Fictionally, nobody told me about the "
                                 "north annex.", where="north annex")
        for name, receipt, appeal_id in (
                ("a contest of her report", mine["receipt"], aid),
                ("a question with no object", asked["receipt"],
                 asked["appeal_id"])):
            with self.subTest(name):
                holder = self._holder(appeal_id)
                self.assertEqual(holder, ONCALL, "fixture: not held")
                before = self._page(receipt)
                self.assertEqual(before.status_code, 200, before.text)
                self.assertIn(f"{HELD} {MARK}", _page_texts(before.text))
                app.execute(
                    "UPDATE spine.appeals SET answer_class = 'covered', "
                    "answered_by = %s WHERE tenant_id = %s AND "
                    "appeal_id = %s", (holder, T1, appeal_id))
                # the record still says she is unanswered: no act, the
                # state unmoved, still on her holder's list
                self.assertEqual(self._row(appeal_id),
                                 [("routed", holder, "covered", holder)])
                self.assertEqual(self._acts(appeal_id), [])
                self.assertIn(appeal_id, self._open_for(holder))
                after = self._page(receipt)
                self.assertEqual(
                    after.status_code, 200,
                    "her page fails once the role writes the answer's "
                    "columns to her unanswered appeal")
                self.assertIn(f"{HELD} {MARK}", _page_texts(after.text),
                              "her page no longer says her appeal is held "
                              "and unanswered")


if __name__ == "__main__":
    unittest.main()
