"""THE ATTACK ON THE APPEAL'S CLOCK (issue #634, pull request #713), round
one, on head e4d0bb9279da89384652aeab2dfca6ad080fa6ae. The witness kept
here was OPEN, owned by #696, and is cured.

The change claims that her answer is the only road that ends or delays her
escalation: the guard of 0141 refuses every other write to
`spine.appeal_clocks`, the schema bounds the clock so that "no setting,
written by any role, keeps an unanswered appeal silent for more than a day",
and one appeal that cannot be escalated never silences the others. The
witness below writes, as the application's own role (a real login of
`spine_app` on this test database only, as `test_appeal_clock`'s round-two
witnesses take it), the appeal's own row, which main admits, and then reads
the invariant the issue states: "At every moment an unanswered appeal has
either time left on its clock or an open escalation."

It accepts any cure: the write refused by the database, or the write
admitted and the appeal still escalated and listed. The state is held open
by rows, never by the machine's speed. Every identity, campus, seat and
endpoint is fictional; nothing here prints a person's data.
"""
import unittest

import psycopg

from packages.spine.tests import db_util
from packages.spine.tests import test_appeal_clock as clock

T1 = clock.T1


class _Attack(clock._Walks):
    """Shared helpers; no tests of its own."""

    _app_login = clock.AppealClock._app_login

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        clock._open_campus(cls)

    def _admitted(self, app, sql, *params):
        """The write as the application's role: True if the database took
        it, False if it refused it (any refusal is a cure)."""
        try:
            app.execute(sql, params)
        except psycopg.DatabaseError:
            return False
        return True


class AnswerWrittenByTheRole(_Attack):
    def test_OPEN_her_escalation_closes_only_under_a_named_human_s_SEALED_answer(self):  # noqa: E501
        """Cured (#696). "Open" is computed as escalated AND without a
        matching sealed human `appeal.answered` (`read_stale_tasks`,
        `sweep_appeal_clocks`, the page arm). Even if the application's role
        writes an appeal's answer columns directly (0112 admits
        opened/routed -> answered with a class and a name), no unsealed row
        write ends her escalation: she stays listed in the seat's open clocks
        and paged because no sealed `appeal.answered` by a named human seat
        backs the row.
        """
        app = self._app_login()
        mine, contest, _ = self._escalated("forged-answer")
        appeal_id = contest["appeal_id"]
        admitted = self._admitted(
            app, "UPDATE spine.appeals SET state = 'answered', "
                 "answer_class = 'covered', answered_by = %s "
                 "WHERE tenant_id = %s AND appeal_id = %s",
            clock.SEAT, T1, appeal_id)
        sealed = self._q(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s "
            "AND literal = 'appeal.answered' AND payload->>'appeal_id' = %s",
            T1, appeal_id)[0][0]
        self.assertTrue(
            len(self._mine(appeal_id)) == 1 or sealed == 1,
            "a row write by the application's role "
            f"(admitted={admitted}) ended her escalation with no sealed "
            "answer: she is no longer listed for the seat or paged, and no "
            "named human answered her")


if __name__ == "__main__":
    unittest.main()
