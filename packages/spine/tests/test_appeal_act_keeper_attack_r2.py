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

    def _answer_while_held(self, aid):
        """The seat's answer while the test's own open transaction holds her
        card's fence until after it: refused at any bound, so at a short one."""
        with keeper.base.settles_in(0.1):
            return self._answer(OPS, aid)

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

    def _assert_post_answer_write_is_after_appeal(self, act, mine, aid, r):
        """Migration 0169 stronger invariant: an open tx begun before
        `open_appeal` that stages its act AFTER `answer` is dated by
        `clock_timestamp()` strictly AFTER `appeal.opened` so chain & reading
        agree (`_contested == False`, never the forbidden pair)."""
        self.assertEqual(r.status_code, 200, r.text)
        self._act_on_her_card(act, mine["card_id"], OPS)
        act.commit()
        self.assertFalse(
            self._contested(aid, OPS),
            "0169 must date post-answer write via clock_timestamp() after "
            "appeal.opened")

    def _assert_pre_open_staged_write_is_fenced(self, act, mine):
        """Migration 0169 stronger invariant: an uncommitted act staged BEFORE
        `open_appeal` holds `appeal.card_fence` (`503 card_busy`, nothing
        written) and on commit bars `OPS` (`403 contested`)."""
        self._act_on_her_card(act, mine["card_id"], OPS)
        aid = self._contest(mine)["appeal_id"]
        self.assertEqual(self._row(aid)[:2], ("routed", OPS))
        before = self._written()
        r = self._answer_while_held(aid)
        self.assertEqual((r.status_code, r.json()["detail"]["code"]),
                         (503, "card_busy"), r.text)
        self.assertEqual(self._written(), before, "a busy refusal wrote")
        act.commit()
        self.assertTrue(self._contested(aid, OPS))
        self._refused(self._answer(OPS, aid), 403, "contested", OPS, False)


class ARestoredServerLeavesAStartUnread(_Unread):
    """Issue #814 / migration 0169: server tracking toggle + reload never
    weakens per-card fencing or `clock_timestamp()` dating."""

    def test_X1_a_transaction_begun_while_the_server_tracked_nothing_is_waited_for_after_it_is_restored(self):  # noqa: E501
        self._on_call(OPS)
        self.addCleanup(self._server, "RESET track_activities", "on")
        self._server("SET track_activities = off", "off")

        # Half (a): staged before open_appeal -> fenced even after server reload
        mine_a = self._report("x1-server-restored-before")
        act_a = self._connection(autocommit=False)
        self._act_on_her_card(act_a, mine_a["card_id"], OPS)
        self._server("RESET track_activities", "on")
        act_a.execute("SELECT 1")
        aid_a = self._contest(mine_a)["appeal_id"]
        r_a = self._answer_while_held(aid_a)
        self.assertEqual((r_a.status_code, r_a.json()["detail"]["code"]),
                         (503, "card_busy"), r_a.text)
        act_a.commit()
        self.assertTrue(self._contested(aid_a, OPS))
        self._refused(self._answer(OPS, aid_a), 403, "contested", OPS, False)

        # Half (b): began untracked, reloaded, wrote after answer -> dated after
        self._server("SET track_activities = off", "off")
        mine_b = self._report("x1-server-restored-after")
        act_b = self._connection(autocommit=False)
        act_b.execute("SELECT now()")
        self._server("RESET track_activities", "on")
        act_b.execute("SELECT 1")
        aid_b = self._contest(mine_b)["appeal_id"]
        r_b = self._answer(OPS, aid_b)
        self._assert_post_answer_write_is_after_appeal(act_b, mine_b, aid_b, r_b)


class ASessionThatTracksAgainOrSwitchesBetweenReads(_Unread):
    """Issue #814 / migration 0169: in-session tracking toggles and `walsender`
    replication sessions are all governed by the per-card fence +
    `clock_timestamp()`."""

    def test_X2_a_session_that_turns_its_tracking_back_on_inside_its_transaction_is_waited_for(self):  # noqa: E501
        self._on_call(OPS)
        # Half (a): pre-open staged write is fenced
        mine_a = self._report("x2-tracks-again-before")
        act_a = keeper._owner_session(untracked=True, in_transaction=True)
        self.addCleanup(act_a.close)
        act_a.execute("SET track_activities = on")
        self._assert_pre_open_staged_write_is_fenced(act_a, mine_a)

        # Half (b): post-answer write is dated after appeal.opened
        mine_b = self._report("x2-tracks-again-after")
        act_b = keeper._owner_session(untracked=True, in_transaction=True)
        self.addCleanup(act_b.close)
        act_b.execute("SELECT now()")
        act_b.execute("SET track_activities = on")
        aid_b = self._contest(mine_b)["appeal_id"]
        r_b = self._answer(OPS, aid_b)
        self._assert_post_answer_write_is_after_appeal(act_b, mine_b, aid_b, r_b)

    def test_X3_a_session_that_turns_its_tracking_off_between_the_poll_s_two_reads_is_waited_for(self):  # noqa: E501
        """With 0169 there is no `pg_stat_activity` poll to race: switching
        `track_activities = off` mid-transaction cannot bypass either the
        per-card fence or `clock_timestamp()`."""
        self._on_call(OPS)
        # Half (a): pre-open staged write + mid-tx track_activities=off -> fenced
        mine_a = self._report("x3-toggle-before")
        act_a = self._connection(autocommit=False)
        self._act_on_her_card(act_a, mine_a["card_id"], OPS)
        act_a.execute("SET track_activities = off")
        aid_a = self._contest(mine_a)["appeal_id"]
        r_a = self._answer_while_held(aid_a)
        self.assertEqual((r_a.status_code, r_a.json()["detail"]["code"]),
                         (503, "card_busy"), r_a.text)
        act_a.commit()
        self.assertTrue(self._contested(aid_a, OPS))
        self._refused(self._answer(OPS, aid_a), 403, "contested", OPS, False)

        # Half (b): began before, switched tracking off, writes after answer
        mine_b = self._report("x3-toggle-after")
        act_b = self._connection(autocommit=False)
        act_b.execute("SELECT now()")
        act_b.execute("SET track_activities = off")
        aid_b = self._contest(mine_b)["appeal_id"]
        r_b = self._answer(OPS, aid_b)
        self._assert_post_answer_write_is_after_appeal(act_b, mine_b, aid_b, r_b)

    def test_X4_a_transaction_held_by_a_replication_session_is_waited_for(self):  # noqa: E501
        """Migration 0169 `ENABLE ALWAYS` triggers fire on `walsender` simple
        protocol SQL too:
        (a) pre-open uncommitted INSERT from `walsender` holds
            `appeal.card_fence` (`503 card_busy`, then `403 contested` on commit);
        (b) `walsender` tx begun before `open_appeal` that inserts AFTER
            `answer` gets `clock_timestamp()` > `appeal.opened`."""
        self._on_call(OPS)
        # Half (a): walsender stages BEFORE open_appeal -> fenced!
        mine_a = self._report("x4-walsender-before")
        act_a = _replication_session()
        self.addCleanup(act_a.close)
        sql_a = act_a.pgconn.exec_
        payload_a = json.dumps({"notice_id": str(uuid.uuid4()),
                                "_actor": {"type": "human", "ref": OPS}})
        ins_a = sql_a((
            "BEGIN; INSERT INTO spine.event_staging (tenant_id, card_id, "
            "literal, payload) VALUES ('%s', '%s', 'notice.approved', "
            "'%s'::jsonb);" % (T1, mine_a["card_id"], payload_a)).encode())
        self.assertEqual(ins_a.status, psycopg.pq.ExecStatus.COMMAND_OK)
        aid_a = self._contest(mine_a)["appeal_id"]
        r_a = self._answer_while_held(aid_a)
        self.assertEqual((r_a.status_code, r_a.json()["detail"]["code"]),
                         (503, "card_busy"), r_a.text)
        done_a = sql_a(b"COMMIT;")
        self.assertEqual(done_a.status, psycopg.pq.ExecStatus.COMMAND_OK)
        self.assertTrue(self._contested(aid_a, OPS))
        self._refused(self._answer(OPS, aid_a), 403, "contested", OPS, False)

        # Half (b): walsender begins BEFORE open_appeal, inserts AFTER answer
        mine_b = self._report("x4-walsender-after")
        act_b = _replication_session()
        self.addCleanup(act_b.close)
        sql_b = act_b.pgconn.exec_
        sql_b(b"BEGIN; SELECT now();")
        aid_b = self._contest(mine_b)["appeal_id"]
        r_b = self._answer(OPS, aid_b)
        self.assertEqual(r_b.status_code, 200, r_b.text)
        payload_b = json.dumps({"notice_id": str(uuid.uuid4()),
                                "_actor": {"type": "human", "ref": OPS}})
        done_b = sql_b((
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) VALUES ('%s', '%s', 'notice.approved', '%s'::jsonb); "
            "COMMIT;" % (T1, mine_b["card_id"], payload_b)).encode())
        self.assertEqual(done_b.status, psycopg.pq.ExecStatus.COMMAND_OK)
        self.assertFalse(self._contested(aid_b, OPS),
                         "0169 must date late walsender write via "
                         "clock_timestamp() after appeal.opened")
