"""More of the stopped-beat alarm's witnesses; the failure modes they witness are enumerated
in test_stopped_beat_alarm."""

from datetime import datetime
import pathlib
import signal
import sys
import time
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests.stopped_beat_alarm_fixture import (  # noqa: E402
    EP, FakeWire, ONCALL, SEAT, StoppedBeatAlarmEndToEndFixture, StoppedBeatAlarmExportFixture,
    WORKER, tenant_id)


class StoppedBeatAlarmEndToEnd(StoppedBeatAlarmEndToEndFixture, unittest.TestCase):
    """On the seeded campus, through the console's own routes."""

    def test_W_e2e_a_killed_running_worker_reaches_the_seat_and_the_console_says_so(self):
        """The end-to-end verdict: a worker that was beating is killed; the
        observer pages and delivers by its own road; the receiver's own
        export holds the frame for the seat's endpoint; the console route's
        JSON says raised, handed to the wire for the seat, not yet
        acknowledged, and the observer's last look; the dispatch list
        carries the page; the existing route acknowledges it by name.
        Subsumes W-road's road on the seeded campus and the acknowledgement
        half of W-recovery."""
        self.observer("init")
        worker = self.spawn(WORKER, "--interval", 1)
        first = self.wait(self.last_beat, 40)
        self.assertTrue(self.wait(lambda: (self.last_beat() or first) > first, 20), "the worker was not beating")
        worker.send_signal(signal.SIGKILL)
        worker.wait(timeout=10)
        receiver = self.receiver(seconds=30)
        watcher = self.watch(10)
        self.wait(lambda: self.frames(), 20)
        self.finish(watcher)
        artifact = self.exported()
        episode = artifact["episodes"][-1]["episode_id"]
        mine = self.mine(episode)
        self.assertEqual(len(mine), 1, "the seat's page did not leave by the observer's road")
        page_id = mine[0][0]
        [frame] = [f for f in self.frames() if page_id in f["payload"]["body"]]
        self.assertEqual(frame["payload"]["endpoint"], EP)
        said = self.alarm_json()
        self.assertEqual({k: said[k] for k in ("page_id", "delivery", "seat_ref", "acknowledged_by")},
                         dict(page_id=page_id, delivery="handed_to_wire", seat_ref=ONCALL, acknowledged_by=None))
        self.assertIsNotNone(said["raised_at"])
        self.assertIsNotNone(said["observer_looked_at"])
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        self.assertEqual(TestClient(app).get("/api/console/beat-alarm").status_code, 401,
                         "the alarm's read names a seat and is gated")
        listed = self.client.get("/api/console/dispatch").json()
        self.assertIn(("stopped_beat", page_id), [(p["subject_kind"], p["page_id"]) for p in listed["pages"]])
        r = self.oncall_client.post(f"/api/console/pages/{page_id}/acknowledge", json={})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self.alarm_json()["acknowledged_by"], ONCALL)
        self.close_children()
        self.assertEqual(receiver.returncode, 0)
        self.save_evidence("alarm-e2e", observer=artifact, receiver=self.receiver_read(), console=said)

    def test_W_recovery_writes_no_page_acknowledges_nothing_and_stops_the_pass(self):
        """F8. Beats resume: the observer records recovery and stops running
        its pass; only the acknowledge route, under a person's name, answers
        the page; the console shows both."""
        self.config["policy"]["stale_seconds"] = 10.0  # one stop here: a slow host's gap must not open a second
        self.save_config()
        self.observer("init")
        self.worker_once()
        receiver = self.receiver(seconds=60)
        watcher = self.watch(40)
        self.wait(lambda: self.exported()["episodes"] and self.mine(self.exported()["episodes"][-1]["episode_id"]), 30)
        episode = self.exported()["episodes"][-1]["episode_id"]
        self.assertEqual(len(self.mine(episode)), 1, "the stop wrote no page")
        self.worker_once()
        conn = self.session()
        while watcher.poll() is None:  # keep beating, so no second stop opens
            self.beat_in_process(conn)
            time.sleep(0.3)
        self.finish(watcher)
        artifact = self.exported()
        recoveries = [e["sequence"] for e in artifact["events"] if e["kind"] == "episode_recovered"
                      and e["data"]["episode_id"] == episode]
        self.assertTrue(recoveries, "the observer never recorded the recovery")
        recovered = recoveries[0]
        after = [a for a in artifact.get("alarms", []) if a["sequence"] > recovered and a["episode_id"] == episode]
        self.assertEqual(after, [], "the observer kept running its pass after recovery")
        [(page_id, _s, acked_at, _by)] = self.mine(episode)
        self.assertIsNone(acked_at, "recovery acknowledged the page")
        said = self.alarm_json()
        self.assertEqual((said["page_id"], said["acknowledged_by"]), (page_id, None))
        self.assertGreater(self.last_beat(), datetime.fromisoformat(said["raised_at"].replace("Z", "+00:00")))
        r = self.oncall_client.post(f"/api/console/pages/{page_id}/acknowledge", json={})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self.alarm_json()["acknowledged_by"], ONCALL)
        self.close_children()
        self.assertEqual(receiver.returncode, 0)


class StoppedBeatAlarmExport(StoppedBeatAlarmExportFixture, unittest.TestCase):
    """F3, MEASURED AND PINNED: the alarm's card-free seals and a campus's card
    export. The alarm is driven by the real observer CLI over a stopped worker,
    then the real chain organ (`worker._seal`), a real export and both
    verifiers."""

    def test_W_export_card_free_seals_lie_inside_the_tenant_checkpoint_and_each_campus_verifies_green(self):
        """The control: a campus with nothing card-free verifies GREEN. A
        delivered fold-quarantine page, and the alarm's page on a campus whose
        beats stop: each writes the card-free `page.sent` and
        `page.delivery_attempted`, each lies inside the tenant checkpoint
        `worker._seal` signs, and the export verifies GREEN."""
        from packages.spine import page_delivery, paging
        self.campus(tenant_id(0x20))
        res, rc, line, free = self.verdicts(self.card(), "control.json")
        self.assertEqual((res.ok, rc, free), (True, 0, []), "the control campus did not verify GREEN")
        self.assertTrue(line.startswith("GREEN: "), line)
        self.campus(tenant_id(0x21))
        card = self.card()
        conn = self.session()
        self.assertEqual(paging._page(conn, tenant_id=self.tenant, subject_kind="fold_quarantine",
                                      subject_id="00000000-0000-4000-8000-0000a1a00f20", card_id=None,
                                      contact_ref=ONCALL, channel="seam", ack_minutes=15,
                                      extra={"quarantine_reason": "fixture"}), 1)
        self.assertEqual(page_delivery.beat(conn, tenant_id=self.tenant, wire=FakeWire())["accepted"], 1)
        self.assert_green_inside_the_tenant_checkpoint(self.verdicts(card, "same_class.json"), "same_class.json",
                                                       ["page.sent", "page.delivery_attempted"])
        self.campus(tenant_id(0x22))
        card = self.card()
        self.observer("init")
        self.worker_once()
        receiver = self.receiver(seconds=30)
        watcher = self.watch(8)
        self.wait(lambda: self.attempts() and self.attempts()[0][2] == "accepted", 20)
        self.assertEqual(len(self.pages()), 1, "the alarm wrote no page to measure")
        self.finish(watcher)
        self.close_children()
        self.assertEqual(receiver.returncode, 0)
        self.assert_green_inside_the_tenant_checkpoint(self.verdicts(card, "alarm.json"), "alarm.json",
                                                       ["page.sent", "page.delivery_attempted"])



if __name__ == "__main__":
    unittest.main()
