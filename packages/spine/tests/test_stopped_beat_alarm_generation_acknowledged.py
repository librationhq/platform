"""More of the stopped-beat alarm's witnesses; the failure modes they witness are enumerated
in test_stopped_beat_alarm."""

import pathlib
import signal
import sys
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
        not be this path's. The bound here is ten minutes, no slow host's gap,
        and the stop is an hour the database's clock moves on. The run proves
        the path from its journal: the outage episode ended on a consistent
        read inside the bound, against its empty mark. A run that misses that
        fails there, naming what it saw."""
        self.campus(tenant_id(23))
        self.config["policy"]["stale_seconds"] = 600.0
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
        self.receiver()
        beats = self.session()
        for _ in range(2):  # beats go on across the return
            self.beat_in_process(beats)
            self.look()
        self.assertEqual([e["state"] for e in self.exported()["episodes"]], ["completion_resumed"],
                         "no fresh mark ended the outage episode")
        self.assertEqual(self.pages(), [], f"a page was written while beats went on: {self.exported()['episodes']}")
        self.time_passes(3600)
        self.look()
        artifact = self.exported()
        episodes = artifact["episodes"]
        self.assertTrue(self.pages(), f"no page after the beats stopped: {episodes}")
        back = artifact["runs"][1]["run_id"]
        ended = [o["decision"] for o in artifact["observations"]
                 if o["run_id"] == back and o["sample"] == (episodes[0].get("recovery") or {}).get("sample")]
        self.assertTrue([d for d in ended if d["recover"] and d["clock_consistent"] and d["source_age_seconds"] < stale]
                        and episodes[0]["opening_mark"] is None,
                        f"the outage episode did not end on a consistent read inside the bound against its empty "
                        f"mark, so this path was not reached: {ended} {episodes}")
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
        self.config["policy"]["stale_seconds"] = 600.0  # one stop here: a slow host's gap must not open a second
        self.save_config()
        self.observer("init")
        worker = self.spawn(WORKER, "--interval", 1)
        self.assertTrue(self.wait(lambda: self.last_beat() is not None, 40), "the worker never beat")
        worker.send_signal(signal.SIGTERM)
        worker.wait(timeout=30)
        self.assertIsNotNone(worker.poll(), "the worker is still alive")
        stamp = self.stopped_long_ago()
        conn = self.session()

        def seed(subject):
            self.assertEqual(paging._page(conn, tenant_id=self.tenant, subject_kind="fold_quarantine",
                                          subject_id=subject, card_id=None, contact_ref=ONCALL, channel="seam",
                                          ack_minutes=15, extra={"quarantine_reason": "fixture"}), 1)
            return next(p[0] for p in self.pages("fold_quarantine") if p[1] == subject)

        other_page = seed(other)
        receiver = self.receiver()
        self.look()
        self.assertEqual([a[1:3] for a in self.attempts() if a[0] == other_page], [(1, "accepted")],
                         "the observer's pass did not send the other due page once")
        [(alarm_page, _s, _acked, _by)] = self.pages()
        self.assertEqual({(a[0], a[1], a[2], a[3]) for a in self.attempts()},
                         {(other_page, 1, "accepted", WIRE), (alarm_page, 1, "accepted", WIRE)})
        self.assertGreaterEqual(len([a for a in self.alarms() if a["delivery"]]), 2,
                                "the observer never ran a second pass")
        self.assertEqual(self.last_beat(), stamp, "a beat moved while the pages left")
        self.assertIsNotNone(worker.poll(), "a worker process was alive when the pages left")
        self.worker_once()
        self.look()
        self.assertEqual([e["state"] for e in self.exported()["episodes"]], ["completion_resumed"],
                         "the observer never recorded the recovery")
        later_page = seed(later)
        self.look()
        artifact = self.exported()
        passes = [a["delivery"] for a in artifact["alarms"] if a["delivery"]]
        self.assertGreaterEqual(len(passes), 2)
        self.assertEqual((sum(d["accepted"] for d in passes), passes[-1]["accepted"], passes[-1]["sent"]), (2, 0, 0),
                         "a later pass sent a page again")
        recovery = next(e["sequence"] for e in artifact["events"] if e["kind"] == "episode_recovered")
        self.assertGreaterEqual(len([o for o in artifact["observations"] if o["sequence"] > recovery]), 8)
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
        self.config["policy"]["stale_seconds"] = 0.5  # by the observer's own clock: eight looks span a second
        self.save_config()
        self.observer("init")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.tenants SET last_beat_at = now() + interval '1 hour' WHERE tenant_id = %s",
                        (self.tenant,))
        self.receiver()
        self.look()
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
