"""THE ATTACK ON #865, ROUND THREE: WHAT THE WAIT'S POLL READS OF ANOTHER
LOGIN'S SESSION (issue #651; issue #858). By a reviewer who built none of it.

Round three's wait reads, in one statement (`appeal._POLL`), every other
session of this database that holds a transaction and shows no start, and
whether one older than her contest is in flight. In this tree the product
connects as the owner, a superuser, which reads every session whole. The
change states the Fold's limit as: "a login without `pg_read_all_stats`
reads another login's state and start as NULL ... or every other login's
transaction would read as having no start", that is, refused. Measured, such
a login also reads that session's `backend_type` as NULL, so the poll's
filter on it drops the session: it is neither unseen nor older, and the wait
settles over it. The witness runs the poll as such a reader, by `SET LOCAL
ROLE` on the owner's connection, against a transaction of the owner's login.

Every identity is fictional; nothing here writes a campus's rows."""
import unittest

from packages.spine.tests import test_appeal_act_keeper as keeper

READER = "r3_fictional_plain_reader"


class TheFoldsReaderIsBlindNotRefused(keeper._Keeper):

    def _poll_as(self, role):
        """`_POLL` as `role` (None: the owner), with her contest's moment
        an hour ahead, so any transaction in flight is older than it."""
        from packages.spine import appeal
        with self.conn.transaction(force_rollback=True), \
                self.conn.cursor() as cur:
            if role:
                cur.execute(f"SET LOCAL ROLE {role}")
            cur.execute("SELECT pg_stat_clear_snapshot()")
            cur.execute("SELECT now() + interval '1 hour'")
            [ahead] = cur.fetchone()
            cur.execute(appeal._POLL, (ahead,))
            return cur.fetchone()

    @unittest.expectedFailure
    def test_F1_a_reader_without_read_all_stats_waits_for_or_refuses_another_login_s_transaction(self):  # noqa: E501
        """OPEN (#482, slice F; condition: the wait reads as a login without
        `pg_read_all_stats`, as the Fold's application login would; in this
        tree the product reads as the owner, a superuser). Another login
        holds a transaction. The owner's poll counts it as older than her
        contest (fixture). The plain reader's poll must count it too, as
        unseen or as older, or the wait settles over it; it reads
        `(False, [], False)`: nothing to wait for, nothing to refuse. That
        session reads to it as backend_type NULL, state NULL, xact_start
        NULL, while `pg_locks` still shows its virtual transaction. There
        before this change for `_OLDER_IN_FLIGHT` (#806's docstring:
        "its transactions are not waited for"); this change's text says the
        opposite, that such a transaction "would read as having no start".
        Run undecorated on a908fafc: `AssertionError: False is not true :
        (False, [], False) is not a poll that waits or refuses`. A cure for slice F: run the
        read with the grant, and refuse when any session of this database
        holding a transaction reads with no backend type.
        EXPECTED_FAILURE: #482, the answer's wait reads every session of this database whole, or refuses, whatever its login may read
        EXPECTED_FAILURE_PATH: packages/spine/appeal.py
        """
        self._q(f"CREATE ROLE {READER} NOLOGIN")
        self.addCleanup(self._q, f"DROP ROLE {READER}")
        busy = keeper._owner_session(in_transaction=True)
        self.addCleanup(busy.close)
        busy.execute("SELECT now()")   # another login's transaction
        _own, unseen, older = self._poll_as(None)
        self.assertTrue(older or unseen,
                        "fixture: the owner's poll does not see it")
        poll = self._poll_as(READER)
        self.assertTrue(poll[1] or poll[2],
                        f"{poll} is not a poll that waits or refuses")
