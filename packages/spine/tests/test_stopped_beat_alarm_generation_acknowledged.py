"""More of the stopped-beat alarm's witnesses; the failure modes they witness are enumerated
in test_stopped_beat_alarm."""

from datetime import datetime
import pathlib
import signal
import sys
import threading
import time
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.stopped_beat_alarm_fixture import (  # noqa: E402
    EP, ONCALL, STOPPED_OVER_A_MARK, StoppedBeatAlarmFixture, UNAVAILABLE_LOCAL_DSN, WIRE, WORKER,
    tenant_id)


class StoppedBeatAlarm(StoppedBeatAlarmFixture, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.open_conn()

    def test_W_change_generation_a_later_stop_pages_with_stop_1_acknowledged(self):
        self._stops_across_a_change(0x41, "generation", True)

    def test_W_cli_silent_what_the_real_worker_cli_does_with_a_lapsed_mark(self):
        """F15 (D19). `python -m packages.spine.worker --once`, as it stands.
        With no campus calendar the page organ does not run, so nothing is
        written. With a calendar the row is written and NOTHING delivers it:
        the CLI hands the beat no SMS seam. `delivered in the same beat` is a
        claim only where a seam exists."""
        self.campus(tenant_id(21))
        self._lapsed_mark()
        p = self.run_child(WORKER, "--once")
        self.assertEqual(self.pages("observer_silent"), [], "no calendar, and yet a page")
        self.assertIn("calendar unconfigured", p.stdout)
        self.assertIsNotNone(self.last_beat())
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.tenants SET timezone = 'America/New_York' WHERE tenant_id = %s", (self.tenant,))
        p = self.run_child(WORKER, "--once")
        self.assertEqual(len(self.pages("observer_silent")), 1, "the CLI's page organ wrote no row: " + p.stderr)
        self.assertIn("sms (no provider)", p.stdout)
        self.assertEqual(self.attempts(), [], "the CLI delivered with no seam")
        self.assertEqual(self.alarm_read()["page_id"], None, "the rail's sentence is the stopped-beat page's")
        p = self.run_child(WORKER, "--once")
        self.assertEqual(len(self.pages("observer_silent")), 1, "a second beat paged the same silent run")
        self.assertEqual(self.attempts(), [])

    def test_W_db_down_a_fresh_mark_at_the_return_ends_the_outage_and_the_later_stop_takes_the_page(self):
        """F5, W-db-down-fresh-mark. An observer that has never read opens the
        outage episode with an empty mark. Beats go on across the return, so a
        mark younger than the stale bound ends that episode, and no page is
        written. The stop after it opens its own episode, and that episode
        takes the one page; the outage episode takes none.

        The path holds only while no gap between two beats reaches the bound:
        a longer gap is a stop of its own, which opens its own episode and
        takes its own page (W-flap's rule), so the episode count below would
        not be this path's. The bound here is 15 s, and the run proves the
        path from its journal: the outage episode ended on a consistent read
        inside the bound, against its empty mark, and the largest gap between
        two marks the observer read while beats went on stayed under the
        bound. A run that misses either fails there, naming what it saw."""
        self.campus(tenant_id(23))
        self.config["policy"]["stale_seconds"] = 15.0  # a slow host's gap between two beats must not be a stop here
        self.save_config()
        stale = self.config["policy"]["stale_seconds"]
        self.observer("init")
        self.beat_in_process(self.session())
        self.env["BEAT_WATCH_DSN"] = UNAVAILABLE_LOCAL_DSN
        self.observer("run", "--samples", 3)
        [outage] = self.exported()["episodes"]
        self.assertEqual((outage["reason"], outage["opening_mark"], outage["state"]),
                         ("source_observation_unavailable", None, "open"), outage)
        self.env["BEAT_WATCH_DSN"] = db_util.DSN
        stop, errors, conn, before = threading.Event(), [], self.session(), self.last_beat()

        def beating():  # its own thread, so reading the journal never spaces the beats out
            while not stop.is_set():
                try:
                    self.beat_in_process(conn)
                except Exception as exc:  # noqa: BLE001 — named in the asserts below
                    errors.append(repr(exc))
                    return
                stop.wait(0.2)
        beater = threading.Thread(target=beating, daemon=True)
        self.addCleanup(beater.join, 30)
        self.addCleanup(stop.set)
        beater.start()
        self.assertTrue(self.wait(lambda: errors or self.last_beat() > before, 20) and not errors,
                        f"the beats did not go on: {errors}")
        self.receiver(seconds=stale + 45)
        watcher = self.watch(stale + 40)
        episodes = self.wait(lambda: [e for e in self.exported()["episodes"] if e["state"] != "open"], 30)
        self.assertTrue(episodes, f"no fresh mark ended the outage episode: {self.exported()['episodes']} {errors}")
        self.assertEqual(self.pages(), [], f"a page was written while beats went on: {self.exported()['episodes']}")
        stop.set()
        beater.join(30)
        self.assertEqual(errors, [])
        self.assertTrue(self.wait(lambda: self.pages(), stale + 20),
                        f"no page after the beats stopped: {self.exported()['episodes']}")
        self.finish(watcher)
        artifact = self.exported()
        episodes = artifact["episodes"]
        back = artifact["runs"][-1]["run_id"]
        ended = [o["decision"] for o in artifact["observations"]
                 if o["run_id"] == back and o["sample"] == (episodes[0].get("recovery") or {}).get("sample")]
        self.assertTrue([d for d in ended if d["recover"] and d["clock_consistent"] and d["source_age_seconds"] < stale]
                        and episodes[0]["opening_mark"] is None,
                        f"the outage episode did not end on a consistent read inside the bound against its empty "
                        f"mark, so this path was not reached: {ended} {episodes}")
        marks = []
        for o in artifact["observations"]:
            mark = o["sample"]["mark"] if o["run_id"] == back and o["sample"]["outcome"] == "read" else None
            if mark and mark not in marks[-1:]:
                marks.append(mark)
        gaps = [(datetime.fromisoformat(b) - datetime.fromisoformat(a)).total_seconds() for a, b in zip(marks, marks[1:])]
        gap = max(gaps, default=0.0)
        self.assertLess(gap, stale, f"a gap of {gap:.2f} s between two marks read while beats went on reached the "
                                    f"{stale} s bound, a stop of its own, so this path was not reached: {episodes}")
        self.assertEqual([(e["episode_id"], e["state"]) for e in episodes[:1]],
                         [(outage["episode_id"], "completion_resumed")], episodes)
        self.assertEqual(len(episodes), 2, episodes)
        [(_page, subject, _acked, _by)] = self.pages()
        self.assertEqual(subject, episodes[1]["episode_id"], f"the page is not the later stop's: {episodes}")
        self.assertNotEqual(subject, outage["episode_id"], episodes)
        self.assertIn(episodes[1]["reason"], STOPPED_OVER_A_MARK, episodes)
        self.assertEqual([p for p in self.pages() if p[1] == outage["episode_id"]], [],
                         f"the ended outage episode took a page: {episodes}")

    def test_W_other_due_the_observers_pass_sends_every_due_page_once_until_recovery(self):
        """F17. Beside the alarm's page stands a fold-quarantine page, written
        by its own writer after the real worker process is gone. The observer's
        passes send each page once, try 1, by attempts and the receiver's own
        record, and a later pass sends neither again. After recovery a page that
        falls due is the worker's to deliver: the observer sends it nothing."""
        from packages.spine import paging
        other, later = "00000000-0000-4000-8000-0000a1a00f30", "00000000-0000-4000-8000-0000a1a00f31"
        self.campus(tenant_id(0x30))
        self.config["policy"]["stale_seconds"] = 15.0  # one stop here: a slow host's gap must not open a second
        self.save_config()
        self.observer("init")
        worker = self.spawn(WORKER, "--interval", 1)
        self.assertTrue(self.wait(lambda: self.last_beat() is not None, 40), "the worker never beat")
        worker.send_signal(signal.SIGTERM)
        worker.wait(timeout=30)
        self.assertIsNotNone(worker.poll(), "the worker is still alive")
        stamp = self.last_beat()
        conn = self.session()

        def seed(subject):
            self.assertEqual(paging._page(conn, tenant_id=self.tenant, subject_kind="fold_quarantine",
                                          subject_id=subject, card_id=None, contact_ref=ONCALL, channel="seam",
                                          ack_minutes=15, extra={"quarantine_reason": "fixture"}), 1)
            return next(p[0] for p in self.pages("fold_quarantine") if p[1] == subject)

        other_page = seed(other)
        receiver = self.receiver(seconds=60)
        watcher = self.watch(45)
        self.wait(lambda: len([a for a in self.attempts() if a[2] == "accepted"]) >= 2, 40)
        self.assertEqual([a[1:3] for a in self.attempts() if a[0] == other_page], [(1, "accepted")],
                         "the observer's pass did not send the other due page once")
        [(alarm_page, _s, _acked, _by)] = self.pages()
        self.assertEqual({(a[0], a[1], a[2], a[3]) for a in self.attempts()},
                         {(other_page, 1, "accepted", WIRE), (alarm_page, 1, "accepted", WIRE)})
        self.assertTrue(self.wait(lambda: len([a for a in self.alarms() if a["delivery"]]) >= 2, 20),
                        "the observer never ran a second pass")
        self.assertEqual(self.last_beat(), stamp, "a beat moved while the pages left")
        self.assertIsNotNone(worker.poll(), "a worker process was alive when the pages left")
        self.worker_once()
        recovered, later_page = False, None
        while watcher.poll() is None:  # keep beating, so no second stop opens
            self.beat_in_process(conn)
            if not recovered and any(e["state"] != "open" for e in self.exported()["episodes"]):
                recovered, later_page = True, seed(later)
            time.sleep(0.3)
        self.finish(watcher)
        artifact = self.exported()
        passes = [a["delivery"] for a in artifact["alarms"] if a["delivery"]]
        self.assertGreaterEqual(len(passes), 2)
        self.assertEqual((sum(d["accepted"] for d in passes), passes[-1]["accepted"], passes[-1]["sent"]), (2, 0, 0),
                         "a later pass sent a page again")
        self.assertTrue(recovered, "the observer never recorded the recovery")
        recovery = next(e["sequence"] for e in artifact["events"] if e["kind"] == "episode_recovered")
        self.assertEqual([a for a in artifact["alarms"] if a["sequence"] > recovery], [],
                         "the observer kept running its pass after recovery")
        self.assertEqual([a for a in self.attempts() if a[0] == later_page], [],
                         "the observer sent a page that fell due after recovery")
        frames = self.frames()
        refs = {a[0]: a[4] for a in self.attempts()}
        self.assertEqual(sorted(f["message_id"] for f in frames), sorted(refs.values()))
        self.assertEqual({f["payload"]["endpoint"] for f in frames}, {EP})
        for page_id, ref in refs.items():
            [frame] = [f for f in frames if f["message_id"] == ref]
            self.assertIn(page_id, frame["payload"]["body"])
        self.assertEqual(sorted(s["page_id"] for s in self.staged("page.delivery_attempted")), sorted(refs))
        self.close_children()
        self.assertEqual(receiver.returncode, 0)
        self.save_evidence("alarm-other-due", observer=artifact, receiver=self.receiver_read())

    def test_W_unsure_clock_an_unchanged_mark_read_under_an_unsure_clock_is_paged(self):
        """F1/F7, the second stopped-beat reason: a mark ahead of the
        database's clock never makes a consistent pair of reads, so the
        observer's own unchanged-mark clock decides the stop; the page is
        written and delivered try 1 to the roster's fictional endpoint."""
        self.campus(tenant_id(0x50))
        self.observer("init")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.tenants SET last_beat_at = now() + interval '1 hour' WHERE tenant_id = %s",
                        (self.tenant,))
        self.receiver(seconds=25)
        watcher = self.watch(8)
        self.wait(lambda: self.attempts() and self.attempts()[0][2] == "accepted", 20)
        self.finish(watcher)
        self.assertEqual(len(self.pages()), 1, "a stop read under an unsure clock was not paged")
        [(page_id, *_)] = self.pages()
        [sent] = [p for p in self.staged("page.sent") if p["subject_kind"] == "stopped_beat"]
        self.assertEqual(sent["reason"], "unchanged_completion_with_clock_uncertainty")
        self.assertEqual([tuple(a[:4]) for a in self.attempts()], [(page_id, 1, "accepted", WIRE)])
        [frame] = self.frames()
        self.assertEqual(frame["payload"]["endpoint"], EP)
        self.assertIn(page_id, frame["payload"]["body"])



if __name__ == "__main__":
    unittest.main()
