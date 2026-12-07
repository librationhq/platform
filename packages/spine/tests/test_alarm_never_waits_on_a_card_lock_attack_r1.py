"""The attack on issue 690's cure (pull request head `bee4d818`), round one.

One BLOCKING finding (a failing test) and one OPEN finding (a documented
expected failure that names what it waits for).

BLOCKING: a fold that takes no card lock, inside a drain that then takes the
card's lock. `appeal.py`, `_fold_on_a_live_hold`, folds her identical repeat
on a held card under a share lock on her open appeal's row and no lock on her card's row, and
releases its savepoint into the caller's transaction with that share lock still
held. Its docstring says "no session holds an appeal's row while it waits for a
card's row". The web door's opportunistic drain (`damper.submit_report`, the
arriving member's own transaction) opens up to three queued rows, each in a
savepoint of that ONE transaction (`_drain_locked`), so a lock taken by one row
is held while the next row runs. Her queued identical repeat folds first,
keeping her first contest's row FOR SHARE; her queued new-words alarm on the
same card then finds no fold and takes main's locked read of her card (FOR NO
KEY UPDATE). A seat's answer (or take-over) of her first contest takes her card
FOR SHARE (`_hold_cards`) and then her contest FOR UPDATE (`_locked`). The two
lock orders are opposite: a cycle. On main the drain takes her card's row
before any appeal row, in the answer's own order, and nothing deadlocks.

OPEN: her identical repeat on a held card with no open contest to fold into
still waits on her card's row, holding both campus locks (main's own wait).

Entries are public: her contests and the other member's report through
`POST /api/reports`, the seat's answer through the console route. The first
race is held open by an injected wait in the answer's own transaction, between
its card lock and its appeal lock (`_locked`); the second by a session holding
her card's row; never by a sleep. Fictional campus and identities only.
"""
import os
import pathlib
import sys
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.intake import damper  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_alarm_never_waits_on_a_card_lock as cure  # noqa: E402
from packages.spine.tests import test_repeat_alarm_holds as made  # noqa: E402

BOUND = made.BOUND
ONCALL = made.ONCALL
REASON = "The fictional notice was reviewed."


def _client():
    """A browser at the door: a server error is answered, never raised."""
    from fastapi.testclient import TestClient
    from packages.spine.api.app import app
    return TestClient(app, raise_server_exceptions=False)


class CureAttackRoundOne(unittest.TestCase):
    """One class database (`start_db`); #669's and the cure's helpers,
    borrowed by name so none of their tests runs twice."""

    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": db_util.DSN,
            "SPINE_TENANT_ID": db_util.TENANT,
            "SPINE_SESSION_SECRET": "test-session-secret",
        })
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.client = made._client()
        cls.addClassCleanup(cls.client.close)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (db_util.TENANT,))
        cls.conn.execute(
            "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
            "VALUES (%s, %s)", (db_util.TENANT, ONCALL))

    def setUp(self):
        self.client.cookies.clear()
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))

    _rows = made.RepeatAlarmHolds._rows
    _card = made.RepeatAlarmHolds._card
    _appeals = made.RepeatAlarmHolds._appeals
    _state = made.RepeatAlarmHolds._state
    _report = made.RepeatAlarmHolds._report
    _contest = made.RepeatAlarmHolds._contest
    _burst_live = made.RepeatAlarmHolds._burst_live
    _sign_in = made.RepeatAlarmHolds._sign_in
    _seat = made.RepeatAlarmHolds._seat

    def test_the_drain_folding_her_repeat_never_deadlocks_with_the_seat_answering_her(self):
        """BLOCKING (attack on issue 690's cure, round one).

        Her report's card is held by her first alarm (`engaged`), which the
        on-call holds. Past the web door's cap, her identical repeat and then
        a new-words alarm of hers are queued (911 line, no appeal), as a
        campus in a flood queues them. The on-call answers her first alarm
        through the console route; the answer is held by an injected wait
        after it took her card FOR SHARE and before it asks for her first
        contest's row (`_locked`). Another member then files an emergency
        report at the web door, whose own transaction drains her two queued
        alarms (the cap raised back stands for the window having moved on, as
        the cure's own R16 does). The drain is seen waiting on a lock; the
        answer is let go.

        On main the drain waits at her card for the answer, the answer
        commits, her two alarms open as her own contests, the other member is
        told 911 and admitted, and the database's deadlock count is unchanged.
        On this change the drain's fold of her repeat keeps her first
        contest's row FOR SHARE and takes nothing on her card; her new-words
        alarm then waits for her card behind the answer, and the answer waits
        for her contest behind the drain: PostgreSQL ends one of them with a
        deadlock. The other member's emergency report is answered with a
        server error and is not saved (her 911 line never comes from the
        server), or the seat's answer fails; the deadlock count grows.

        Fault: `packages/spine/appeal.py`, `_fold_on_a_live_hold` (the fold's
        savepoint is released into the caller's transaction with her appeal's
        share lock held) and `open_appeal`'s unlocked overlay read before it,
        reached through `packages/spine/intake/damper.py`, `_drain_locked`."""
        from packages.spine import appeal
        report, tag = self._report()
        alarm = made._alarm(tag)
        first = self._contest(report["receipt"], alarm)["appeal_id"]
        self.assertEqual(self._card(report["card_id"]),
                         ("engaged", "received"),
                         "fixture: her first alarm did not hold her card")
        self._burst_live(report["report_id"], alarm)
        words = cure._new_words(tag)
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 1}):
            queued = [self._contest(report["receipt"], w)["disposition"]
                      for w in (alarm, words)]
        self.assertEqual(queued, ["queued", "queued"],
                         "fixture: her two alarms were not queued")
        self.assertEqual(self._appeals(report["report_id"]), [first])
        deadlocks = cure._deadlocks(self.conn)
        pause = made._Pause(appeal._locked)
        seat, other = _client(), _client()
        self.addCleanup(seat.close)
        self.addCleanup(other.close)
        with mock.patch.object(appeal, "_locked", pause):
            ts, bs = made._run(lambda: self._seat(
                f"/api/console/appeals/{first}/answer",
                {"outcome": "covered", "reason": REASON}, seat, ONCALL))
            self.assertTrue(pause.entered.wait(BOUND),
                            "fixture: the answer never reached its appeal "
                            "lock")
            to, bo = made._run(lambda: other.post("/api/reports", json={
                "reporter_ref": f"other-{uuid.uuid4().hex[:8]}@example.edu",
                "content_text": f"There is smoke in the fictional {tag} "
                                "lab."}))
            waited = cure._wait_or_done(self.conn, 1, to)
            pause.go.set()
            filed, answered = (made._result(self, to, bo),
                               made._result(self, ts, bs))
        self.assertTrue(waited, "fixture: the drain did not meet the answer")
        self.assertEqual(
            (filed.status_code, answered.status_code,
             cure._deadlocks(self.conn) - deadlocks),
            (200, 200, 0),
            "the drain folding her repeat and the seat answering her first "
            f"contest deadlocked: {filed.text[:120]!r} {answered.text[:120]!r}")
        self.assertEqual((filed.json()["disposition"],
                          filed.json()["emergency_redirect"]),
                         ("admitted", True), filed.text)
        self.assertEqual(self._state(first), "answered")
        self.assertEqual(len(self._appeals(report["report_id"])), 3,
                         "her two queued alarms did not each open her own "
                         "contest after her first was answered")

    @unittest.expectedFailure
    def test_OPEN_her_identical_repeat_with_no_open_contest_on_a_held_card_waits_on_its_row(self):
        """OPEN (attack on issue 690's cure, round one). Her card is held by
        her first alarm (`engaged`); the on-call answered that alarm, so she
        has no open contest to fold into. She is still in danger and sends
        the same words again (the burst live). A second session holds her
        card's row FOR UPDATE (the handoff sweep's own lock, held across its
        provider call); another member then files an emergency report at the
        web door. Her identical repeat on a live hold finds no fold, and the
        attempt hands her to main's locked read of her card (`open_appeal`,
        FOR NO KEY UPDATE, no bound), holding the campus's appeal lock and
        the web door's: her 911 reply waits for the holder, and the other
        member's report waits behind her. This is mark 39's harm, for an
        identical repeat on a held card, after mark 39 is removed. The pull
        request's claim 1 says her identical repeat on such a card is
        answered while a second session holds its row, and its list of what
        issue 690 still owes names no such wait. Main waits the same way
        (before #669 at the insert's foreign-key check), so this change does
        not bring it: OPEN, under a condition nobody has said we support, a
        provider not wired that answers slowly (with the in-process fake the
        sweep's hold is short).
        EXPECTED_FAILURE: #690, her alarm on a card whose hold is live (`engaged`, `contact_attempted`) is answered without waiting on its row whether or not it folds, so a holder of that row never stalls her 911 reply or the campus's web door
        EXPECTED_FAILURE_PATH: packages/spine/appeal.py
        EXPECTED_FAILURE_PATH: packages/spine/triage/handoff.py
        """
        report, tag = self._report()
        alarm = made._alarm(tag)
        first = self._contest(report["receipt"], alarm)["appeal_id"]
        answered = self._seat(f"/api/console/appeals/{first}/answer",
                              {"outcome": "covered", "reason": REASON},
                              handle=ONCALL)
        self.assertEqual(answered.status_code, 200, answered.text)
        self.assertEqual(self._card(report["card_id"]),
                         ("engaged", "received"),
                         "fixture: her card is not a live hold")
        self._burst_live(report["report_id"], alarm)
        holder = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(holder.close)
        holder.execute("SELECT set_config('app.tenant_id', %s, false)",
                       (db_util.TENANT,))
        hers, theirs = made._client(), made._client()
        self.addCleanup(hers.close)
        self.addCleanup(theirs.close)
        with holder.transaction():
            # the sweep's own lock on her card (`handoff._rows`)
            holder.execute("SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                           "AND card_id = %s FOR UPDATE",
                           (db_util.TENANT, report["card_id"]))
            th, bh = made._run(
                lambda: self._contest(report["receipt"], alarm, hers))
            her_waited = cure._wait_or_done(self.conn, 1, th)
            to, bo = made._run(lambda: theirs.post("/api/reports", json={
                "reporter_ref": f"other-{tag}@example.edu",
                "content_text": f"There is smoke in the fictional {tag} "
                                "lab."}))
            their_waited = cure._wait_or_done(self.conn, 2, to)
            held_back = (th.is_alive(), to.is_alive())
        again, filed = made._result(self, th, bh), made._result(self, to, bo)
        self.assertEqual(again["emergency_redirect"], True)
        self.assertEqual((filed.status_code, filed.json()["disposition"],
                          filed.json()["emergency_redirect"]),
                         (200, "admitted", True), filed.text)
        self.assertEqual(
            (her_waited, their_waited, held_back),
            (False, False, (False, False)),
            "her identical repeat on a held card, with no open contest to "
            "fold into, and another member's emergency report at the web "
            "door, waited behind the session holding her card's row")


if __name__ == "__main__":
    unittest.main()
