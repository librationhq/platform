"""More of the stopped-beat alarm's witnesses; the failure modes they witness are enumerated
in test_stopped_beat_alarm. Sibling witnesses (`test_W_change_policy_a_later_stop_pages_with_stop_1_standing`
and `test_W_db_down_an_observer_that_read_first_keeps_its_episode_with_no_new_beat`) live in
`test_stopped_beat_alarm_db_down` so the ~325s wall-clock suite balances across CI shards."""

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
    FakeWire, StoppedBeatAlarmFixture, tenant_id)


class StoppedBeatAlarm(StoppedBeatAlarmFixture, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.open_conn()

    def test_W_change_policy_a_later_stop_pages_with_stop_1_acknowledged(self):
        self._stops_across_a_change(0x43, "policy", True)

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
