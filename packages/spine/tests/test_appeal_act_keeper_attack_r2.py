"""THE ATTACK ON #865, ROUND TWO: A TRANSACTION WHOSE START THE WAIT CANNOT
READ (issue #651; issue #858). By a reviewer who built none of it.

Round two's wait refuses (`activity_untracked`) when its own session tracks
nothing, or when another client session of this database shows
`state = 'disabled'` and holds a transaction (`appeal._UNSEEN`); otherwise it
waits on every transaction whose `xact_start` is older than her contest
(`appeal._OLDER_IN_FLIGHT`). PostgreSQL records a transaction's start only if
its session tracks activity WHEN THE TRANSACTION BEGINS, and never later. So
a transaction begun untracked, in a session that tracks again by the time the
wait reads it, shows a state that is not 'disabled' and no `xact_start`:
neither read sees it. A session tracks again when an operator restores
tracking at the server (`ALTER SYSTEM`, a reload, which every session takes at
its next statement), or when a superuser's session sets it on for itself.
And the two reads are two statements, so a session that switches its own
tracking off between them is seen by neither. Both read client backends only,
and a WAL sender opened for logical replication runs SQL too.

Each state is held open by construction (the owner's settings and DDL, and a
hook at a named statement of the wait), never by speed. Every witness drives
the public entries (her report and contest through `POST /api/reports`, the
console's answer in a signed-in fictional seat's session). Every identity,
campus and seat is fictional (the fictional campus registry's seats;
`example.edu`)."""
import json
import time
import unittest
import uuid
from unittest import mock

import psycopg

from packages.spine.tests import test_appeal_act_keeper as keeper

T1, OPS = keeper.T1, keeper.OPS
BOUND = keeper.base.BOUND


def _replication_session():
    """A session of the owner's opened for logical replication: a WAL sender,
    which also runs SQL by the simple query protocol. Module-level, as the
    keeper module's own session fixtures are."""
    from psycopg.conninfo import make_conninfo

    from packages.spine.tests import db_util
    return psycopg.connect(make_conninfo(db_util.DSN, replication="database"))


class _Unread(keeper._Keeper):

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

    def _seen_as(self, pid):
        """What the wait can read of a session: its state, whether its
        transaction's start is recorded, whether it holds a transaction."""
        return self._q(
            "SELECT a.state, a.xact_start IS NOT NULL, EXISTS (SELECT 1 FROM "
            "pg_locks l WHERE l.pid = a.pid AND l.locktype = 'virtualxid' "
            "AND l.virtualxid = l.virtualtransaction AND l.granted) "
            "FROM pg_stat_activity a WHERE a.pid = %s", pid)

    def _server(self, setting, reads):
        """FIXTURE: an operator sets tracking for the server and reloads; read
        from sessions started after it until one reads `reads` (a state that
        holds once reached; the postmaster signals every backend as it
        reloads)."""
        self._q(f"ALTER SYSTEM {setting}")
        self._q("SELECT pg_reload_conf()")
        deadline = time.monotonic() + BOUND
        while keeper._a_new_session_shows("track_activities") != reads:
            self.assertLess(time.monotonic(), deadline,
                            "fixture: the server never reloaded")

    def _she_is_answered_by_the_seat_she_contests(self, act, mine, aid, r):
        self._act_on_her_card(act, mine["card_id"], OPS)
        act.commit()
        self.assertTrue(self._contested(aid, OPS),
                        "fixture: the record does not date the act before "
                        "her contest")
        self.assertNotEqual(
            (r.status_code, self._row(aid)[3]), (200, OPS),
            "ops-lead, whose act on her report the record dates before her "
            "contest, answered her contest: " + r.text)


class ARestoredServerLeavesAStartUnread(_Unread):
    """BLOCKING. The change claims round one's W1 cured (its F15: a session
    'started while tracking was off and still in a transaction after it is
    turned back on'), and its refusal tells the operator to 'restore
    tracking for every session'."""

    def test_X1_a_transaction_begun_while_the_server_tracked_nothing_is_waited_for_after_it_is_restored(self):  # noqa: E501
        """Tracking off for the server; a seat's act opens its session and
        begins its transaction before her contest; an operator restores
        tracking for the server, as the refusal tells them to; the act's
        session takes the reload at its next statement. It now shows
        'idle in transaction', no `xact_start`, and holds its transaction:
        `_UNSEEN` reads it as tracked, `_OLDER_IN_FLIGHT` reads no start.
        Run on 84f67da7: `AssertionError: (200, 'ops-lead') == (200,
        'ops-lead') : ops-lead, whose act on her report the record dates
        before her contest, answered her contest`. Measured cure (the
        maker's choice): `_UNSEEN` also counts a session that holds its
        transaction and shows no start, `(a.state = 'disabled' OR
        a.xact_start IS NULL)`; then X1 and X2 pass, `test_appeal_act_keeper`
        is 18 OK, the round-one module 6 OK and `test_appeal_holder_answers`
        48 OK (expected failures 2). Its words must then be true of a
        session that tracks again but whose transaction's start is unread."""
        self._on_call(OPS)
        mine = self._report("x1-server-restored")
        self.addCleanup(self._server, "RESET track_activities", "on")
        self._server("SET track_activities = off", "off")
        # FIXTURE: the act's session opens while the server tracks nothing;
        # its transaction begins before her contest
        act = self._connection(autocommit=False)
        act.execute("SELECT now()")
        [(pid,)] = act.execute("SELECT pg_backend_pid()").fetchall()
        self.assertEqual(self._seen_as(pid), [("disabled", False, True)],
                         "fixture: the act's session is tracked")
        self._server("RESET track_activities", "on")
        act.execute("SELECT 1")   # its next statement: it takes the reload
        self.assertEqual(self._seen_as(pid),
                         [("idle in transaction", False, True)],
                         "fixture: the act's session did not take the reload")
        aid = self._contest(mine)["appeal_id"]
        self.assertEqual(self._row(aid)[:2], ("routed", OPS),
                         "fixture: not held by the on-call")
        r = self._answer(OPS, aid)
        self._she_is_answered_by_the_seat_she_contests(act, mine, aid, r)


class ASessionThatTracksAgainOrSwitchesBetweenReads(_Unread):
    """The owner's ceiling in this tree (the application connects as a
    superuser, which may switch its own session's tracking; nothing in the
    product does), kept because the claims of the change reach it: 'a
    session that turned tracking off and holds a transaction is refused for
    as long as it holds it, whatever its start'."""

    @unittest.expectedFailure
    def test_X2_a_session_that_turns_its_tracking_back_on_inside_its_transaction_is_waited_for(self):  # noqa: E501
        """OPEN (#TBD-a-transaction-begun-untracked; condition: a superuser's
        session switches its own tracking). Started with tracking off, it
        begins its transaction before her contest, then sets tracking on:
        'idle in transaction', no `xact_start`. Run undecorated on
        84f67da7: `(200, 'ops-lead') == (200, 'ops-lead')`, X1's sentence.
        X1's measured cure closes it.
        EXPECTED_FAILURE: #TBD-a-transaction-begun-untracked, the answer's wait refuses while any session holds a transaction whose start it cannot read
        EXPECTED_FAILURE_PATH: packages/spine/appeal.py
        """
        self._on_call(OPS)
        mine = self._report("x2-tracks-again")
        act = keeper._owner_session(untracked=True, in_transaction=True)
        self.addCleanup(act.close)
        act.execute("SELECT now()")
        [(pid,)] = act.execute("SELECT pg_backend_pid()").fetchall()
        act.execute("SET track_activities = on")
        self.assertEqual(self._seen_as(pid),
                         [("idle in transaction", False, True)],
                         "fixture: the session's start is read")
        aid = self._contest(mine)["appeal_id"]
        self.assertEqual(self._row(aid)[:2], ("routed", OPS),
                         "fixture: not held by the on-call")
        r = self._answer(OPS, aid)
        self._she_is_answered_by_the_seat_she_contests(act, mine, aid, r)

    @unittest.expectedFailure
    def test_X3_a_session_that_turns_its_tracking_off_between_the_poll_s_two_reads_is_waited_for(self):  # noqa: E501
        """OPEN (#TBD-the-poll-reads-twice; condition: a session's tracking
        switched at an instant between two statements of one poll: a
        superuser's own SET, or a server reload taken by that session
        then). The act, tracked, begins its transaction before her contest;
        the hook switches its tracking off right AFTER the wait's statement
        that reads `_UNSEEN` returns (its state was not 'disabled'), so the
        next statement, `_OLDER_IN_FLIGHT`, reads no start. Run undecorated
        on 84f67da7: `(200, 'ops-lead') == (200, 'ops-lead')`. Measured
        cure: both read in ONE statement (one snapshot of the sessions);
        then X3 passes, and with X1's cure beside it the three modules
        above are as X1 says.
        EXPECTED_FAILURE: #TBD-the-poll-reads-twice, the poll reads who is untracked and who is older in one snapshot of the sessions
        EXPECTED_FAILURE_PATH: packages/spine/appeal.py
        """
        from packages.spine import appeal
        self._on_call(OPS)
        mine = self._report("x3-between-reads")
        act = self._connection(autocommit=False)
        act.execute("SELECT now()")
        aid = self._contest(mine)["appeal_id"]
        self.assertEqual(self._row(aid)[:2], ("routed", OPS),
                         "fixture: not held by the on-call")
        real, switched = psycopg.Cursor.execute, []

        def execute(cur, query, params=None, **kw):
            result = real(cur, query, params, **kw)
            if (not switched and isinstance(query, str)
                    and appeal._UNSEEN in query):
                switched.append(query)
                # the act's session turns its own tracking off, now
                real(act.cursor(), "SET track_activities = off")
            return result
        with mock.patch.object(psycopg.Cursor, "execute", execute):
            r = self._answer(OPS, aid)
        self.assertTrue(switched, "fixture: the wait never read _UNSEEN")
        self._she_is_answered_by_the_seat_she_contests(act, mine, aid, r)

    @unittest.expectedFailure
    def test_X4_a_transaction_held_by_a_replication_session_is_waited_for(self):  # noqa: E501
        """OPEN (#TBD-the-wait-reads-client-backends-only; condition: a login
        with the REPLICATION attribute, the superuser here, connects for
        logical replication and stages an act over it; nothing in the
        product does; there before this change, since #806's
        `_OLDER_IN_FLIGHT` reads client backends only). The change's text
        says "a WAL sender ... stage[s] nothing": this one stages, and shows
        backend_type 'walsender', 'idle in transaction', no `xact_start`,
        even with tracking on. Run undecorated on 84f67da7: `(200,
        'ops-lead') == (200, 'ops-lead')`. Measured: X1's cure with the WAL
        senders of this database read beside the client sessions closes it.
        EXPECTED_FAILURE: #TBD-the-wait-reads-client-backends-only, the answer's wait reads every session of this database that can stage an act, a WAL sender running SQL included
        EXPECTED_FAILURE_PATH: packages/spine/appeal.py
        """
        self._on_call(OPS)
        mine = self._report("x4-walsender")
        act = _replication_session()
        self.addCleanup(act.close)
        sql = act.pgconn.exec_   # a WAL sender refuses the extended protocol
        sql(b"BEGIN; SELECT now();")
        pid = int(sql(b"SELECT pg_backend_pid()").get_value(0, 0))
        self.assertEqual(
            self._q("SELECT backend_type, state, xact_start IS NOT NULL "
                    "FROM pg_stat_activity WHERE pid = %s", pid),
            [("walsender", "idle in transaction", False)],
            "fixture: not a WAL sender holding a transaction")
        aid = self._contest(mine)["appeal_id"]
        self.assertEqual(self._row(aid)[:2], ("routed", OPS),
                         "fixture: not held by the on-call")
        r = self._answer(OPS, aid)
        payload = json.dumps({"notice_id": str(uuid.uuid4()),
                              "_actor": {"type": "human", "ref": OPS}})
        done = sql((
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) VALUES ('%s', '%s', 'notice.approved', '%s'::jsonb); "
            "COMMIT;" % (T1, mine["card_id"], payload)).encode())
        self.assertEqual(done.status, psycopg.pq.ExecStatus.COMMAND_OK,
                         "fixture: the act was not staged")
        self.assertTrue(self._contested(aid, OPS),
                        "fixture: the record does not date the act before "
                        "her contest")
        self.assertNotEqual(
            (r.status_code, self._row(aid)[3]), (200, OPS),
            "ops-lead, whose act on her report the record dates before her "
            "contest, answered her contest: " + r.text)
