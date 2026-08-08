"""Q-25 (ruled card 7) — THE GRAVEST SWITCH KEEPS A NAMED HUMAN."""
import pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
import psycopg  # noqa: E402
from packages.spine.notify.freeze import set_freeze  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
T = db_util.TENANT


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

    def test_a_throw_is_attributable_and_lift_is_history_not_erasure(self):
        set_freeze(self.conn, actor_ref="dean-rivera",
                   reason="suspected bad audience join", frozen=True)
        self.assertEqual(self._q(
            "SELECT value->>'frozen' FROM spine.send_policy WHERE "
            "policy_key='global_send_freeze'")[0][0], "true")
        set_freeze(self.conn, actor_ref="ops-lead",
                   reason="join verified; lifting", frozen=False)
        eps = self._q("SELECT action, actor_ref, reason FROM "
                      "spine.send_freeze_episodes WHERE scope='global' "
                      "ORDER BY at")
        self.assertGreaterEqual(len(eps), 2, "history, not overwrite")
        self.assertEqual(eps[0][:2], ("frozen", "dean-rivera"))
        self.assertEqual(eps[-1][:2], ("unfrozen", "ops-lead"))

    def test_an_unnamed_throw_is_refused(self):
        with self.assertRaises(ValueError):
            set_freeze(self.conn, actor_ref="", reason="x", frozen=True)
        with self.assertRaises(ValueError):
            set_freeze(self.conn, actor_ref="dean", reason="", frozen=True)

    def test_the_episode_log_is_history(self):
        set_freeze(self.conn, actor_ref="dean-rivera", reason="drill",
                   frozen=True, tenant_id=T)
        set_freeze(self.conn, actor_ref="dean-rivera", reason="drill done",
                   frozen=False, tenant_id=T)
        with self.conn.cursor() as cur, self.assertRaises(Exception):
            cur.execute("DELETE FROM spine.send_freeze_episodes")
        rows = self._q("SELECT frozen FROM spine.tenant_send_freeze WHERE "
                       "tenant_id=%s", T)
        self.assertEqual(rows[0][0], False)


if __name__ == "__main__":
    unittest.main()
