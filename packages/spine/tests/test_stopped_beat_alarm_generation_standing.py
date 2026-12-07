"""More of the stopped-beat alarm's witnesses; the failure modes they witness are enumerated
in test_stopped_beat_alarm."""

import json
import pathlib
import signal
import subprocess
import sys
import time
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.stopped_beat_alarm_fixture import (  # noqa: E402
    FakeWire, SEAT, StoppedBeatAlarmFixture, tenant_id)


class StoppedBeatAlarm(StoppedBeatAlarmFixture, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.open_conn()

    def test_W_change_generation_a_later_stop_pages_with_stop_1_standing(self):
        self._stops_across_a_change(0x40, "generation", False)

    def test_W_flap_each_stop_is_its_own_page_and_repeats_add_none(self):
        """F7. Stop: page 1; resume: recovered, no page, no ack; stop again:
        page 2. Exactly two stopped_beat rows and two sends; repeated
        observations of one stop add none."""
        self.campus(tenant_id(8))
        self.observer("init")
        self.worker_once()
        self.receiver(seconds=40)
        watcher = self.watch(18)
        self.wait(lambda: len(self.frames()) >= 1, 15)
        self.assertEqual(len(self.pages()), 1, "the first stop wrote no page")
        self.worker_once()
        self.wait(lambda: any(e["state"] != "open" for e in self.exported()["episodes"]), 10)
        self.wait(lambda: len(self.frames()) >= 2, 15)
        self.finish(watcher)
        artifact = self.exported()
        pages = self.pages()
        self.assertEqual(len(pages), 2, pages)
        self.assertEqual([p[1] for p in pages], [e["episode_id"] for e in artifact["episodes"][:2]])
        self.assertEqual([p[2] for p in pages], [None, None], "recovery acknowledged a page")
        self.assertEqual(len([a for a in self.attempts() if a[2] == "accepted"]), 2)
        self.assertEqual(len(self.frames()), 2)
        written = [a for a in artifact.get("alarms", []) if a["page"] == "written"]
        self.assertEqual(len(written), 2)
        self.assertGreaterEqual(len([a for a in artifact.get("alarms", []) if a["page"] == "exists"]), 1)
        # A restart inside the second stop walks the reason away and back
        # (reacquiring, then stale again): the same episode, no new page.
        before = len(self.exported()["episodes"][-1]["reason_history"])
        self.observer("run", "--run-budget", 4)
        artifact = self.exported()
        self.assertGreater(len(artifact["episodes"][-1]["reason_history"]), before)
        self.assertEqual(artifact["episodes"][-1]["state"], "open")
        self.assertEqual(artifact["alarms"][-1]["page"], "exists")
        self.assertEqual(len(self.pages()), 2)
        self.assertEqual(len(self.frames()), 2)
        # D18: page 2 answered must not hide page 1 still standing.
        from packages.spine import paging
        paging.acknowledge_page(self.session(), tenant_id=self.tenant, page_id=pages[1][0], actor_ref=SEAT)
        said = self.alarm_read()
        self.assertEqual((said["page_id"], said["acknowledged_by"]), (pages[0][0], None),
                         "an answered page hid a page still standing")

    def test_W_lane_breaks_a_raising_writer_and_an_unimportable_lane_leave_the_watching_running(self):
        """F14 (D16). The ack policy missing makes the page writer raise (D4's
        contract): observations and the receiver's messages run on, the failure
        is journaled by type, no page is claimed, and the run ends exit 0. A
        lane that cannot even be imported does the same. Restored, the next
        observation writes the page."""
        self.campus(tenant_id(20))
        saved = [r[0] for r in self.rows("SELECT to_jsonb(p) FROM spine.send_policy p WHERE policy_key = %s",
                                         "oncall_page_ack")]
        self.assertTrue(saved)

        def restore():
            for row in saved:
                self.conn.execute("INSERT INTO spine.send_policy SELECT * FROM jsonb_populate_record("
                                  "NULL::spine.send_policy, %s) ON CONFLICT DO NOTHING", (json.dumps(row),))
        self.addCleanup(restore)
        self.conn.execute("DELETE FROM spine.send_policy WHERE policy_key = 'oncall_page_ack'")
        self.observer("init")
        self.worker_once()
        self.receiver(seconds=45)
        watcher = self.watch(6)
        self.wait(lambda: [a for a in self.alarms() if a["reason"]], 20)
        self.finish(watcher)
        artifact = self.exported()
        broken = [a for a in artifact.get("alarms", []) if a["reason"]]
        self.assertTrue(broken, "the raising writer was never journaled")
        self.assertEqual({(a["failure"], a["mark"], a["page"]) for a in broken}, {("LookupError", "stamped", "failed")})
        self.assertEqual(self.pages(), [])
        self.assertEqual([m["status"] for m in artifact["messages"]], ["accepted"])
        self.assertGreater(len(artifact["observations"]), len(broken))
        restore()
        # The lane cannot import at all: the observer's own process, with the
        # module made unimportable before the entry point runs.
        program = ("import sys; sys.modules['packages.spine.page_delivery'] = None; "
                   "from packages.spine.operations import beat_watch; "
                   f"sys.exit(beat_watch.main(['run', '--config', {str(self.config_path)!r}, '--samples', '3']))")
        p = subprocess.run([sys.executable, "-c", program], cwd=pathlib.Path(__file__).resolve().parents[3], env=self.env,
                           capture_output=True, text=True, timeout=45)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(self.exported()["alarms"][-1]["failure"], "ModuleNotFoundError")
        self.assertEqual(self.pages(), [])
        watcher = self.watch(6)
        self.wait(lambda: self.attempts(), 20)
        self.finish(watcher)
        self.assertEqual(len(self.pages()), 1, "the page was not written once the lane worked")

    def test_W_run_ends_sigterm_lapses_a_clean_end_clears_and_a_never_run_pages_nothing(self):
        """F16 (D20). SIGTERM ends the process with no clearing, so its deadline
        lapses and a beat pages it, like a kill. A run that ends on its own
        clears its deadline, so no one is paged: the named limit. A campus no
        observer has looked at has no mark and pages nothing."""
        self.campus(tenant_id(15))
        self.config["policy"]["stale_seconds"] = 20.0
        self.save_config()
        conn = self.session()
        self.beat_in_process(conn, FakeWire())
        out = self.beat_in_process(conn, FakeWire())
        self.assertNotIn("observer_silent_pages", out["page"], "a campus no observer watched was paged")
        self.observer("init")
        watcher = self.watch(30)
        self.wait(lambda: len(self.exported()["observations"]) >= 2, 15)
        watcher.send_signal(signal.SIGTERM)
        watcher.wait(timeout=10)
        p = self.config["policy"]
        time.sleep(p["stale_seconds"] + p["poll_seconds"] + p["connect_timeout_seconds"]
                   + p["statement_timeout_seconds"] + p["io_timeout_seconds"] + 0.5)
        out = self.beat_in_process(conn, FakeWire())
        self.assertEqual(out["page"].get("observer_silent_pages"), 1, f"SIGTERM cleared the deadline: {out}")
        run_id = self.exported()["runs"][-1]["run_id"]
        self.assertEqual(self.pages("observer_silent")[0][1], run_id)
        self.assertNotIn(run_id, [e["data"]["run_id"] for e in self.exported()["events"] if e["kind"] == "run_end"])
        self.observer("run", "--samples", 2)
        self.assertEqual(self.rows("SELECT observer_look_again_by FROM spine.tenants WHERE tenant_id = %s"), [(None,)],
                         "a run that ended on its own left a deadline behind")
        self.assertNotIn("observer_silent_pages", self.beat_in_process(conn, FakeWire())["page"],
                         "a clean end was paged as silent")

    def test_W_stale_waits_the_pages_own_clock_waits_for_a_beat_too(self):
        """F16 (D20). A passed ack deadline, the beat stopped: the observer's
        pass writes no page.stale_escalated, because the stale arm is an organ
        of `beat`. The first beat after seals it. The limit, witnessed."""
        self.campus(tenant_id(22))
        self.observer("init")
        self.worker_once()
        self.receiver(seconds=35)
        watcher = self.watch(6)
        self.wait(lambda: self.pages(), 20)
        self.finish(watcher)
        self.assertEqual(len(self.pages()), 1, "the stop wrote no page")
        [(page_id, *_)] = self.pages()
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.pages SET ack_deadline = now() - interval '1 minute' "
                        "WHERE tenant_id = %s AND page_id = %s", (self.tenant, page_id))
        watcher = self.watch(5)
        self.wait(lambda: len([a for a in self.alarms() if a["page"] == "exists"]) >= 2, 20)
        self.finish(watcher)
        self.assertEqual(self.staged("page.stale_escalated"), [], "a stale seal with no beat: the limit moved")
        self.assertEqual(self.rows("SELECT stale_sealed_at FROM spine.pages WHERE tenant_id = %s"), [(None,)])
        out = self.beat_in_process(self.session(), FakeWire())
        self.assertEqual(out["page"]["stale_pages"], 1, out)
        self.assertEqual([p["page_id"] for p in self.staged("page.stale_escalated")], [page_id])

    def test_W_write_refused_a_read_only_role_keeps_watching_and_claims_nothing(self):
        """F13 (D15). A role that can read and cannot write: observations, the
        episode and the receiver's messages carry on; the journal names the
        failure; no page or mark is claimed; given a writing role and the beat
        still stopped, the page is written then."""
        self.campus(tenant_id(19))
        dsn = self._login_role("alarm_reader_role", "GRANT USAGE ON SCHEMA spine TO {name}",
                               "GRANT SELECT ON ALL TABLES IN SCHEMA spine TO {name}",
                               "GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA spine TO {name}")
        self.observer("init")
        self.worker_once()
        stamp = self.last_beat()
        self.env["BEAT_WATCH_DSN"] = dsn
        self.receiver(seconds=35)
        watcher = self.watch(6)
        self.wait(lambda: [a for a in self.alarms() if a["reason"]], 20)
        self.finish(watcher)
        artifact = self.exported()
        refused = [a for a in artifact.get("alarms", []) if a["reason"]]
        self.assertTrue(refused, "the refused write was never journaled")
        self.assertEqual({(a["failure"], a["mark"], a["page"]) for a in refused},
                         {("InsufficientPrivilege", "failed", "failed")})
        self.assertEqual(self.pages(), [], "a page row from a role that cannot write")
        self.assertEqual(self.rows("SELECT observer_looked_at FROM spine.tenants WHERE tenant_id = %s"), [(None,)])
        self.assertEqual(artifact["episodes"][0]["state"], "open")
        self.assertGreater(len(artifact["observations"]), len(refused) - 1)
        self.assertEqual([m["status"] for m in artifact["messages"]], ["accepted"],
                         "the fictional receiver's message stopped with the write")
        self.env["BEAT_WATCH_DSN"] = db_util.DSN
        watcher = self.watch(6)
        self.wait(lambda: self.attempts(), 20)
        self.finish(watcher)
        self.assertEqual(len(self.pages()), 1, "the page was not written once the role could write")
        self.assertEqual(self.pages()[0][1], artifact["episodes"][0]["episode_id"])
        self.assertEqual(self.last_beat(), stamp)



if __name__ == "__main__":
    unittest.main()
