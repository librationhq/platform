"""Attack on the stopped-beat alarm (pull request 1240, issue 615), round one.

Five blocking defects and one open one, each held open by construction: no listener on a socket path, a
stopped process, an open transaction, or rows. No test here needs a receiver to
answer, and none sleeps to let a race happen: every wait is for a recorded state.
Fictional data only.
"""
from datetime import datetime
import os
import pathlib
import signal
import sys
import threading
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import page_delivery, paging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.stopped_beat_alarm_fixture import (  # noqa: E402
    EP, FakeWire, ONCALL, StoppedBeatAlarmFixture, tenant_id)


class StoppedBeatAlarmAttack(StoppedBeatAlarmFixture, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.open_conn()

    def _waiting_card(self):
        """One card nobody owns, whose clock ran out: the page lane owes its page."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') RETURNING card_id",
                        (self.tenant,))
            [card] = cur.fetchone()
            cur.execute("INSERT INTO spine.escalation_tasks (tenant_id, card_id, kind) "
                        "VALUES (%s, %s, 'card_waiting_owner_assigned')", (self.tenant, card))

    def _lapsed(self):
        return self.rows("SELECT observer_look_again_by < clock_timestamp() FROM spine.tenants "
                         "WHERE tenant_id = %s")[0][0]

    def test_B1_a_wire_nobody_could_reach_leaves_every_page_owed(self):
        """The worker is stopped and nothing listens on the receiver's socket, so no
        byte can leave. Main's rule (issue 502): a wire that could not be opened writes
        no attempt and the page stays owed. The observer's seam has no `open_send`, so
        each pass is recorded as a send whose outcome is unknown, and two polls use up
        both tries of the stop's page AND of another page already owed to the same
        seat. When the worker returns with a wire that works, it sends neither."""
        self.campus(tenant_id(0x70))
        self.observer("init")
        self.worker_once()
        self.stopped_long_ago()
        self._waiting_card()
        paging.sweep_pages(self.session(), tenant_id=self.tenant, window_at=lambda _m: "after_hours")
        self.look(10)
        passes = [a for a in self.alarms() if a["delivery"]][2:]
        self.assertTrue(passes, "the observer never ran three delivery passes")
        owed = {p[0] for p in self.pages() + self.pages("escalation_task")}
        self.assertEqual(len(owed), 2)
        wire = FakeWire()
        page_delivery.beat(self.session(), tenant_id=self.tenant, wire=wire)
        self.assertEqual([endpoint for endpoint, _b, _r in wire.sent], [EP, EP],
                         f"no byte ever left, yet the pages are no longer owed: {self.attempts()}")
        self.assertEqual({p for p in owed if any(p in body for _e, body, _r in wire.sent)}, owed)

    def test_B2_an_observer_that_goes_silent_twice_in_one_run_is_paged_twice(self):
        """The observer stops past its own deadline, is paged, is acknowledged, comes
        back and looks again. Then the same run dies. Its second silence passes a new
        deadline, and the worker's beat pages nobody: one page per run, ever."""
        self.campus(tenant_id(0x71))
        # The one test in which the observer's own deadline really lapses, twice: short bounds, waited out.
        self.config["policy"].update(stale_seconds=4.0, connect_timeout_seconds=1, statement_timeout_seconds=1,
                                     io_timeout_seconds=0.4)
        self.save_config()
        conn = self.session()
        self.beat_in_process(conn, FakeWire())
        self.observer("init")
        watcher = self.watch(120)
        self.addCleanup(lambda: watcher.poll() is None and watcher.kill())

        def looked():
            return self.rows("SELECT observer_looked_at FROM spine.tenants WHERE tenant_id = %s")[0][0]
        self.assertTrue(self.wait(looked, 20), "the observer never looked")
        watcher.send_signal(signal.SIGSTOP)
        _pid, status = os.waitpid(watcher.pid, os.WUNTRACED)
        self.assertTrue(os.WIFSTOPPED(status))
        self.assertTrue(self.wait(self._lapsed, 40), "the first deadline never passed")
        first_look = looked()
        self.beat_in_process(conn, FakeWire())
        [(first, *_rest)] = self.pages("observer_silent")
        paging.acknowledge_page(conn, tenant_id=self.tenant, page_id=first, actor_ref=ONCALL)
        watcher.send_signal(signal.SIGCONT)
        self.assertTrue(self.wait(lambda: looked() > first_look and not self._lapsed(), 40),
                        "the observer never came back")
        self.beat_in_process(conn, FakeWire())
        self.assertEqual(len(self.pages("observer_silent")), 1, "a page while the observer was looking")
        watcher.send_signal(signal.SIGKILL)
        watcher.wait(timeout=10)
        self.assertTrue(self.wait(self._lapsed, 40), "the second deadline never passed")
        wire = FakeWire()
        self.beat_in_process(conn, wire)
        standing = [p for p in self.pages("observer_silent") if p[2] is None]
        self.assertEqual(len(standing), 1, "the observer died again after its first silence was "
                         f"acknowledged, and nobody was paged: {self.pages('observer_silent')}")
        self.beat_in_process(conn, FakeWire())
        self.assertEqual(len(self.pages("observer_silent")), 2, "one silence was paged more than once")

    def test_B3_a_refused_mark_does_not_stop_the_page_for_a_stopped_worker(self):
        """One lock stops the beat and silences its alarm. Issue 1014, true of main: a
        worker that waits inside its emergency-handoff fence holds spine.tenants
        against writers (`handoff._start`, the product's code), and the beat's own
        stamp waits behind it. The observer reads the stop, writes its mark first, is
        refused by the same lock, and skips the page on every look. The page's own
        writes are not refused by that lock, as the direct call shows."""
        from packages.spine import worker
        from packages.spine.triage import handoff
        self.campus(tenant_id(0x72))
        self.config["policy"]["statement_timeout_seconds"] = 1  # each look waits this long for the held lock
        self.save_config()
        self.observer("init")
        self.worker_once()
        self.stopped_long_ago()
        frozen = psycopg.connect(db_util.DSN)
        self.addCleanup(frozen.close)
        frozen.execute("SELECT set_config('app.tenant_id', %s, false)", (self.tenant,))
        frozen.commit()
        handoff._start(frozen.cursor(), self.tenant)
        beat = self.session()
        beat.execute("SET lock_timeout = '200ms'")
        with self.assertRaises(psycopg.errors.LockNotAvailable):
            worker._mark_beat(beat, tenant_id=self.tenant)  # this lock is why beats stop
        self.look(6)
        self.assertTrue([a for a in self.alarms() if a["reason"]], "the observer never read the stop")
        by_observer = self.pages()
        direct = paging.page_stopped_beat(
            self.session(), tenant_id=self.tenant, episode_id="00000000-0000-4000-8000-0000a1a0f072",
            reason="no_completed_beat_recorded", opened_at="2026-11-04T00:00:00+00:00")
        self.assertEqual(direct, {"stopped_beat_pages": 1}, "the same lock refuses the page itself")
        self.assertEqual(len(by_observer), 1, "a real stop paged nobody: "
                         f"{[(a['mark'], a['page'], a['failure']) for a in self.alarms()][-3:]}")

    def test_B4_a_later_stop_is_sealed_with_its_own_start(self):
        """Stop one is paged. While no observer runs, the worker beats again and stops
        again. The observer pages stop two under its own id, and the sealed page.sent
        carries stop one's time: earlier than a beat the worker really completed."""
        self.campus(tenant_id(0x73))
        self.config["policy"]["stale_seconds"] = 0.5  # no observer runs while the worker beats
        self.save_config()
        self.observer("init")
        self.worker_once()
        self.look()
        self.assertEqual(len(self.pages()), 1, "stop one was never paged")
        self.worker_once()
        beat_between = self.last_beat()
        [first] = self.staged("page.sent")
        self.assertLess(datetime.fromisoformat(first["episode_opened_at"]), beat_between,
                        "stop one is not older than the beat, so its time in stop two's seal would not show")
        self.assertTrue(self.wait(lambda: self.rows(
            "SELECT clock_timestamp() - last_beat_at > make_interval(secs => %s) FROM spine.tenants "
            "WHERE tenant_id = %s", self.config["policy"]["stale_seconds"], self.tenant)[0][0], 40))
        self.look()
        self.assertEqual(len(self.pages()), 2, "stop two was never paged")
        second = self.pages()[1][0]
        [sealed] = [p for p in self.staged("page.sent") if p["page_id"] == second]
        self.assertGreater(datetime.fromisoformat(sealed["episode_opened_at"]), beat_between,
                           "the sealed record says this stop began before a beat that completed")

    def test_B5_one_open_request_does_not_stop_the_page_lane(self):
        """The observer's deadline has passed. Another client (a web request) has an
        open transaction that only inserted one row of this campus. The new arm's
        `FOR UPDATE` conflicts with that row's foreign-key lock, so the worker's beat,
        which has no timeout, waits inside the arm: the arms after it and the delivery
        pass do not run. Main's lane takes no lock that this transaction can refuse."""
        self.campus(tenant_id(0x74))
        self._waiting_card()
        self._lapsed_mark()
        request = psycopg.connect(db_util.DSN)
        self.addCleanup(request.close)
        request.execute("SELECT set_config('app.tenant_id', %s, false)", (self.tenant,))
        request.execute("INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged')", (self.tenant,))
        conn, wire, done = self.session(), FakeWire(), {}

        def beat():
            try:
                done["out"] = self.beat_in_process(conn, wire)
            except Exception as exc:  # reported by the assertion below
                done["out"] = repr(exc)
        worker = threading.Thread(target=beat)
        worker.start()
        pid, holder = conn.info.backend_pid, request.info.backend_pid
        blocked = self.wait(lambda: not worker.is_alive() or self.conn.execute(
            "SELECT %s = ANY(pg_blocking_pids(%s))", (holder, pid)).fetchone()[0], 60)
        stuck = worker.is_alive()
        pages_then, sent_then = len(self.pages("escalation_task")), len(wire.sent)
        request.rollback()
        worker.join(timeout=60)
        self.assertFalse(worker.is_alive(), "the beat did not end after the request did")
        self.assertTrue(blocked, "the beat neither ended nor waited on the open request")
        self.assertFalse(stuck, "the worker's beat waited on another client's open request, with "
                         f"{pages_then} of 1 waiting cards paged and {sent_then} pages sent")
        self.assertEqual(len(self.pages("escalation_task")), 1, done)

    def test_O1_a_worker_that_stays_stopped_after_its_mark_is_reset_is_paged(self):
        """The observer reads a beat. The beat mark is then reset to NULL (nothing in the
        product does this; a restore could) and the worker never beats again. As on
        main, `evaluate` gives no reason for a NULL mark once a beat has been read, so
        no grace ever ends and the stop pages nobody.
        """
        self.campus(tenant_id(0x75))
        self.config["policy"]["startup_grace_seconds"] = 0.5
        self.save_config()
        self.observer("init")
        self.worker_once()
        self.observer("run", "--once")  # one look reads the beat and can open no stop
        self.assertTrue(self.exported()["observations"][-1]["timing"]["ever_recorded"], "no beat was read")
        self.conn.execute("UPDATE spine.tenants SET last_beat_at = NULL WHERE tenant_id = %s", (self.tenant,))
        self.look(10)
        self.assertEqual([o["sample"]["mark"] for o in self.exported()["observations"][1:]], [None] * 10,
                         "the observer never read the reset mark")
        self.assertEqual(len(self.pages()), 1, "a stopped worker whose mark was reset pages nobody")


if __name__ == "__main__":
    unittest.main()
