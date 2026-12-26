"""More of the stopped-beat alarm's witnesses; the failure modes they witness are enumerated
in test_stopped_beat_alarm. The configuration changes are in test_stopped_beat_alarm_changes_stepped."""

from datetime import datetime
import json
import pathlib
import sys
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

    def test_W_organs_fail_a_completed_beat_with_failed_organs_is_not_a_stop(self):
        """F6. A beat whose page and page-delivery organs raise still stamps
        completion; the observer opens no episode and writes no page, though
        twice its stale bound passes; the console reads completion only. The
        same observer calls the stop once those beats end."""
        from packages.spine import page_delivery, worker
        self.campus(tenant_id(7))
        self.config["policy"]["stale_seconds"] = 600.0
        self.save_config()
        conn = self.session()
        self.beat_in_process(conn, FakeWire())  # a mark to watch, so the startup grace is not what this measures
        self.observer("init")

        def boom(*a, **k):
            raise RuntimeError("witness: this organ fails every beat")
        marks = []
        with mock.patch.object(worker, "sweep_pages", boom), mock.patch.object(page_delivery, "beat", boom):
            for _ in range(3):  # 1200 s in all, 400 s between two beats
                self.time_passes(400)
                out = self.beat_in_process(conn, FakeWire())
                self.assertIn("page", out["errors"])
                self.assertIn("page_delivery", out["errors"])
                marks.append(self.last_beat())
                self.look()
        artifact = self.exported()
        self.assertEqual(artifact["episodes"], [], "failed organs opened a stopped-beat episode")
        self.assertTrue(all(a < b for a, b in zip(marks, marks[1:])), "a beat with failed organs did not stamp")
        self.assertEqual(self.pages(), [])
        said = self.alarm_read()
        self.assertIsNone(said["page_id"])
        status, posture = self.console_get("/api/console/send-posture")
        self.assertEqual(datetime.fromisoformat(posture["last_beat_at"].replace("Z", "+00:00")), marks[-1])
        self.assertNotIn("healthy", json.dumps(posture) + json.dumps(said))
        self.assertIsNotNone(said["observer_looked_at"], "the observer did not stamp its own mark")
        self.time_passes(1200)
        self.look()
        self.assertEqual([e["reason"] for e in self.exported()["episodes"]], ["no_completed_beat_recorded"],
                         "the same time without those beats is no stop to this observer, so no episode showed nothing")


if __name__ == "__main__":
    unittest.main()
