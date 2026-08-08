"""Q-25 (ruled card 7) — THE GRAVEST SWITCH KEEPS A NAMED HUMAN.

The door refused the first cut for a reason worth carrying at the top of
the file: the episode log was written by `set_freeze` and by nothing
else, so "every freeze is an EPISODE" was true of one caller and false of
the database. These witnesses are aimed at the BIND (0083's triggers) —
the bare-SQL flip that names nobody is refused BY THE SCHEMA, and the
bare-SQL flip that DOES name a human writes its own episode with no
Python anywhere near it.
"""
import pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
import psycopg  # noqa: E402
from packages.spine.notify.freeze import set_freeze  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
T = db_util.TENANT
GLOBAL_ON = ("UPDATE spine.send_policy SET value = '{\"frozen\": true}' "
             "WHERE policy_key = 'global_send_freeze'")


class FreezeEpisodes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))

    @classmethod
    def tearDownClass(cls):
        set_freeze(cls.conn, actor_ref="dean-rivera",
                   reason="test cleanup: lift", frozen=False)
        cls.conn.close()
        db_util.stop_db()

    def _q(self, sql, *p):
        with self.conn.cursor() as cur:
            cur.execute(sql, p); return cur.fetchall()

    def _refused(self, exc, message, sql, *p):
        """A refusal is witnessed by its OWN words: a probe that dies for
        a reason it did not name is an empty witness (the harness's
        `named=` law, in Python)."""
        with self.assertRaisesRegex(exc, message), self.conn.cursor() as cur:
            cur.execute(sql, p)

    def test_a_throw_is_attributable_and_lift_is_history_not_erasure(self):
        set_freeze(self.conn, actor_ref="dean-rivera",
                   reason="suspected bad audience join", frozen=True)
        self.assertEqual(self._q(
            "SELECT value->>'frozen' FROM spine.send_policy WHERE "
            "policy_key='global_send_freeze'")[0][0], "true")
        set_freeze(self.conn, actor_ref="ops-lead",
                   reason="join verified; lifting", frozen=False)
        # this throw's OWN episodes: a sibling witness also flips the
        # global switch, and a probe that reads "the first row in the
        # table" measures whichever test ran first.
        eps = self._q("SELECT action, actor_ref, reason, tenant_id FROM "
                      "spine.send_freeze_episodes WHERE scope='global' AND "
                      "reason IN ('suspected bad audience join',"
                      "'join verified; lifting') ORDER BY at")
        self.assertGreaterEqual(len(eps), 2, "history, not overwrite")
        self.assertEqual(eps[0][:2], ("frozen", "dean-rivera"))
        self.assertEqual(eps[-1][:2], ("unfrozen", "ops-lead"))
        # a GLOBAL episode belongs to no campus: the scope and the tenant
        # column say the same thing, and 0083's CHECK ties them together.
        self.assertEqual([e[3] for e in eps], [None] * len(eps),
                         "a global freeze was recorded as some campus's")

    def test_a_bare_sql_flip_without_a_named_human_is_REFUSED(self):
        """THE DOOR'S FINDING, as a witness. Both stores, because the
        first cut left both wide open to any connection."""
        set_freeze(self.conn, actor_ref="dean-rivera", reason="drill: seat "
                   "the row so the UPDATE below is not vacuous",
                   frozen=False, tenant_id=T)
        for sql in (GLOBAL_ON,
                    "UPDATE spine.tenant_send_freeze SET frozen = true "
                    f"WHERE tenant_id = '{T}'",
                    "INSERT INTO spine.tenant_send_freeze (tenant_id, "
                    f"frozen) VALUES ('{T}', true)"):
            self._refused(psycopg.errors.RaiseException,
                          "the gravest switch is never anonymous", sql)

    def test_a_named_bare_sql_flip_WRITES_THE_EPISODE_ITSELF(self):
        """The bind, proven the only way it can be: no `set_freeze` in
        this test at all. The GUCs are declared, the state is flipped by
        hand, and the episode is there because the SCHEMA wrote it."""
        with self.conn.transaction(), self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.freeze_actor','night-ops',"
                        "true), set_config('app.freeze_reason','probe: "
                        "the bind is real',true)")
            cur.execute(GLOBAL_ON)
        eps = self._q("SELECT scope, action, reason, tenant_id FROM "
                      "spine.send_freeze_episodes WHERE actor_ref="
                      "'night-ops'")
        self.assertEqual(eps, [("global", "frozen", "probe: the bind is "
                                "real", None)],
                         "the flip landed and no episode followed it — "
                         "the log is a claim about callers again")

    def test_a_whitespace_actor_is_refused_by_the_schema(self):
        """`length(actor_ref) > 0` admitted a single space, and a space
        is not a human anyone can be held to. The Python check PASSES it
        (a space is truthy); the house register refuses it."""
        with self.assertRaisesRegex(psycopg.errors.CheckViolation,
                                    "actor_ref"):
            set_freeze(self.conn, actor_ref="   ", frozen=True,
                       reason="a space is not a name")

    def test_an_unnamed_throw_is_refused(self):
        for actor, reason in (("", "x"), ("dean", "")):
            with self.assertRaisesRegex(ValueError, "never anonymous"):
                set_freeze(self.conn, actor_ref=actor, reason=reason,
                           frozen=True)

    def test_the_episode_log_is_history(self):
        set_freeze(self.conn, actor_ref="dean-rivera", reason="drill",
                   frozen=True, tenant_id=T)
        set_freeze(self.conn, actor_ref="dean-rivera", reason="drill done",
                   frozen=False, tenant_id=T)
        # the row carries the ruling's named mechanism; the log carries
        # the episode, scoped to the campus whose switch moved.
        self.assertEqual(
            self._q("SELECT frozen, thrown_by, reason FROM "
                    "spine.tenant_send_freeze WHERE tenant_id=%s", T)[0],
            (False, "dean-rivera", "drill done"))
        self.assertEqual(
            self._q("SELECT DISTINCT scope, tenant_id::text FROM "
                    "spine.send_freeze_episodes WHERE reason IN "
                    "('drill','drill done')"), [("tenant", T)])
        # EDITED, DELETED, TRUNCATED — all three, each by the record's
        # own sentence. (Rows exist by now, so no probe is vacuous.)
        for sql in ("DELETE FROM spine.send_freeze_episodes",
                    "UPDATE spine.send_freeze_episodes SET actor_ref='x'",
                    "TRUNCATE spine.send_freeze_episodes"):
            self._refused(psycopg.errors.RaiseException,
                          "a freeze episode is history", sql)


if __name__ == "__main__":
    unittest.main()
