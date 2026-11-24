"""THE ATTACK ON #865, ROUND ONE: THE KEEPER OF AN APPEAL ACT'S MOMENT AND
THE BLIND WAIT (issue #651; issue #858). By a reviewer who built none of it.

The change makes the answer's wait refuse (`activity_untracked`) when its own
session reads `track_activities` off. That setting is fixed for a session when
the session starts (for the login or the database) and is the SESSION's: a
session the wait waits on can be untracked while the wait's own session is
tracked. Then the wait reads no `xact_start` for it and settles at once, as
the change's F9 names, and a seat whose act she contests answers her contest.
`TheWaitReadsOnlyItsOwnSession` holds that state open by construction: a
seat's act whose session was opened while tracking was off for the login, and
whose transaction began before her contest, still open after an operator
turned tracking back on as the refusal tells them to.

`WhatTheChangeLeftUnpinned` pins, passing on the head, claims of the change
that its own module does not hold: the unkept refusal sends no `Retry-After`;
tracking off for the database, and in the application's own sessions, refuses
both acts; a dropped keeper refuses both acts.

Every witness drives the public entries (her report and contest through
`POST /api/reports`, the console's answer and take-over in a signed-in
fictional seat's session, her page `GET /r/{receipt}`); states are built by
the owner's rows, settings and DDL, never by speed. Every identity, campus
and seat is fictional (the fictional campus registry's seats;
`example.edu`)."""
import json
import os
import unittest
import uuid
from unittest import mock

import psycopg

from packages.spine.tests import test_appeal_act_keeper as keeper

T1 = keeper.T1
OPS, OKAFOR = keeper.OPS, keeper.OKAFOR
KEEPER, UNTRACKED, UNKEPT = keeper.KEEPER, keeper.UNTRACKED, keeper.UNKEPT


class TheWaitReadsOnlyItsOwnSession(keeper._Keeper):
    """The guard reads `current_setting('track_activities')` in the wait's
    own session (`appeal.py`, `_settle`), never whether the sessions it waits
    on are tracked."""

    def _contested(self, aid, seat):
        from packages.spine import appeal
        [(card, since)] = self._q(
            "SELECT card_id, created_at FROM spine.appeals WHERE tenant_id = "
            "%s AND appeal_id = %s", T1, aid)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            return appeal._contests(cur, T1, card, since, seat, aid)

    def _act_on_her_card(self, act, card, seat):
        """The seat's act, staged as `record_approval` stages it (the
        holder-answers module's orders use the same act)."""
        act.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) VALUES (%s, %s, 'notice.approved', %s)",
            (T1, card, json.dumps({"notice_id": str(uuid.uuid4()),
                                   "_actor": {"type": "human", "ref": seat}})))

    @unittest.expectedFailure
    def test_W1_a_session_opened_untracked_is_waited_for_once_tracking_is_back(self):  # noqa: E501
        """OPEN (#TBD-a-session-born-untracked; condition nobody has said we
        support: activity tracking switched off for the application's login
        and back on while a session opened in between is in a transaction).
        A role setting is read when a session starts, so the session keeps
        tracking off after `ALTER ROLE ... RESET`. The wait's own new
        session reads tracking on, the guard passes, the untracked session's
        `xact_start` is hidden, and the wait settles at once over an act
        that began before her contest. Run undecorated on 9c19abac:
        `AssertionError: (200, 'ops-lead') == (200, 'ops-lead') : ops-lead,
        whose act on her report the record dates before her contest,
        answered her contest`. The observer reads the act's session as
        `state = 'disabled'`, `xact_start` NULL. Measured cure (the maker's
        choice): the wait also refuses `activity_untracked` while any other
        client backend of this database reports `state = 'disabled'`; then
        W1 and W1b pass, `test_appeal_act_keeper` is 14 OK and
        `test_appeal_holder_answers` 48 OK (expected failures 2). Its
        sentence must then also be true when tracking is already back on.
        EXPECTED_FAILURE: #TBD-a-session-born-untracked, the answer's wait refuses, in words of its own cause, while any session it waits on is not tracked, whatever its own session reads
        EXPECTED_FAILURE_PATH: packages/spine/appeal.py
        """
        self._on_call(OPS)
        mine = self._report("w1-born-untracked")
        [(login,)] = self._q("SELECT current_user::text")
        self._q(f'ALTER ROLE "{login}" SET track_activities = off')
        self.addCleanup(self._q, f'ALTER ROLE "{login}" RESET '
                                 "track_activities")
        # FIXTURE: a seat's act whose session opens while tracking is off
        # for the login; its transaction begins before her contest
        act = self._connection(autocommit=False)
        act.execute("SELECT now()")
        [(pid,)] = act.execute("SELECT pg_backend_pid()").fetchall()
        # an operator turns tracking back on, as the refusal tells them to
        self._q(f'ALTER ROLE "{login}" RESET track_activities')
        self.assertEqual(
            self._q("SELECT state FROM pg_stat_activity WHERE pid = %s", pid),
            [("disabled",)], "fixture: the act's session is tracked")
        aid = self._contest(mine)["appeal_id"]
        self.assertEqual(self._row(aid)[:2], ("routed", OPS),
                         "fixture: not held by the on-call")
        r = self._answer(OPS, aid)
        self._act_on_her_card(act, mine["card_id"], OPS)
        act.commit()
        self.assertTrue(self._contested(aid, OPS),
                        "fixture: the record does not date the act before "
                        "her contest")
        self.assertNotEqual(
            (r.status_code, self._row(aid)[3]), (200, OPS),
            "ops-lead, whose act on her report the record dates before her "
            "contest, answered her contest: " + r.text)

    @unittest.expectedFailure
    def test_W1b_a_session_that_turned_its_own_tracking_off_is_waited_for(self):  # noqa: E501
        """OPEN, the same class (#TBD-a-session-born-untracked). In this
        tree the application connects as `postgres`, a superuser, so any of
        its sessions may `SET track_activities = off` for itself; an
        operator's session may too. Nothing in the product does: this is the
        owner's ceiling, kept beside W1 because the same cure (the wait
        reads every session it waits on, `state = 'disabled'`) closes both.
        Run undecorated on 9c19abac: `AssertionError: (200, 'ops-lead') ==
        (200, 'ops-lead')`, the same sentence as W1.
        EXPECTED_FAILURE: #TBD-a-session-born-untracked, the answer's wait refuses, in words of its own cause, while any session it waits on is not tracked, whatever its own session reads
        EXPECTED_FAILURE_PATH: packages/spine/appeal.py
        """
        self._on_call(OPS)
        mine = self._report("w1b-self-untracked")
        act = self._connection(autocommit=False)
        act.execute("SET track_activities = off")
        act.commit()
        act.execute("SELECT now()")
        aid = self._contest(mine)["appeal_id"]
        self.assertEqual(self._row(aid)[:2], ("routed", OPS),
                         "fixture: not held by the on-call")
        r = self._answer(OPS, aid)
        self._act_on_her_card(act, mine["card_id"], OPS)
        act.commit()
        self.assertTrue(self._contested(aid, OPS),
                        "fixture: the record does not date the act before "
                        "her contest")
        self.assertNotEqual(
            (r.status_code, self._row(aid)[3]), (200, OPS),
            "ops-lead, whose act on her report the record dates before her "
            "contest, answered her contest: " + r.text)


class WhatTheChangeLeftUnpinned(keeper._Keeper):
    """Claims of #865 its own module does not hold (each passes on
    9c19abac; the mutation that each one catches is named)."""

    def _no_retry(self, r):
        self.assertNotIn("retry-after", {h.lower() for h in r.headers},
                         "the refusal sends the seat to a retry")

    def test_P1_an_unkept_act_is_refused_without_a_retry(self):
        """The change: `Retry-After` only for `record_unsettled` and
        `card_busy`. Catches `record_unkept` added to `RETRY_CLEARS`, which
        `test_appeal_act_keeper` leaves green (measured)."""
        mine, aid = self._held("p1-unkept-no-retry")
        self._q(f"ALTER TABLE spine.event_staging DISABLE TRIGGER {KEEPER}")
        self.addCleanup(self._q, "ALTER TABLE spine.event_staging ENABLE "
                                 f"ALWAYS TRIGGER {KEEPER}")
        for r in (self._answer(OPS, aid), self._take(OKAFOR, aid)):
            self._refused_unkept(r)
            self._no_retry(r)

    def _refused_untracked(self, r):
        self.assertEqual(r.status_code, 503, r.text)
        self.assertEqual(r.json()["detail"],
                         {"code": "activity_untracked", "message": UNTRACKED})
        self._no_retry(r)

    def test_P2_tracking_off_for_the_database_refuses_both(self):
        """The change's B1 and B2 set the login only. Red with the blind
        refusal removed (measured)."""
        mine, aid = self._held("p2-db-untracked")
        before, page = self._written(), self._her_page(mine["receipt"])
        [(db,)] = self._q("SELECT current_database()::text")
        self._q(f'ALTER DATABASE "{db}" SET track_activities = off')
        self.addCleanup(self._q, f'ALTER DATABASE "{db}" RESET '
                                 "track_activities")
        self._refused_untracked(self._answer(OPS, aid))
        self._refused_untracked(self._take(OKAFOR, aid))
        self.assertEqual(self._written(), before, "a refusal wrote")
        self.assertEqual(self._her_page(mine["receipt"]), page)

    def test_P3_tracking_off_in_the_application_s_own_sessions_refuses_both(self):  # noqa: E501
        """Set in the session, as a connection option. Red with the blind
        refusal removed (measured)."""
        mine, aid = self._held("p3-session-untracked")
        before = self._written()
        # the class's own database, as `_Campus` points the product at it
        blind = psycopg.conninfo.make_conninfo(
            os.environ["SPINE_DATABASE_URL"],
            options="-c track_activities=off")
        with mock.patch.dict(os.environ, {"SPINE_DATABASE_URL": blind}):
            self._refused_untracked(self._answer(OPS, aid))
            self._refused_untracked(self._take(OKAFOR, aid))
        self.assertEqual(self._written(), before, "a refusal wrote")

    def test_P4_a_dropped_keeper_refuses_both_and_writes_nothing(self):
        """The change says a DROPPED keeper is refused at the act; its M1
        and R1 disable it, R2 empties it, R2b sets it replica-only."""
        [(definition,)] = self._q(
            "SELECT pg_get_triggerdef(oid) FROM pg_trigger WHERE tgrelid = "
            "'spine.event_staging'::regclass AND tgname = %s", KEEPER)
        mine, aid = self._held("p4-dropped")
        before, page = self._written(), self._her_page(mine["receipt"])
        self._q(f"DROP TRIGGER {KEEPER} ON spine.event_staging")

        def restore():
            self._q(definition)
            self._q("ALTER TABLE spine.event_staging ENABLE ALWAYS TRIGGER "
                    f"{KEEPER}")
        self.addCleanup(restore)
        self._refused_unkept(self._answer(OPS, aid))
        self._refused_unkept(self._take(OKAFOR, aid))
        self.assertEqual(self._written(), before, "a refusal wrote")
        self.assertEqual(self._her_page(mine["receipt"]), page)
        self.assertIsNotNone(self._listed(OPS, aid),
                             "her appeal left the seats' list")
