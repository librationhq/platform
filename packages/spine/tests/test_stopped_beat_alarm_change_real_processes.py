"""F18 of the stopped-beat alarm (test_stopped_beat_alarm) with a real worker, a real observer process and real time.

One configuration change, in a module of its own because it waits in real time and CI deals whole modules. Every other
change is told on a stepped clock in test_stopped_beat_alarm_changes_stepped."""

import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.stopped_beat_alarm_fixture import StoppedBeatAlarmFixture  # noqa: E402


class StoppedBeatAlarm(StoppedBeatAlarmFixture, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.open_conn()

    def test_W_change_generation_a_later_stop_pages_with_stop_1_acknowledged(self):
        self._stops_across_a_change(0x41, "generation", True)


if __name__ == "__main__":
    unittest.main()
