"""F18 of the stopped-beat alarm (test_stopped_beat_alarm) for every configuration change, on a clock this test moves.

Three stops under one observer journal, with stop 1's page standing or acknowledged and the configuration's generation
changed, its policy changed, or nothing changed. The observer's own loop (`beat_watch.run`), journal, probe, page lane
and delivery run in this process against the real database and the fictional receiver's process; only the loop's poll
wait is replaced: it moves the database's clock and the observer's monotonic clock on by the same seconds. So a stop is
as old as this test makes it, and nothing waits. A run is a count of looks, and a beat is eight seconds old at a
look against a bound of forty, so what a slow host really spends on a look neither ends a run early nor makes a stop
of a beating worker.

The same story with a real worker, a real observer process and real time is
`test_W_change_generation_a_later_stop_pages_with_stop_1_acknowledged`. Fictional data only."""
import json
import pathlib
import sys
import time
import types
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.operations import beat_watch  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.stopped_beat_alarm_fixture import (  # noqa: E402
    ALARM_DSN, EP, ONCALL, StoppedBeatAlarmFixture, WIRE, tenant_id)

STALE, POLL = 40.0, 8.0  # the story ends before a page's 15 minutes to answer do: no backup, no manual phase
PAST = int(STALE / POLL) + 3  # looks that carry a stop past the bound, with looks to spare that must add no page


class StoppedBeatAlarmChangesStepped(StoppedBeatAlarmFixture, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.open_conn()

    def observe(self, looks, each_poll=lambda n: None):
        """One run of the observer for a count of looks, POLL apart; `each_poll` hears how many are done."""
        done = 0

        def poll(wait):
            nonlocal done
            done += 1
            self.ahead += wait
            self.time_passes(wait)
            each_poll(done)
        clock = types.SimpleNamespace(monotonic=lambda: time.monotonic() + self.ahead, sleep=poll)
        with mock.patch.object(beat_watch, "time", clock):
            beat_watch.run(beat_watch.load_config(self.config_path), samples=looks, dsn=ALARM_DSN)

    def exported(self):
        journal = beat_watch.Journal(beat_watch.load_config(self.config_path), readonly=True)
        try:
            return json.loads(json.dumps(journal.export()))
        finally:
            journal.close()

    def three_stops(self, n, change, acknowledged):
        self.ahead = 0.0
        self.campus(tenant_id(n))
        self.config["policy"].update(stale_seconds=STALE, poll_seconds=POLL)
        self.save_config()
        beat_watch.initialize(beat_watch.load_config(self.config_path))
        worker = self.session()
        self.receiver()
        stops = 0

        def newest_run():
            art = self.exported()
            run_id = art["runs"][-1]["run_id"]
            return [[x for x in art[kind] if x["run_id"] == run_id] for kind in ("observations", "alarms")]

        def holds(label):
            """Pages equal stops, one each."""
            pages = self.pages()
            why = f"{label}: {pages} {[(e['state'], e['recovery_status']) for e in self.exported()['episodes']]}"
            self.assertEqual(len(pages), stops, why)
            self.assertEqual(len({p[1] for p in pages}), stops, why)
            return pages, why

        def stop_is_paged(label):
            nonlocal stops
            stops += 1
            pages, why = holds(label)
            newest = pages[-1][0]
            self.assertEqual([tuple(a[1:4]) for a in self.attempts() if a[0] == newest], [(1, "accepted", WIRE)], why)
            [frame] = [f for f in self.frames() if newest in f["payload"]["body"]]
            self.assertEqual(frame["payload"]["endpoint"], EP)
            said = self.alarm_read()
            self.assertEqual({k: said[k] for k in ("page_id", "delivery", "seat_ref", "acknowledged_by")},
                             dict(page_id=newest, delivery="handed_to_wire", seat_ref=ONCALL, acknowledged_by=None), why)
            return newest

        def restart_inside_the_stop(label):
            self.observe(3)
            _looks, alarms = newest_run()
            _pages, why = holds(label)
            self.assertTrue(alarms, "the restarted observer never read the stop: " + why)
            self.assertEqual({a["page"] for a in alarms}, {"exists"}, why)

        def resume_then_stop(label):
            self.beat_in_process(worker)
            self.observe(PAST * 2, lambda done: self.beat_in_process(worker) if done <= PAST else None)
            looks, _alarms = newest_run()
            beating = [o["decision"] for o in looks if o["decision"]["progress"]]
            self.assertGreaterEqual(len(beating), STALE / POLL, "the observer did not read the beats go on past the bound")
            self.assertEqual({d["reason"] for d in beating}, {None}, "a beating worker was called stopped")
            stop_is_paged(label)

        self.beat_in_process(worker)
        self.observe(PAST)
        first = stop_is_paged("stop-1")
        if acknowledged:
            self.acknowledge_on_the_console(first)
        if change == "generation":
            self.config["configured_generation"] = "fictional-generation-2"
        elif change == "policy":
            self.config["policy"]["retry_seconds"] = 0.3
        self.save_config()
        restart_inside_the_stop("restart-in-stop-1")
        resume_then_stop("stop-2")
        restart_inside_the_stop("restart-in-stop-2")
        resume_then_stop("stop-3")
        pages, why = holds("end")
        self.assertEqual(pages[0][2] is not None, acknowledged, why)
        old = self.exported()["episodes"][0]
        self.assertEqual((old["state"], old["recovery_status"]),
                         ("open", "suspended_configuration_changed") if change else ("completion_resumed", old["recovery_status"]),
                         why)

    def test_W_change_generation_a_later_stop_pages_with_stop_1_standing(self):
        self.three_stops(0x40, "generation", False)

    def test_W_change_generation_a_later_stop_pages_with_stop_1_acknowledged(self):
        self.three_stops(0x41, "generation", True)

    def test_W_change_policy_a_later_stop_pages_with_stop_1_standing(self):
        self.three_stops(0x42, "policy", False)

    def test_W_change_policy_a_later_stop_pages_with_stop_1_acknowledged(self):
        self.three_stops(0x43, "policy", True)

    def test_W_change_control_no_change_one_page_per_stop_never_more(self):
        self.three_stops(0x44, None, False)


if __name__ == "__main__":
    unittest.main()
