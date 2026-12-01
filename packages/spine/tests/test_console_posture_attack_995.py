"""Attack on #995 (issue 941, slice 0b-1) at be0c36a6, the server's lens.

The posture read now names `campus_episode`, the episode in which this
campus's own switch took its present position, and the console keys her
unsent freeze reasons by it (`freeze:lift:<campus_episode>`). The same answer
also shows the freeze she is looking at: `thrown_by` and `reason`. The read is
four statements on an autocommit connection, so each takes its own snapshot.

Each case here holds an interleaving by construction: the reader's own
connection is used unchanged, and after its n-th statement has run (its rows
already fetched from the server) another seat's acts commit through
`set_freeze`. Nothing sleeps, and every injection point of the read is tried,
so a cure that reorders or merges the statements is held to the same
property. Hand-run:
`python3 -m unittest packages.spine.tests.test_console_posture_attack_995 -v`.
"""
import pathlib
import sys
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.console.posture import read_send_posture  # noqa: E402
from packages.spine.notify.freeze import set_freeze  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

FREEZE_ONE = "freeze one: a burst main in Cadwell Commons"
LIFT_ONE = "freeze one is over: the main is capped"
FREEZE_TWO = "freeze two: a gas smell in the north stair"


class _Between:
    """The reader's own connection, unchanged, except that once its
    `after`-th statement has run, `act` runs (another seat's commits)."""

    def __init__(self, conn, *, after, act):
        self._conn, self._after, self._act = conn, after, act
        self.statements = 0

    def __getattr__(self, name):
        return getattr(self._conn, name)

    def cursor(self, *args, **kwargs):
        return _Cursor(self, self._conn.cursor(*args, **kwargs))


class _Cursor:
    def __init__(self, owner, cur):
        self._owner, self._cur = owner, cur

    def __enter__(self):
        self._cur.__enter__()
        return self

    def __exit__(self, *exc):
        return self._cur.__exit__(*exc)

    def __getattr__(self, name):
        return getattr(self._cur, name)

    def execute(self, query, params=None, **kwargs):
        self._cur.execute(query, params, **kwargs)
        self._owner.statements += 1
        if self._owner.statements == self._owner._after:
            self._owner._act()
        return self


class OneAnswerNamesOneFreeze(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.colleague = psycopg.connect(db_util.DSN, autocommit=True)
        for conn in (cls.conn, cls.colleague):
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (db_util.TENANT,))

    @classmethod
    def tearDownClass(cls):
        cls.colleague.close()
        cls.conn.close()

    def _frozen_campus(self) -> str:
        """A fresh campus, its own switch thrown by her (freeze one), the
        platform's switch open."""
        campus = str(uuid.uuid4())
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                        "display_name, synthetic) VALUES (%s, %s, %s, true)",
                        (campus, f"c-{campus[:8]}", "Test Campus"))
        if read_send_posture(self.conn, tenant_id=campus).frozen_globally:
            set_freeze(self.conn, actor_ref="fixture",
                       reason="seating the world for a test", frozen=False,
                       tenant_id=None)
        set_freeze(self.conn, actor_ref="R.Okafor", reason=FREEZE_ONE,
                   frozen=True, tenant_id=campus)
        return campus

    def _episode(self, episode_id):
        """`(action, actor_ref, reason)` of one episode, by its id."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT action, actor_ref, reason FROM "
                        "spine.send_freeze_episodes WHERE episode_id = %s",
                        (episode_id,))
            rows = cur.fetchall()
        self.assertEqual(len(rows), 1, f"no episode has the id {episode_id!r}")
        return rows[0]

    @unittest.expectedFailure
    def test_OPEN_one_answer_never_keys_her_words_to_one_freeze_and_shows_another(self):
        """OPEN (nobody is worse off than on main, where her lift words are
        keyed by the direction alone and stand armed beside any later freeze
        with no race at all). The campus stands frozen by her (freeze one).
        A colleague lifts freeze one and throws freeze two, both committing
        after the read's `_CAMPUS_EPISODE` statement and before its
        `_EPISODE` statement. The one answer then shows freeze two's human
        and reason and names freeze one as `campus_episode`. The shell keys
        her lift words by that id, so words she typed for freeze one on an
        earlier mount stand armed beside freeze two's human and reason, and
        one 3-second hold lifts freeze two on freeze one's words, in her
        name. Fault: `packages/spine/console/posture.py`, `read_send_posture`,
        where the new statement and `_EPISODE` run in two snapshots.
        EXPECTED_FAILURE: #1188, read_send_posture takes the campus episode and the freeze it shows from one snapshot (one REPEATABLE READ, READ ONLY transaction, or one statement), so one answer never keys her words to one freeze while it shows another.
        EXPECTED_FAILURE_PATH: packages/spine/console/posture.py
        """
        probe = _Between(self.conn, after=0, act=lambda: None)
        read_send_posture(probe, tenant_id=self._frozen_campus())
        self.assertGreater(probe.statements, 0, "the read ran no statement")
        wrong = []
        for after in range(1, probe.statements):
            campus = self._frozen_campus()

            def colleague():
                set_freeze(self.colleague, actor_ref="D.Rivera",
                           reason=LIFT_ONE, frozen=False, tenant_id=campus)
                set_freeze(self.colleague, actor_ref="D.Rivera",
                           reason=FREEZE_TWO, frozen=True, tenant_id=campus)

            between = _Between(self.conn, after=after, act=colleague)
            p = read_send_posture(between, tenant_id=campus)
            self.assertEqual(between.statements, probe.statements)
            self.assertFalse(read_send_posture(
                self.conn, tenant_id=campus).sends_open,
                "the colleague's acts never landed: this case proves nothing")
            action, actor, reason = self._episode(p.campus_episode)
            if p.frozen_for_campus and action != "frozen":
                wrong.append(f"after statement {after}: the answer says the "
                             f"campus is frozen and keys her words to an "
                             f"{action!r} episode")
            if p.scope == "tenant" and (actor, reason) != (p.thrown_by,
                                                           p.reason):
                wrong.append(f"after statement {after}: the answer shows "
                             f"{p.thrown_by!r} / {p.reason!r} and keys her "
                             f"words to {actor!r} / {reason!r}")
        self.assertEqual(wrong, [], "\n  " + "\n  ".join(wrong))


if __name__ == "__main__":
    unittest.main()
