"""More of the stopped-beat alarm's witnesses; the failure modes they witness are enumerated
in test_stopped_beat_alarm."""

import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.stopped_beat_alarm_fixture import (  # noqa: E402
    AFTER_HOURS, EP, FakeWire, SEAT, StoppedBeatAlarmFixture, tenant_id)


class StoppedBeatAlarm(StoppedBeatAlarmFixture, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.open_conn()

    def test_W_change_control_no_change_one_page_per_stop_never_more(self):
        self._stops_across_a_change(0x44, None, False)

    def test_W_freeze_campus_holds_the_alarm_by_name_with_no_wire_call(self):
        """F2. The campus switch thrown: the page row and its page.sent
        exist; zero attempt rows, zero page frames; the journal names the
        hold; the console says held by the send freeze."""
        self._frozen_leg(2, "campus")

    def test_W_freeze_lift_the_observers_next_pass_sends_it_once_beat_still_stopped(self):
        """F2. After the lift, the next pass sends the held page once, try 1,
        while the beat is still stopped."""
        self._lift_resumes_delivery(4, "campus")

    def test_W_platform_freeze_lift_sends_the_pending_alarm_once(self):
        self._lift_resumes_delivery(19, "platform")

    def _lift_resumes_delivery(self, campus, scope):
        from packages.spine.notify.freeze import set_freeze
        conn, stamp = self._frozen_leg(campus, scope)
        set_freeze(conn, actor_ref=SEAT, reason="alarm witness lifts", frozen=False,
                   tenant_id=self.tenant if scope == "campus" else None)
        watcher = self.watch(6)
        self.wait(lambda: [a for a in self.attempts() if a[2] == "accepted"], 20)
        self.finish(watcher)
        [(page_id, *_)] = self.pages()
        self.assertEqual([(a[0], a[1], a[2]) for a in self.attempts()], [(page_id, 1, "accepted")])
        self.assertEqual(len(self.frames()), 1)
        self.assertEqual(self.last_beat(), stamp, "the beat moved: the lift witness needs it stopped")
        self.assertEqual(self.alarm_read()["delivery"], "handed_to_wire")

    def test_W_freeze_platform_holds_the_alarm_by_name_with_no_wire_call(self):
        """F2, the platform switch."""
        self._frozen_leg(3, "platform")

    def test_W_alarm_uses_existing_backup_and_manual_phases(self):
        from packages.spine import page_delivery, paging

        self.campus(tenant_id(20))
        conn = self.session()
        backup_endpoint = "+12025550172"
        self.seed_operator(self.tenant, "alarm-backup")
        conn.execute("INSERT INTO spine.oncall_roster (tenant_id, revision, slot, seat_ref, "
                     "endpoint, set_by) VALUES (%s, 1, 'backup', 'alarm-backup', %s, 'fixture')",
                     (self.tenant, backup_endpoint))
        self.assertEqual(paging.page_stopped_beat(
            conn, tenant_id=self.tenant, episode_id="00000000-0000-4000-8000-0000a1a00f20",
            reason="no_completed_beat_recorded", opened_at="2026-11-04T00:00:00+00:00"),
            {"stopped_beat_pages": 1})
        [(page_id, *_)] = self.pages()
        wire = FakeWire()
        primary = page_delivery.beat(conn, tenant_id=self.tenant, wire=wire)
        self.assertEqual(primary["accepted"], 1)
        self.assertEqual([endpoint for endpoint, *_ in wire.sent], [EP])

        # The worker's existing stale seal drives the backup phase.
        conn.execute("UPDATE spine.pages SET ack_deadline = now() - interval '1 minute' "
                     "WHERE tenant_id = %s AND page_id = %s", (self.tenant, page_id))
        sweep = paging.sweep_pages(conn, tenant_id=self.tenant, window_at=AFTER_HOURS)
        self.assertEqual(sweep["stale_pages"], 1)
        backup = page_delivery.beat(conn, tenant_id=self.tenant, wire=wire)
        self.assertEqual((backup["escalated"], backup["accepted"]), (1, 1))
        self.assertEqual([endpoint for endpoint, *_ in wire.sent], [EP, backup_endpoint])
        said = self.alarm_read()
        self.assertEqual((said["delivery"], said["seat_ref"], said["acknowledged_at"]),
                         ("handed_to_wire", "alarm-backup", None))

        # Move both clocks together as the fixture owner to keep their CHECK.
        conn.execute("UPDATE spine.page_deliveries "
                     "SET escalated_at = escalated_at - interval '1 day', "
                     "backup_deadline = backup_deadline - interval '1 day' "
                     "WHERE tenant_id = %s AND page_id = %s", (self.tenant, page_id))
        manual = page_delivery.beat(conn, tenant_id=self.tenant, wire=wire)
        self.assertEqual(manual["manual"], 1)
        self.assertEqual(len(wire.sent), 2)
        page_delivery.record_manual_fallback(conn, tenant_id=self.tenant, page_id=page_id,
                                             actor_ref=SEAT, outcome="unreachable")
        self.assertIsNone(self.alarm_read()["acknowledged_at"])

    def test_W_never_beaten_a_campus_whose_first_beat_never_comes_is_paged(self):
        """F1/F7, the third stopped-beat reason: an enabled expectation whose
        first completion never arrives pages once its startup grace ends."""
        self.campus(tenant_id(14))
        self.observer("init")
        self.receiver(seconds=25)
        watcher = self.watch(8)
        self.wait(lambda: self.pages(), 20)
        self.finish(watcher)
        self.assertEqual(len(self.pages()), 1, "a campus that never beat was not paged")
        [sent] = [p for p in self.staged("page.sent") if p["subject_kind"] == "stopped_beat"]
        self.assertEqual(sent["reason"], "no_first_completion_observed")
        self.assertIsNone(self.last_beat())

    def test_W_resume_race_a_worker_beating_mid_send_sends_nothing_twice(self):
        """F9. The worker resumes while the observer's pass is between intent
        and result: the worker's own delivery organ finds the attempt held
        by the lease and sends nothing; the observer settles it; one send,
        no orphan."""
        self.campus(tenant_id(9))
        self.config["policy"].update(io_timeout_seconds=3.0)
        self.save_config()
        self.observer("init")
        self.worker_once()
        self.spawn("packages.spine.tests.beat_watch_receiver", "serve", "--state",
                   self.directory / "receiver.sqlite", "--socket", self.directory / "r.sock",
                   "--receiver-id", "fictional-receiver4650", "--budget", 30, "--page-delay", 2.0)
        watcher = self.watch(12)
        inflight = self.wait(lambda: [a for a in self.attempts() if a[2] == "submitting"], 20)
        self.assertEqual(len(inflight), 1, "the observer's pass never had a send in flight")
        wire = FakeWire()
        out = self.beat_in_process(self.session(), wire)
        self.assertEqual(wire.sent, [], f"the resumed worker sent the page again: {out['page_delivery']}")
        self.wait(lambda: self.attempts()[0][2] != "submitting", 10)
        self.finish(watcher)
        # The beat that resumed may end again inside the budget and page anew:
        # the claim is one send per page, each settled, none orphaned.
        attempts, pages = self.attempts(), self.pages()
        self.assertEqual(sorted(a[0] for a in attempts), sorted(p[0] for p in pages))
        self.assertEqual({(a[1], a[2]) for a in attempts}, {(1, "accepted")})
        self.assertEqual(len(self.frames()), len(pages))

    def test_W_role_the_real_observer_as_the_worker_role_with_rls_binding(self):
        """F12 (D14). The real observer CLI on a login role holding only
        spine_app's privileges: the mark, the page and the pass end to end, no
        new grant, and it can touch no second campus's row."""
        self.campus(tenant_id(17))
        other = self.tenant
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.pages (tenant_id, subject_kind, subject_id, contact_ref, channel, "
                        "ack_deadline) VALUES (%s, 'escalation_task', gen_random_uuid(), 'x', 'seam', now())", (other,))
        self.campus(tenant_id(18))
        # One send is asserted below. The fixture's 0.4 s for the receiver's answer is shorter than a slow runner
        # takes to give it; the send is then rightly `unknown` and made again. This test is about the role.
        self.config["policy"].update(io_timeout_seconds=3.0)
        self.save_config()
        dsn = self._login_role("alarm_worker_role", "GRANT spine_app TO {name}")
        self.observer("init")
        self.worker_once()
        self.env["BEAT_WATCH_DSN"] = dsn
        receiver = self.receiver(seconds=25)
        watcher = self.watch(8)
        self.wait(lambda: self.attempts() and self.attempts()[0][2] == "accepted", 20)
        self.finish(watcher)
        self.assertEqual(len(self.pages()), 1, "no page as the worker's role")
        artifact = self.exported()
        self.assertEqual([a["failure"] for a in artifact["alarms"] if a["failure"]], [])
        self.assertEqual({a["mark"] for a in artifact["alarms"]}, {"stamped"})
        self.assertEqual(self.rows("SELECT rolsuper, rolbypassrls FROM pg_roles WHERE rolname = %s", "alarm_worker_role")[0][0],
                         False)
        self.assertEqual([(a[1], a[2]) for a in self.attempts()], [(1, "accepted")])
        self.assertEqual(len(self.frames()), 1)
        self.close_children()
        self.assertEqual(receiver.returncode, 0)
        # RLS binds this role: the second campus is not there to read or write.
        with psycopg.connect(dsn, autocommit=True) as app:
            app.execute("SELECT set_config('app.tenant_id', %s, false)", (self.tenant,))
            self.assertEqual(app.execute("SELECT count(*) FROM spine.pages WHERE tenant_id = %s", (other,)).fetchone()[0],
                             0, "the worker's role read a second campus's page")
            moved = app.execute("UPDATE spine.tenants SET observer_looked_at = now() WHERE tenant_id = %s", (other,))
            self.assertEqual(moved.rowcount, 0, "the worker's role moved a second campus's mark")
            with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                app.execute("INSERT INTO spine.pages (tenant_id, subject_kind, subject_id, contact_ref, channel, "
                            "ack_deadline) VALUES (%s, 'stopped_beat', gen_random_uuid(), 'x', 'seam', now())", (other,))

    def test_W_unconfigured_no_roster_no_contact_and_observation_only(self):
        """F10. No roster: the row is written, delivery says unconfigured
        oncall_roster, the console says no seat. No on-call contact: no row,
        the reason journaled. Observation-only: no row, no pass, no mark."""
        self.campus(tenant_id(10), contact=True, roster=False)
        self.observer("init")
        self.worker_once()
        watcher = self.watch(6)
        said = self.wait(lambda: [a for a in self.exported().get("alarms", [])
                                  if a.get("delivery") == {"unconfigured": "oncall_roster"}], 20)
        self.finish(watcher)
        self.assertEqual(len(self.pages()), 1, "no page row without a roster")
        self.assertTrue(said)
        self.assertEqual(self.alarm_read()["delivery"], "no_seat_set")
        self.campus(tenant_id(11), contact=False, roster=False)
        self.use(self.tenant, leg="nocontact")
        self.observer("init")
        self.worker_once()
        watcher = self.watch(6)
        said = self.wait(lambda: [a for a in self.exported().get("alarms", [])
                                  if a["page"] == "unconfigured: oncall_contact"], 20)
        self.finish(watcher)
        self.assertTrue(said)
        self.assertEqual(self.pages(), [])
        self.campus(tenant_id(12))
        self.use(self.tenant, mode="observation_only", leg="observe")
        self.observer("init")
        self.worker_once()
        self.observer("run", "--run-budget", 4)
        artifact = self.exported()
        self.assertEqual(artifact.get("alarms", []), [])
        self.assertEqual(self.pages(), [])
        self.assertEqual(self.rows("SELECT observer_looked_at FROM spine.tenants WHERE tenant_id = %s"), [(None,)])
        self.assertIsNone(self.alarm_read()["page_id"], "the console raised an alarm the observer never wrote")
        # No seam: a row no pass has reached. The word covers it, and says so;
        # the observer always holds its seam, so a pass by a seamless caller
        # names it in that caller's report and writes nothing.
        from packages.spine import page_delivery, paging
        self.campus(tenant_id(16))
        conn = self.session()
        paging.page_stopped_beat(conn, tenant_id=self.tenant, episode_id="00000000-0000-4000-8000-0000a1a00f16",
                                 reason="no_completed_beat_recorded", opened_at="2026-11-04T00:00:00+00:00")
        self.assertEqual(page_delivery.beat(conn, tenant_id=self.tenant, wire=None),
                         {"unconfigured": "adapter (the SMS seam)"})
        self.assertEqual(self.alarm_read()["delivery"], "not_yet_delivered")



if __name__ == "__main__":
    unittest.main()
