"""Attack on the stopped-beat alarm (pull request 1240, issue 615), round two.

B4 of round one, on a path its cure leaves open: a stop first seen inside an
episode that an outage opened. The state is held by construction: the observer
cannot read the database while the worker beats on, and every wait is for a
recorded state on the database's own clock. Fictional data only.
"""
from datetime import datetime
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.stopped_beat_alarm_fixture import (  # noqa: E402
    StoppedBeatAlarmFixture, UNAVAILABLE_LOCAL_DSN, tenant_id)


class StoppedBeatAlarmAttackRoundTwo(StoppedBeatAlarmFixture, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.open_conn()

    def _db_now(self):
        return self.rows("SELECT clock_timestamp() FROM spine.tenants WHERE tenant_id = %s")[0][0]

    def test_B4_a_stop_first_seen_inside_an_outage_is_sealed_with_its_own_start(self):
        """The observer reads a beat, then cannot reach the database: with the policy's
        `alert_unavailable` it opens an outage episode. The worker beats on after the
        outage began, then stops. The observer reads the stop in that same episode and
        pages it under the episode's id, and the sealed page.sent carries the outage's
        start as the stop's: earlier than a beat the worker really completed."""
        self.campus(tenant_id(0x76))
        self.config["policy"]["stale_seconds"] = 0.5  # no observer reads the database while the worker beats
        self.save_config()
        self.observer("init")
        self.worker_once()
        self.observer("run", "--once")  # one look reads the beat and can open no stop
        self.env["BEAT_WATCH_DSN"] = UNAVAILABLE_LOCAL_DSN
        self.observer("run", "--samples", 3)
        [episode] = self.exported()["episodes"]
        self.assertEqual(episode["reason"], "source_observation_unavailable")
        outage_began = datetime.fromisoformat(episode["opened_at"])
        self.assertTrue(self.wait(lambda: self._db_now() > outage_began, 30),
                        "the database's clock never passed the outage's start")
        self.worker_once()
        beat_during = self.last_beat()
        self.assertGreater(beat_during, outage_began, "the beat is not after the outage began: nothing to tell apart")
        stale = self.config["policy"]["stale_seconds"]
        self.assertTrue(self.wait(lambda: (self._db_now() - beat_during).total_seconds() > stale, 40),
                        "the beat never went stale")
        self.env["BEAT_WATCH_DSN"] = db_util.DSN
        self.look()
        self.assertTrue(self.pages(), "the stop was never paged")
        [sealed] = [p for p in self.staged("page.sent") if p["subject_kind"] == "stopped_beat"]
        self.assertGreater(datetime.fromisoformat(sealed["episode_opened_at"]), beat_during,
                           "the sealed record says this stop began before a beat that completed")


if __name__ == "__main__":
    unittest.main()
