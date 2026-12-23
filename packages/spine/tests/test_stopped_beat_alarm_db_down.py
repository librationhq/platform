"""Stopped-beat alarm witnesses split from test_stopped_beat_alarm_policy so the
~325s wall-clock suite balances across CI shards; the failure modes they witness
are enumerated in test_stopped_beat_alarm."""

from datetime import datetime
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.stopped_beat_alarm_fixture import (  # noqa: E402
    STOPPED_OVER_A_MARK, StoppedBeatAlarmFixture, UNAVAILABLE_LOCAL_DSN, tenant_id)


class StoppedBeatAlarmDbDown(StoppedBeatAlarmFixture, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.open_conn()

    def test_W_change_policy_a_later_stop_pages_with_stop_1_standing(self):
        self._stops_across_a_change(0x42, "policy", False)

    def test_W_db_down_an_observer_that_read_first_keeps_its_episode_with_no_new_beat(self):
        """F5, W-db-down-read-first. An observer that read the mark before the
        outage opens the outage episode on that mark. The database returns
        inside the stale bound with no new beat: an unchanged mark is no
        recovery at any speed, so that episode stays open, reaches a stop and
        takes the one page."""
        self.campus(tenant_id(24))
        self.config["policy"]["stale_seconds"] = 15.0  # the return must come inside the bound; a slow host's too
        self.save_config()
        stale = self.config["policy"]["stale_seconds"]
        self.observer("init")
        self.worker_once()
        stamp = self.last_beat()
        self.observer("run", "--samples", 2)
        self.env["BEAT_WATCH_DSN"] = UNAVAILABLE_LOCAL_DSN
        self.observer("run", "--samples", 3)
        self.assertEqual(self.pages(), [])
        self.env["BEAT_WATCH_DSN"] = db_util.DSN
        self.receiver(seconds=stale + 15)
        watcher = self.watch(stale + 10)
        self.assertTrue(self.wait(lambda: self.pages(), stale + 30),
                        f"no page after the database returned: {self.exported()['episodes']}")
        self.finish(watcher)
        artifact = self.exported()
        episodes = artifact["episodes"]
        first, down, back = [r["run_id"] for r in artifact["runs"]]
        [mark] = {o["sample"]["mark"] for o in artifact["observations"] if o["run_id"] == first}
        self.assertEqual(datetime.fromisoformat(mark), stamp, "the observer's first run did not read the mark")
        self.assertEqual([(e["run_id"], e["reason"], e["opening_mark"]) for e in episodes],
                         [(down, "source_observation_unavailable", mark)], episodes)
        returned = [o["decision"] for o in artifact["observations"] if o["run_id"] == back]
        self.assertTrue([d for d in returned if d["clock_consistent"] and d["source_age_seconds"] < stale],
                        f"no consistent read came inside the stale bound, so this path was not reached: {returned}")
        self.assertEqual([e["state"] for e in episodes], ["open"], f"the unchanged mark ended the outage: {episodes}")
        self.assertEqual([e for e in artifact["events"] if e["kind"] == "episode_recovered"], [], episodes)
        [(_page, subject, _acked, _by)] = self.pages()
        self.assertEqual(subject, episodes[0]["episode_id"], f"the page is not the outage episode's: {episodes}")
        self.assertTrue(STOPPED_OVER_A_MARK & set(episodes[0]["reason_history"]), episodes)
        self.assertEqual(self.last_beat(), stamp)


if __name__ == "__main__":
    unittest.main()
