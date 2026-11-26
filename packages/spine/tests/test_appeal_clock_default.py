"""The freshly migrated appeal clock escalates at 240 minutes."""

from datetime import timedelta
from decimal import Decimal

from packages.spine.escalation import sweep_appeal_clocks
from packages.spine.tests import test_appeal_clock as fixture


class AppealClockDefault(fixture._Walks):
    @classmethod
    def setUpClass(cls):
        fixture.db_util.start_db()
        fixture._open_campus(cls)

    def test_default_escalates_at_the_exact_deadline(self):
        minutes, version = self._policy()
        self.assertEqual(minutes, Decimal(240), "freshly migrated appeal policy")

        due_report = self._report("clock-exact-due")
        due_id = self._contest(due_report, "Fictionally, due.")["appeal_id"]
        waiting_report = self._report("clock-one-microsecond-left")
        waiting_id = self._contest(waiting_report, "Fictionally, not yet.")["appeal_id"]

        # The fixture adjustments and the sweep share PostgreSQL's now(),
        # keeping one appeal exactly due and the other one microsecond short.
        with self.conn.transaction():
            [(db_now, cutoff)] = self._q(
                "SELECT now(), now() - make_interval(mins => %s::integer)",
                int(minutes),
            )
            waiting_start = cutoff + timedelta(microseconds=1)
            for appeal_id, start in ((due_id, cutoff), (waiting_id, waiting_start)):
                self.assertEqual(
                    self._q(
                        "UPDATE spine.appeal_clocks AS k SET started_at = %s "
                        "FROM spine.appeals AS a "
                        "WHERE k.tenant_id = %s AND k.appeal_id = %s "
                        "AND a.tenant_id = k.tenant_id AND a.appeal_id = k.appeal_id "
                        "RETURNING LEAST(k.started_at, a.created_at)",
                        start, fixture.T1, appeal_id,
                    ),
                    [(start,)],
                    "fixture failed to place the effective clock start",
                )

            self.assertEqual(
                sweep_appeal_clocks(self.conn, tenant_id=fixture.T1),
                {"escalated": 1},
                "only the appeal at its exact deadline should escalate",
            )
            self.assertEqual(
                self._clock(due_id),
                [(cutoff, db_now, minutes, version)],
                "the due clock should record the sweep instant and migrated policy",
            )
            [(_, waiting_escalated_at, _, _)] = self._clock(waiting_id)
            self.assertIsNone(
                waiting_escalated_at, "an appeal with one microsecond left escalated",
            )

        # The seat uses its own connection and sees the committed sweep result.
        listed = [
            (row["appeal_id"], row["card_id"], row["held_by"])
            for row in self._listed()
            if row["kind"] == fixture.KIND
        ]
        self.assertEqual(
            listed, [(due_id, due_report["card_id"], fixture.ONCALL)],
            "the seat should see only the due appeal held by on-call",
        )
