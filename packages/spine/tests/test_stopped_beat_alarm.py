"""THE STOPPED-BEAT ALARM — when beats stop, the independent observer
(`operations/beat_watch.py`), in its own process, pages the campus's on-call
seat through the page lane and delivers that page by its own pass; the
console says when it was raised, how far it got and who answered it.

THE FAILURE MODES, ENUMERATED BEFORE THE CODE (the testing doctrine):
  F1  the road: a page written while the worker is stopped waits for a beat
      that never comes, because delivery is an organ of `beat` (W-road,
      W-e2e).
  F2  the freeze: the alarm reaches the wire while a send freeze stands, or
      a held page is lost after the lift (W-freeze-campus, -platform, -lift).
  F3  the export: the alarm's card-free seals change a campus's export
      verdict in a way nobody states (W-export, measured).
  F4  the observer dies and nothing notices (W-observer-dies).
  F5  the database unreachable: the observer claims a page it could not
      write, or never writes it once the database returns, or the page names
      another episode than the one the observer's last read decides
      (W-db-down, W-db-down-fresh-mark, W-db-down-read-first).
  F6  a beat that completes with failed organs is read as a stopped beat, or
      the console upgrades completion to health (W-organs-fail).
  F7  flapping: one page per observation, or one page for two stops
      (W-flap).
  F8  recovery acknowledges the page or keeps delivering (W-recovery).
  F9  a worker that resumes mid-send sends the page twice or orphans the
      attempt (W-resume-race).
  F10 unconfigured: a page with no contact, a silent missing roster, or an
      observation-only observer that writes (W-unconfigured).
  F11 the schema refuses the new subjects (W-schema).
  F12 the witnesses run as a superuser, so RLS and the grants are never tested
      (W-role).
  F13 the read succeeds and the write is refused, and the observer claims a
      page or stops watching (W-write-refused).
  F14 a broken lane stops the watching (W-lane-breaks).
  F15 the real worker CLI behaves unlike the in-process beat with a seam
      (W-cli-silent).
  F16 the page's other clock, and the clean end of a run, are assumed rather
      than measured (W-stale-waits, W-run-ends).
  F17 the words say the observer's pass delivers every due page of the campus,
      and only the alarm's own page is ever driven through it: a second kind
      of page goes unsent, goes twice, or is still sent after recovery
      (W-other-due).
  F18 a configuration change while a paged stop's episode stays open: a later
      stop folds into that episode and pages no one, or a restart inside one
      stop pages it again (W-change).

Every observer leg runs the real CLI in its own process, against a real
worker process or a real beat, a real database and the fictional receiver.
Fictional data only: `+1555…01xx` endpoints, fictional seat handles.
"""

from datetime import datetime
import json
import os
import pathlib
import signal
import subprocess
import sys
import time
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import paging  # noqa: E402
from packages.spine.console.posture import read_beat_alarm  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.stopped_beat_alarm_fixture import (  # noqa: E402
    DB_DOWN_STATUS, EP, FakeWire, ONCALL, STOPPED_OVER_A_MARK, StoppedBeatAlarmEndToEndFixture,
    StoppedBeatAlarmFixture, UNAVAILABLE_LOCAL_DSN, WIRE, WORKER, tenant_id)


_PROC_STATUS_KEYS = frozenset({
    "State",
    "Threads",
    "SigQ",
    "SigPnd",
    "ShdPnd",
    "SigBlk",
    "SigIgn",
    "SigCgt",
    "voluntary_ctxt_switches",
    "nonvoluntary_ctxt_switches",
})


def _diagnose_hung_worker(proc, conn, *, timeout_seconds, proc_root=pathlib.Path("/proc")):
    """Collect kernel signal/wait state, pg_stat_activity, and bounded stdio
    tails for a hung fictional-test worker subprocess, then SIGKILL and reap it.
    Only invoked after wait(timeout=...) raises TimeoutExpired."""
    pid = getattr(proc, "pid", None)
    status_lines = []
    wchan_text = "unavailable"
    if type(pid) is int and pid > 0:
        pdir = pathlib.Path(proc_root) / str(pid)
        try:
            with open(pdir / "status", "r", encoding="utf-8", errors="replace") as f:
                raw_status = f.read(16384)
            for line in raw_status.splitlines():
                key = line.split(":", 1)[0].strip()
                if key in _PROC_STATUS_KEYS:
                    status_lines.append(line.strip())
        except OSError:
            pass
        try:
            with open(pdir / "wchan", "r", encoding="utf-8", errors="replace") as f:
                raw_wchan = f.read(256).strip()
            wchan_text = raw_wchan.replace("\r", " ").replace("\n", " ") or "empty"
        except OSError:
            pass

    pg_lines = []
    if conn is None:
        pg_lines.append("unavailable (no connection)")
    else:
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT pid, state, wait_event_type, wait_event, "
                    "age(clock_timestamp(), state_change)::text, left(query, 160) "
                    "FROM pg_stat_activity "
                    "WHERE datname = current_database() "
                    "ORDER BY pid LIMIT 32"
                )
                rows = cur.fetchall()
            if not rows:
                pg_lines.append("none")
            else:
                for row in rows:
                    r_pid, r_state, r_wet, r_we, r_age, r_query = row
                    q_clean = str(r_query if r_query is not None else "").replace("\r", " ").replace("\n", " ")[:160]
                    pg_lines.append(f"pid={r_pid} state={r_state} wait={r_wet}/{r_we} age={r_age} query={q_clean}")
        except Exception as exc:  # noqa: BLE001 — never mask the worker timeout
            pg_lines.append(f"unavailable ({type(exc).__name__})")

    try:
        if proc.poll() is None:
            proc.send_signal(signal.SIGKILL)
    except ProcessLookupError:
        pass

    def _tail_text(value):
        if value is None:
            return ""
        if isinstance(value, bytes):
            text = value[-2000:].decode("utf-8", errors="replace")
        else:
            text = str(value)[-2000:]
        return text.replace("\r\n", "\n").replace("\r", "\\r").replace("\x00", "\\x00")

    try:
        out, err = proc.communicate(timeout=5)
        out_tail = _tail_text(out)
        err_tail = _tail_text(err)
    except subprocess.TimeoutExpired:
        out_tail = "<communicate timed out after 5s>"
        err_tail = "<communicate timed out after 5s>"
    except (OSError, ValueError) as exc:
        out_tail = f"<communicate failed: {type(exc).__name__}>"
        err_tail = ""

    status_block = "\n  ".join(status_lines) if status_lines else "unavailable"
    pg_block = "\n  ".join(pg_lines)
    return (
        f"timeout_seconds={timeout_seconds} pid={pid} returncode_after_kill={proc.poll()}\n"
        f"proc_status:\n  {status_block}\n"
        f"proc_wchan: {wchan_text}\n"
        f"pg_stat_activity:\n  {pg_block}\n"
        f"stdout_tail (last 2000 chars, len={len(out_tail)}):\n{out_tail}\n"
        f"stderr_tail (last 2000 chars, len={len(err_tail)}):\n{err_tail}"
    )


class StoppedBeatAlarm(StoppedBeatAlarmFixture, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.open_conn()

    def test_W_db_down_no_page_is_claimed_and_it_is_written_when_the_database_returns(self):
        """F5, W-db-down. The observer has never read, and the mark is already
        past the stale bound when the database returns, by the database's own
        clock, so the outage episode cannot end at any speed. Against an
        unreachable database the observer writes no page and claims none; the
        console's health route refuses fail-closed with 503 while operator
        shield authorization cannot be verified (Ruling 140); when the database
        returns with the beat still stopped, the page is written then, for the
        same episode."""
        self.campus(tenant_id(6))
        self.observer("init")
        self.worker_once()
        stamp = self.last_beat()
        self.env["BEAT_WATCH_DSN"] = UNAVAILABLE_LOCAL_DSN
        self.observer("run", "--samples", 3)
        down = self.exported()
        self.assertEqual(down["episodes"][0]["reason"], "source_observation_unavailable")
        self.assertEqual(down.get("alarms", []), [], "the observer journaled a page it could not write")
        self.assertEqual(self.pages(), [])
        status, health = self.console_get("/api/console/health", dsn=UNAVAILABLE_LOCAL_DSN)
        self.assertEqual(status, 503, health)
        self.assertNotIn("db_reachable", health, health)
        stale = self.config["policy"]["stale_seconds"]
        self.assertTrue(self.wait(lambda: self.rows(
            "SELECT now() - last_beat_at > make_interval(secs => %s) FROM spine.tenants WHERE tenant_id = %s",
            stale, self.tenant)[0][0], stale + 30), "the database's clock never carried the mark past the stale bound")
        self.env["BEAT_WATCH_DSN"] = db_util.DSN
        self.receiver(seconds=stale + 25)
        watcher = self.watch(stale + 10)
        self.wait(lambda: self.pages(), stale + 30)
        self.finish(watcher)
        episodes = self.exported()["episodes"]
        self.assertEqual(len(self.pages()), 1, f"the page was not written when the database returned: {episodes}")
        self.assertEqual(self.pages()[0][1], down["episodes"][0]["episode_id"], episodes)
        self.assertEqual(self.last_beat(), stamp)
        self.assertEqual([e["state"] for e in episodes], ["open"], episodes)
        self.assertTrue(STOPPED_OVER_A_MARK & set(episodes[0]["reason_history"]), episodes)

    def test_W_observer_dies_the_next_worker_beat_pages_observer_silent(self):
        """F4. An observer killed mid-run; past its own deadline the next
        worker beat writes one observer_silent page and delivers it in the
        same beat (in process, with a seam: W-cli-silent is the CLI); a
        restarted observer adds no page for the dead run."""
        self.campus(tenant_id(5))
        self.config["policy"]["stale_seconds"] = 20.0  # no stop in this witness, on a slow host too
        self.save_config()
        conn = self.session()
        self.beat_in_process(conn, FakeWire())
        self.observer("init")
        watcher = self.watch(30)
        self.wait(lambda: len(self.exported()["observations"]) >= 2, 15)
        watcher.send_signal(signal.SIGKILL)
        watcher.wait(timeout=10)
        p = self.config["policy"]
        time.sleep(p["stale_seconds"] + p["poll_seconds"] + p["connect_timeout_seconds"]
                   + p["statement_timeout_seconds"] + p["io_timeout_seconds"] + 0.5)
        wire = FakeWire()
        out = self.beat_in_process(conn, wire)
        self.assertEqual(out["page"].get("observer_silent_pages"), 1,
                         f"no observer_silent page from the beat after the observer died: {out}")
        [(page_id, subject, _at, _by)] = self.pages("observer_silent")
        [(run_id, looked)] = self.rows("SELECT observer_run_id::text, observer_looked_at "
                                       "FROM spine.tenants WHERE tenant_id = %s")
        self.assertEqual(subject, run_id)
        self.assertEqual(out["page_delivery"]["accepted"], 1, out)
        self.assertEqual([s[0] for s in wire.sent], [EP])
        self.assertIn(page_id, wire.sent[0][1])
        self.assertEqual([(a[0], a[2]) for a in self.attempts()], [(page_id, "accepted")])
        self.assertEqual(self.pages(), [], "a stopped_beat page was written while the beat lived")
        self.assertEqual(datetime.fromisoformat(self.alarm_read()["observer_looked_at"].replace("Z", "+00:00")), looked)
        self.beat_in_process(conn, FakeWire())
        self.observer("run", "--samples", 3)
        out = self.beat_in_process(conn, FakeWire())
        self.assertNotIn("observer_silent_pages", out["page"])
        self.assertEqual(len(self.pages("observer_silent")), 1, "the dead run was paged twice")
        self.assertGreater(datetime.fromisoformat(self.alarm_read()["observer_looked_at"].replace("Z", "+00:00")), looked)

    def test_W_road_a_stopped_worker_process_is_paged_by_the_observers_own_pass(self):
        """F1. A real worker process beats, is stopped and is confirmed gone;
        the observer, in its own process, writes the stopped_beat page and
        delivers it by its own pass: one send to the roster primary's
        fictional endpoint, try 1, sealed with the fake's declared wire."""
        self.campus(tenant_id(1))
        self.observer("init")
        worker = self.spawn(WORKER, "--interval", 1)
        self.assertTrue(self.wait(lambda: self.last_beat() is not None, 40), "the worker never beat")
        worker.send_signal(signal.SIGTERM)
        try:
            worker.wait(timeout=30)
        except subprocess.TimeoutExpired as exc:
            raise self.failureException(
                "worker did not exit within 30s of SIGTERM\n"
                + _diagnose_hung_worker(worker, self.conn, timeout_seconds=30)
            ) from exc
        self.assertIsNotNone(worker.poll(), "the worker is still alive")
        receiver = self.receiver(seconds=25)
        watcher = self.watch(10)
        self.wait(lambda: self.attempts() and self.attempts()[0][2] == "accepted", 20)
        self.assertEqual(len(self.pages()), 1, "no stopped_beat page row was written while the beat was stopped")
        self.assertIsNotNone(worker.poll(), "a worker process was alive when the page left")
        stamp = self.last_beat()
        [(page_id, subject, acked_at, _by)] = self.pages()
        [(a_page, try_no, state, wire, client_ref)] = self.attempts()
        self.assertEqual((a_page, try_no, state, wire), (page_id, 1, "accepted", WIRE))
        self.finish(watcher)
        artifact = self.exported()
        self.assertEqual(self.last_beat(), stamp, "a beat moved while the page left")
        self.assertEqual(subject, artifact["episodes"][0]["episode_id"])
        self.assertEqual([a["delivery"]["accepted"] for a in artifact["alarms"] if a["page"] == "written"], [1],
                         "the observer's own pass did not settle the send")
        self.assertIsNone(acked_at)
        [sent] = [p for p in self.staged("page.sent") if p["subject_kind"] == "stopped_beat"]
        self.assertEqual((sent["page_id"], sent["_actor"], sent["scope"]),
                         (page_id, {"type": "system_job", "ref": "beat_watch.observer"}, "system"))
        [seal] = self.staged("page.delivery_attempted")
        self.assertEqual({k: seal[k] for k in ("page_id", "slot", "seat_ref", "wire", "outcome", "try_no", "scope")},
                         dict(page_id=page_id, slot="primary", seat_ref=ONCALL, wire=WIRE,
                              outcome="accepted", try_no=1, scope="system"))
        [frame] = self.frames()
        self.assertEqual((frame["payload"]["endpoint"], frame["message_id"]), (EP, client_ref))
        self.assertIn(page_id, frame["payload"]["body"])
        self.assertIsNone(self.rows("SELECT observer_look_again_by FROM spine.tenants WHERE tenant_id = %s")[0][0],
                          "a run that ended on its own left a deadline behind")
        self.close_children()
        self.assertEqual(receiver.returncode, 0)
        self.save_evidence("alarm-road", observer=artifact, receiver=self.receiver_read())

    def test_W_schema_admits_the_two_subjects_and_the_mark(self):
        """F11. 0163: both new subjects admitted, a kind outside the list
        refused, the mark columns present."""
        self.campus(tenant_id(13))
        with self.conn.cursor() as cur:
            for kind in ("stopped_beat", "observer_silent"):
                cur.execute("INSERT INTO spine.pages (tenant_id, subject_kind, subject_id, contact_ref, "
                            "channel, ack_deadline) VALUES (%s, %s, gen_random_uuid(), 'x', 'seam', now())",
                            (self.tenant, kind))
            with self.assertRaises(psycopg.errors.CheckViolation):
                cur.execute("INSERT INTO spine.pages (tenant_id, subject_kind, subject_id, contact_ref, "
                            "channel, ack_deadline) VALUES (%s, 'stopped_beats', gen_random_uuid(), 'x', "
                            "'seam', now())", (self.tenant,))
            cur.execute("SELECT observer_run_id, observer_looked_at, observer_look_again_by "
                        "FROM spine.tenants WHERE tenant_id = %s", (self.tenant,))
            self.assertEqual(cur.fetchone(), (None, None, None))

    def test_read_beat_alarm_refuses_unset_or_mismatched_session_tenant(self):
        """read_beat_alarm asserts session tenant before reading, rather than
        failing open with an all-None BeatAlarm when app.tenant_id is unset or
        set to another tenant."""
        self.campus(tenant_id(0x60))
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.pages (tenant_id, subject_kind, subject_id, contact_ref, "
                        "channel, ack_deadline) VALUES (%s, 'stopped_beat', gen_random_uuid(), 'x', "
                        "'seam', now()) RETURNING page_id::text", (self.tenant,))
            [page_id] = cur.fetchone()
        with psycopg.connect(db_util.DSN, autocommit=True) as fresh:
            with self.assertRaises(ValueError):
                read_beat_alarm(fresh, tenant_id=self.tenant)
            fresh.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id(0x61),))
            with self.assertRaises(ValueError):
                read_beat_alarm(fresh, tenant_id=self.tenant)
            fresh.execute("SELECT set_config('app.tenant_id', %s, false)", (self.tenant,))
            alarm = read_beat_alarm(fresh, tenant_id=self.tenant)
            self.assertEqual(alarm.page_id, page_id)

    def test_observer_silent_arm_failure_does_not_abort_sibling_sweep_arms(self):
        """A fault inside sweep_pages' observer_silent arm is caught by
        _guarded and does not prevent sibling arms from paging in the same
        sweep."""
        self.campus(tenant_id(0x62))
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.tenants SET observer_run_id = gen_random_uuid(), "
                "observer_looked_at = now() - interval '5 minutes', "
                "observer_look_again_by = now() - interval '1 minute' "
                "WHERE tenant_id = %s", (self.tenant,))
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') "
                        "RETURNING card_id", (self.tenant,))
            [card_id] = cur.fetchone()
            cur.execute("INSERT INTO spine.escalation_tasks (tenant_id, card_id, kind) "
                        "VALUES (%s, %s, 'card_waiting_owner_assigned')", (self.tenant, card_id))
        conn = self.session()
        real_page = paging._page

        def flaky_page(*args, **kwargs):
            if kwargs.get("subject_kind") == "observer_silent":
                raise RuntimeError("injected observer_silent fault")
            return real_page(*args, **kwargs)

        with mock.patch.object(paging, "_page", side_effect=flaky_page):
            with self.assertRaises(paging.PageLanePartial) as cm:
                paging.sweep_pages(conn, tenant_id=self.tenant,
                                   window_at=lambda _m: "after_hours")
        self.assertIn("observer silent", str(cm.exception))
        self.assertIn("injected observer_silent fault", str(cm.exception))
        self.assertEqual(cm.exception.report["pages_sent"], 1, cm.exception.report)
        self.assertNotIn("observer_silent_pages", cm.exception.report)
        self.assertEqual(len(self.pages("escalation_task")), 1)
        self.assertEqual(self.pages("observer_silent"), [])

    def test_observer_silent_and_stopped_beat_pages_enforce_the_fictional_campus_check(self):
        """Breaks 11 & 12: neither observer_silent nor stopped_beat writes a page
        for a campus whose synthetic flag is false, and both write one once the
        same campus is synthetic."""
        self.campus(tenant_id(0x63), roster=False)
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.tenants SET synthetic = false, "
                "observer_run_id = gen_random_uuid(), "
                "observer_looked_at = now() - interval '5 minutes', "
                "observer_look_again_by = now() - interval '1 minute' "
                "WHERE tenant_id = %s", (self.tenant,))
        conn = self.session()
        out = paging.sweep_pages(conn, tenant_id=self.tenant,
                                 window_at=lambda _m: "business_hours")
        self.assertNotIn("observer_silent_pages", out, out)
        self.assertEqual(self.pages("observer_silent"), [])
        stopped = paging.page_stopped_beat(
            conn, tenant_id=self.tenant,
            episode_id="00000000-0000-4000-8000-0000a1a0f063",
            reason="no_completed_beat_recorded",
            opened_at="2026-11-04T00:00:00+00:00")
        self.assertEqual(stopped, {"enclosure": "not_fictional"})
        self.assertEqual(self.pages("stopped_beat"), [])

        # Control: the exact same campus pages both once synthetic is true.
        self.conn.execute("UPDATE spine.tenants SET synthetic = true WHERE tenant_id = %s",
                          (self.tenant,))
        out_syn = paging.sweep_pages(conn, tenant_id=self.tenant,
                                     window_at=lambda _m: "business_hours")
        self.assertEqual(out_syn.get("observer_silent_pages"), 1, out_syn)
        self.assertEqual(len(self.pages("observer_silent")), 1)
        stopped_syn = paging.page_stopped_beat(
            conn, tenant_id=self.tenant,
            episode_id="00000000-0000-4000-8000-0000a1a0f063",
            reason="no_completed_beat_recorded",
            opened_at="2026-11-04T00:00:00+00:00")
        self.assertEqual(stopped_syn, {"stopped_beat_pages": 1})
        self.assertEqual(len(self.pages("stopped_beat")), 1)


class StoppedBeatAlarmEndToEnd(StoppedBeatAlarmEndToEndFixture, unittest.TestCase):
    """On the seeded campus, through the console's own routes."""

    def test_W_db_down_what_a_signed_in_operator_is_answered_over_http(self):
        """F5 (D9), through the real gate with a real session cookie: what each
        of the rail's reads answers with the database unreachable."""
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        down = TestClient(app, raise_server_exceptions=False)
        down.cookies = self.client.cookies
        with mock.patch.dict(os.environ, {"SPINE_DATABASE_URL": UNAVAILABLE_LOCAL_DSN}):
            answers = {route: down.get(f"/api/console/{route}") for route in ("health", "send-posture", "beat-alarm")}
        print("W-db-down over http: " + json.dumps({k: [v.status_code, v.text[:200]] for k, v in answers.items()}),
              file=sys.stderr)
        self.assertEqual({k: v.status_code for k, v in answers.items()}, DB_DOWN_STATUS)



class BeatWatchJournalInterrupt(unittest.TestCase):
    """SIGINT arriving during Journal.append() must finish the atomic SQLite
    commit, deliver KeyboardInterrupt without calling end_mark(), and leave the
    journal cleanly readable by `beat_watch export` (?mode=ro)."""

    def test_sigint_during_journal_append_commits_atomically_and_export_stays_readable(self):
        import io
        import tempfile
        from contextlib import redirect_stdout
        from packages.spine.operations import beat_watch as bw

        for trigger_sql in ("BEGIN IMMEDIATE", "INSERT", "COMMIT"):
            with self.subTest(trigger_sql=trigger_sql), tempfile.TemporaryDirectory(prefix="bw-sigint-") as td:
                cfg_raw = dict(
                    observer_id="fictional-sigint-obs",
                    tenant_id=tenant_id(0x64),
                    configured_generation="fictional-gen-1",
                    enabled=True,
                    expected_since="2026-01-01T00:00:00+00:00",
                    mode="observation_only",
                    state_dir=td,
                    policy=dict(
                        policy_id="fictional-sigint-v1",
                        poll_seconds=0.15,
                        stale_seconds=2.5,
                        corroboration_seconds=0.4,
                        startup_grace_seconds=3.0,
                        clock_tolerance_seconds=0.3,
                        connect_timeout_seconds=1,
                        statement_timeout_seconds=1,
                        io_timeout_seconds=0.4,
                        retry_seconds=0.2,
                        max_attempts=4,
                        alert_unavailable=True,
                    ),
                )
                cfg_path = pathlib.Path(td) / "config.json"
                cfg_path.write_text(json.dumps(cfg_raw), encoding="utf-8")
                cfg = bw.load_config(cfg_path)
                bw.initialize(cfg)

                journal = bw.Journal(cfg)
                real_conn = journal.conn

                class InterruptingConn:
                    def __getattr__(self, name):
                        return getattr(real_conn, name)

                    def execute(self, sql, *args):
                        result = real_conn.execute(sql, *args)
                        if sql.startswith(trigger_sql):
                            os.kill(os.getpid(), signal.SIGINT)
                        return result

                journal.conn = InterruptingConn()
                before_handler = signal.getsignal(signal.SIGINT)
                try:
                    with self.assertRaises(KeyboardInterrupt):
                        journal.append([("run_start", {"run_id": f"run-{trigger_sql}", "config": cfg.snapshot()})])
                finally:
                    real_conn.close()

                self.assertIs(signal.getsignal(signal.SIGINT), before_handler)
                self.assertFalse((pathlib.Path(td) / "journal.sqlite-journal").exists())

                ro = bw.Journal(cfg, readonly=True)
                try:
                    exported = ro.export()
                finally:
                    ro.close()
                self.assertEqual([r["run_id"] for r in exported["runs"]], [f"run-{trigger_sql}"])

                buf = io.StringIO()
                with redirect_stdout(buf):
                    rc = bw.main(["export", "--config", str(cfg_path)])
                self.assertEqual(rc, 0)
                self.assertEqual([r["run_id"] for r in json.loads(buf.getvalue())["runs"]],
                                 [f"run-{trigger_sql}"])

    def test_sigint_during_run_journal_append_does_not_call_end_mark(self):
        import tempfile
        from packages.spine.operations import beat_watch as bw

        with tempfile.TemporaryDirectory(prefix="bw-sigint-run-") as td:
            cfg_raw = dict(
                observer_id="fictional-sigint-run",
                tenant_id=tenant_id(0x65),
                configured_generation="fictional-gen-1",
                enabled=True,
                expected_since="2026-01-01T00:00:00+00:00",
                mode="observation_only",
                state_dir=td,
                policy=dict(
                    policy_id="fictional-sigint-v1",
                    poll_seconds=0.15,
                    stale_seconds=2.5,
                    corroboration_seconds=0.4,
                    startup_grace_seconds=3.0,
                    clock_tolerance_seconds=0.3,
                    connect_timeout_seconds=1,
                    statement_timeout_seconds=1,
                    io_timeout_seconds=0.4,
                    retry_seconds=0.2,
                    max_attempts=4,
                    alert_unavailable=True,
                ),
            )
            cfg_path = pathlib.Path(td) / "config.json"
            cfg_path.write_text(json.dumps(cfg_raw), encoding="utf-8")
            cfg = bw.load_config(cfg_path)
            bw.initialize(cfg)

            real_append = bw.Journal.append
            fired = False

            def interrupting_append(self_j, events):
                nonlocal fired
                real_conn = self_j.conn

                class OneShotCommitInterrupt:
                    def __getattr__(self, name):
                        return getattr(real_conn, name)

                    def execute(self, sql, *args):
                        nonlocal fired
                        res = real_conn.execute(sql, *args)
                        if not fired and sql == "COMMIT":
                            fired = True
                            os.kill(os.getpid(), signal.SIGINT)
                        return res

                self_j.conn = OneShotCommitInterrupt()
                try:
                    return real_append(self_j, events)
                finally:
                    self_j.conn = real_conn

            with (mock.patch.object(bw.Journal, "append", interrupting_append),
                  mock.patch.object(bw, "end_mark") as mock_end_mark):
                with self.assertRaises(KeyboardInterrupt):
                    bw.run(cfg, samples=1, dsn=UNAVAILABLE_LOCAL_DSN)
                mock_end_mark.assert_not_called()

            self.assertFalse((pathlib.Path(td) / "journal.sqlite-journal").exists())
            import io
            from contextlib import redirect_stdout
            with redirect_stdout(io.StringIO()):
                self.assertEqual(bw.main(["export", "--config", str(cfg_path)]), 0)


if __name__ == "__main__":
    unittest.main()
