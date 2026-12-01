"""More of the stopped-beat alarm's witnesses; the failure modes they witness are enumerated
in test_stopped_beat_alarm."""

from datetime import datetime
import json
import pathlib
import sys
import time
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.stopped_beat_alarm_fixture import (  # noqa: E402
    FakeWire, STOPPED_OVER_A_MARK, StoppedBeatAlarmFixture, UNAVAILABLE_LOCAL_DSN, tenant_id)


class StoppedBeatAlarm(StoppedBeatAlarmFixture, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.open_conn()

    def test_W_change_policy_a_later_stop_pages_with_stop_1_acknowledged(self):
        self._stops_across_a_change(0x43, "policy", True)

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

    def test_W_organs_fail_a_completed_beat_with_failed_organs_is_not_a_stop(self):
        """F6. A beat whose page and page-delivery organs raise still stamps
        completion; the observer opens no episode and writes no page; the
        console reads completion only."""
        from packages.spine import page_delivery, worker
        self.campus(tenant_id(7))
        self.config["policy"]["stale_seconds"] = 25.0  # a slow host's gap between beats must not read as a stop
        self.save_config()
        conn = self.session()
        self.beat_in_process(conn, FakeWire())  # a mark to watch, so the startup grace is not what this measures
        self.observer("init")

        def boom(*a, **k):
            raise RuntimeError("witness: this organ fails every beat")
        watcher = self.watch(15)
        marks = []
        with mock.patch.object(worker, "sweep_pages", boom), mock.patch.object(page_delivery, "beat", boom):
            deadline = time.monotonic() + 16
            while time.monotonic() < deadline:
                out = self.beat_in_process(conn, FakeWire())
                self.assertIn("page", out["errors"])
                self.assertIn("page_delivery", out["errors"])
                marks.append(self.last_beat())
                time.sleep(0.4)
        self.finish(watcher)
        self.assertTrue(all(a < b for a, b in zip(marks, marks[1:])), "a beat with failed organs did not stamp")
        artifact = self.exported()
        self.assertEqual(artifact["episodes"], [], "failed organs opened a stopped-beat episode")
        self.assertEqual(self.pages(), [])
        said = self.alarm_read()
        self.assertIsNone(said["page_id"])
        status, posture = self.console_get("/api/console/send-posture")
        self.assertEqual(datetime.fromisoformat(posture["last_beat_at"].replace("Z", "+00:00")), marks[-1])
        self.assertNotIn("healthy", json.dumps(posture) + json.dumps(said))
        self.assertIsNotNone(said["observer_looked_at"], "the observer did not stamp its own mark")



if __name__ == "__main__":
    unittest.main()
