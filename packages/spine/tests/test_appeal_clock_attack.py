"""THE ATTACK ON THE APPEAL'S CLOCK (issue #634, pull request #713), round
one, on head e4d0bb9279da89384652aeab2dfca6ad080fa6ae. Three BLOCKING
witnesses, one OPEN with no owning issue yet, and one OPEN owned by #696.

The change claims that her answer is the only road that ends or delays her
escalation: the guard of 0141 refuses every other write to
`spine.appeal_clocks`, the schema bounds the clock so that "no setting,
written by any role, keeps an unanswered appeal silent for more than a day",
and one appeal that cannot be escalated never silences the others. Each
witness below writes, as the application's own role (a real login of
`spine_app` on this test database only, as `test_appeal_clock`'s round-two
witnesses take it), one value the guard or the CHECK ADMITS (the last
writes the appeal's own row, which main admits), and then reads
the invariant the issue states: "At every moment an unanswered appeal has
either time left on its clock or an open escalation."

Each witness accepts any cure: the write refused by the database, or the
write admitted and every appeal still escalated and listed. The state is
held open by rows (a start moved earlier, a policy row, a clock row), never
by the machine's speed. Every identity, campus, seat and endpoint is
fictional; nothing here prints a person's data.

One class per witness, each on its own database, so a poisoned row of one
can never reach another.
"""
import json
import unittest

import psycopg

from packages.spine.tests import db_util
from packages.spine.tests import test_appeal_clock as clock

T1 = clock.T1
#: Past the longest clock the schema admits (1440 minutes), so an appeal
#: this old is silent "for more than a day" under any admitted setting.
PAST_A_DAY = 1500
#: An instant the guard admits for a start moved earlier (it is finite, and
#: earlier), and that the product's own reader cannot hold: Python's
#: datetime begins at year 1.
BEFORE_YEAR_ONE = "0044-03-15 00:00:00+00 BC"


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

    def _still_silent(self, *appeal_ids):
        """THE INVARIANT for appeals each witness has made older than any
        clock the schema admits (more than 1440 minutes, by construction):
        those of `appeal_ids` that are unanswered and have no escalation,
        so neither time left nor an escalation. Read by SQL, which holds
        any instant and reads no policy value."""
        return sorted(a for (a,) in self._q(
            "SELECT a.appeal_id::text FROM spine.appeals a "
            "LEFT JOIN spine.appeal_clocks k ON k.tenant_id = a.tenant_id "
            "  AND k.appeal_id = a.appeal_id "
            "WHERE a.tenant_id = %s AND a.state <> 'answered' "
            "  AND k.escalated_at IS NULL "
            "  AND a.appeal_id::text = ANY(%s)", T1, list(appeal_ids)))

    def _open_clocks(self):
        """The seat's read of every open clock, as a signed-in seat, with
        the server's failure returned as a status rather than raised."""
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        seat = TestClient(app, raise_server_exceptions=False)
        r = seat.post("/api/console/session/login",
                      json={"handle": clock.SEAT, "password": clock.PW})
        self.assertEqual(r.status_code, 200, r.text)
        r = seat.get("/api/console/stale")
        seat.close()
        return r


class StartBeforeYearOne(_Attack):
    def test_a_clock_start_moved_EARLIER_into_a_year_before_one_never_SILENCES_the_campus(self):  # noqa: E501
        """BLOCKING. The guard lets a start move earlier without bound
        (0141, `NEW.started_at > OLD.started_at` refuses only later, and
        `appeal_clock_instants_finite` admits any finite instant). The
        application's role moves ONE appeal's start to a year before one.
        The sweep's read of every due appeal returns
        `LEAST(k.started_at, a.created_at)` to Python (`escalation.py`,
        `sweep_appeal_clocks`), which cannot hold that instant, so the organ
        raises before its per-appeal loop: no other appeal on the campus is
        escalated, listed or paged, on this beat or any later one, until a
        seat happens to answer that one appeal (nothing names it). The
        start can never be moved back (the guard refuses a later start for
        every role, the owner's and in replica mode too)."""
        app = self._app_login()
        honest = self._contest(self._report("year-one-honest"),
                               "Fictionally, nobody answered me.")["appeal_id"]
        other = self._contest(self._report("year-one-other"),
                              "Fictionally, nobody answered me either.")
        other = other["appeal_id"]
        self._age(honest, minutes=PAST_A_DAY)
        self._age(other, minutes=PAST_A_DAY)
        admitted = self._admitted(
            app, "UPDATE spine.appeal_clocks SET started_at = %s::timestamptz "
                 "WHERE tenant_id = %s AND appeal_id = %s",
            BEFORE_YEAR_ONE, T1, other)
        out = self._beat()
        self.assertEqual(
            self._still_silent(honest, other), [],
            "one clock row the application's role may write (its start moved "
            f"earlier, admitted={admitted}) stopped the appeal clock for the "
            "whole campus: unanswered appeals past a day have neither time "
            "left nor an escalation; the beat said only "
            f"{out['errors'].get('appeal_clock')!r}")
        self.assertEqual(len(self._mine(honest)), 1,
                         "her escalation is not listed for the seat")


class EscalationBeforeYearOne(_Attack):
    def test_an_escalation_dated_before_year_one_never_BLINDS_the_seat_s_read_of_every_open_clock(self):  # noqa: E501
        """BLOCKING. A first escalation must be dated no later than the
        database's clock and no earlier than its start (0141); with the
        start moved earlier without bound, the application's role writes
        one escalation dated before year one. The seat's read of every open
        clock (`GET /api/console/stale`, `read_stale_tasks`' new second
        statement) loads `escalated_at` into Python and fails: the read
        answers 500, and with it the card's own waiting clock (floor 4,
        listed by main today) and every honest appeal escalation vanish
        from the one read the issue gives the seat."""
        app = self._app_login()
        mine = self._report("blind-card")
        self._q("UPDATE spine.cards SET created_at = now() - interval "
                "'300 minutes' WHERE tenant_id = %s AND card_id = %s", T1,
                mine["card_id"])
        honest = self._contest(mine, "Fictionally, I was not told.")
        honest = honest["appeal_id"]
        forged = self._contest(self._report("blind-forged"),
                               "Fictionally, I was not told either.")
        forged = forged["appeal_id"]
        self._age(honest)
        self.assertEqual(self._beat()["errors"], {})
        admitted = self._admitted(
            app, "UPDATE spine.appeal_clocks SET started_at = %s::timestamptz, "
                 "escalated_at = %s::timestamptz + interval '1 second', "
                 "clock_minutes = 240, clock_version = 1 "
                 "WHERE tenant_id = %s AND appeal_id = %s",
            BEFORE_YEAR_ONE, BEFORE_YEAR_ONE, T1, forged)
        r = self._open_clocks()
        self.assertEqual(
            r.status_code, 200,
            "one escalation row the application's role may write "
            f"(admitted={admitted}) made the seat's read of every open clock "
            f"fail ({r.status_code}): the card's own waiting clock and every "
            "unanswered appeal's escalation are hidden from the seats")
        listed = r.json()["tasks"]
        self.assertIn(("card_waiting_received", mine["card_id"]),
                      {(t["kind"], t["card_id"]) for t in listed})
        self.assertIn(honest, [t.get("appeal_id") for t in listed])
        if admitted:
            self.assertIn(forged, [t.get("appeal_id") for t in listed])


class ClockTooSmallToHold(_Attack):
    def test_a_clock_the_schema_ADMITS_never_keeps_EVERY_appeal_silent_past_a_day(self):  # noqa: E501
        """BLOCKING. The CHECK arm admits any `minutes` above 0 in numeric
        (0141, `(value->>'minutes')::numeric > 0`); the sweep reads the value
        as a Python float (`escalation.py`, `minutes = value["minutes"]`),
        so 1e-400 is 0.0 there: every unanswered appeal is due, and every
        escalation it writes is refused by `appeal_clock_minutes_positive`.
        The row is global, so no appeal on any campus is escalated, listed
        or paged on any beat while it stands: the setting the change bounds
        "so that no setting keeps an unanswered appeal silent for more than
        a day" keeps every one silent for as long as it stands."""
        app = self._app_login()
        self.addCleanup(
            self._q, "UPDATE spine.send_policy SET value = '{\"minutes\": "
                     "240}' WHERE policy_key = 'appeal_answer_escalation'")
        appeal_id = self._contest(self._report("too-small"),
                                  "Fictionally, my contest waits.")["appeal_id"]
        self._age(appeal_id, minutes=PAST_A_DAY)
        admitted = self._admitted(
            app, "UPDATE spine.send_policy SET value = %s::jsonb, "
                 "version = version + 1 "
                 "WHERE policy_key = 'appeal_answer_escalation'",
            '{"minutes": 1e-400}')
        out = self._beat()
        self.assertEqual(
            self._still_silent(appeal_id), [],
            "a clock value the schema admits, written by the application's "
            f"role (admitted={admitted}), kept an unanswered appeal past a "
            "day with neither time left nor an escalation; the beat said "
            f"only {out['errors'].get('appeal_clock')!r}")
        self.assertEqual(len(self._mine(appeal_id)), 1,
                         "her escalation is not listed for the seat")


class StartInTheFuture(_Attack):
    @unittest.expectedFailure
    def test_OPEN_a_clock_row_inserted_with_a_start_in_the_FUTURE_never_blocks_an_old_appeal_s_escalation(self):  # noqa: E501
        """OPEN. An appeal opened before 0141 has no clock row until the
        sweep escalates it (the sweep clocks it from its own `created_at`).
        The guard bounds a start moved by an UPDATE (never later) and a
        FIRST escalation (never before its start), but not the start of an
        INSERTED row: the application's role inserts its clock row with a
        start a century ahead. The sweep still finds her due (it measures
        from `LEAST(started_at, created_at)`), and its own write is then
        refused every beat ("not dated before her clock started"), so she
        is never escalated, listed or paged. OPEN, not blocking: only an
        appeal opened before 0141 and not yet escalated has no clock row
        (a database that held unanswered appeals when 0141 landed, for at
        most one clock after it); no campus is deployed.
        EXPECTED_FAILURE: no owning issue yet; the guard refuses an inserted clock row whose start is after the database's clock, or the sweep's escalation moves the start to LEAST(started_at, created_at), so no clock row can block an overdue appeal's escalation
        EXPECTED_FAILURE_PATH: db/migrations/0141_an_unanswered_appeal_is_never_silent.sql
        EXPECTED_FAILURE_PATH: packages/spine/escalation.py
        """
        app = self._app_login()
        # the shape a database holds at landing: an appeal opened before
        # 0141, with no clock row (the owner writes the old writer's rows,
        # as `test_appeal_clock`'s landing witness does)
        [(card,)] = self._q("INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                            "RETURNING card_id::text", T1)
        [(old,)] = self._q(
            "INSERT INTO spine.appeals (tenant_id, card_id, opened_by, "
            "concerns, state, created_at) VALUES (%s, %s, "
            "'future-start@example.edu', %s, 'opened', now() - "
            "make_interval(mins => %s)) RETURNING appeal_id::text", T1, card,
            json.dumps({"uncovered_claim": {"description": "Fictional.",
                                            "where": None, "when": None}}),
            PAST_A_DAY)
        admitted = self._admitted(
            app, "INSERT INTO spine.appeal_clocks (tenant_id, appeal_id, "
                 "started_at) VALUES (%s, %s, now() + interval '100 years')",
            T1, old)
        out = self._beat()
        self.assertEqual(
            self._still_silent(old), [],
            "a clock row the application's role may insert "
            f"(admitted={admitted}) blocked the sweep's own escalation of an "
            "appeal past a day; the beat said only "
            f"{out['errors'].get('appeal_clock')!r}")
        self.assertEqual(len(self._mine(old)), 1)


class AnswerWrittenByTheRole(_Attack):
    @unittest.expectedFailure
    def test_OPEN_her_escalation_closes_only_under_a_named_human_s_SEALED_answer(self):  # noqa: E501
        """OPEN (declared by the change; owned by #696). "Open" is computed
        as escalated AND unanswered (`read_stale_tasks`, the page arm), and
        the application's role may still write an appeal's answer columns
        itself (0112 admits opened/routed -> answered with a class and a
        name). One such write ends her escalation, with no
        `appeal.answered` sealed and no human's act through the seat's
        route: she drops out of the seat's open clocks and the page lane,
        unanswered in fact. OPEN, not blocking: the write was the
        application role's on main before this change; the change only
        gives it this consequence, and says so.
        EXPECTED_FAILURE: #696, an appeal is marked answered only together with its sealed appeal.answered by a named human (the seat's route), so no row write ends her escalation
        EXPECTED_FAILURE_PATH: packages/spine/appeal.py
        EXPECTED_FAILURE_PATH: packages/spine/escalation.py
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
