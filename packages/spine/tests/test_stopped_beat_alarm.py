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
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.test_beat_watch import (  # noqa: E402
    ENTRY, ProcessFixture, UNAVAILABLE_LOCAL_DSN, fixture_config)

A = db_util.TENANT
SEAT, PW = "dean-rivera", "meridian-sandbox"
ONCALL, EP = "alarm-oncall", "+15550171"
AFTER_HOURS = lambda now: "after_hours"  # noqa: E731 — the window seam
WIRE = "fake_local_receiver"
WORKER = "packages.spine.worker"
#: Measured, each read with the database unreachable and a valid session.
DB_DOWN_STATUS = {"health": 500, "send-posture": 500, "beat-alarm": 500}
#: The stop reasons an episode can reach over a nonnull mark: the W-db-down
#: witnesses' own list, so `source_observation_unavailable` never counts as one.
STOPPED_OVER_A_MARK = {"no_completed_beat_recorded", "unchanged_completion_with_clock_uncertainty"}


#: A working session for routes, gate excepted (the gate has its own witness in
#: the end-to-end class, on the one campus a fixture operator can sign in to).
FIXTURE_OPERATOR = dict(operator_id="00000000-0000-4000-8000-0000000000ff", handle=SEAT,
                        display_name="Dean Rivera", campus="Meridian Ridge")


def tenant_id(n):
    return f"00000000-0000-4000-8000-0000a1a0{n:04x}"


class FakeWire:
    """`sms.py`'s Protocol, recording every call (test_page_delivery's)."""
    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append((endpoint, body, client_ref))
        return f"SM-{client_ref[:8]}"


#: At module level: each concrete TestCase below builds its own database, and the
#: fixture they share holds no connection of its own.
ALARM_DSN = db_util.DSN


def _connect():
    return psycopg.connect(ALARM_DSN, autocommit=True)


class AlarmFixture(ProcessFixture):
    @classmethod
    def open_conn(cls):
        cls.conn = _connect()
        cls.addClassCleanup(cls.conn.close)

    def setUp(self):
        super().setUp()
        self.env.update(SPINE_DATABASE_URL=ALARM_DSN, BEAT_WATCH_DSN=ALARM_DSN)

    def campus(self, tenant, contact=True, roster=True):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                        "VALUES (%s, %s, %s, true) ON CONFLICT DO NOTHING",
                        (tenant, "alarm-" + tenant[-4:], "Fictional Alarm Campus"))
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
            if contact:
                cur.execute("INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
                            "VALUES (%s, %s) ON CONFLICT DO NOTHING", (tenant, ONCALL))
            if roster:
                cur.execute("INSERT INTO spine.oncall_roster (tenant_id, revision, slot, seat_ref, "
                            "endpoint, set_by) VALUES (%s, 1, 'primary', %s, %s, 'fixture')",
                            (tenant, ONCALL, EP))
        self.use(tenant)

    def use(self, tenant, mode="fictional_local", leg=None):
        """Point the observer and the worker processes at one campus."""
        self.tenant = tenant
        state = self.directory / (leg or "state")
        state.mkdir(exist_ok=True)
        self.config = fixture_config(state, self.directory / "r.sock")
        self.config["tenant_id"] = tenant
        if mode == "observation_only":
            self.config.update(mode=mode, receiver_id=None, socket_path=None)
        self.config_path = state / "config.json"
        self.env["SPINE_TENANT_ID"] = tenant
        self.save_config()

    def session(self, tenant=None):
        conn = _connect()
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant or self.tenant,))
        self.addCleanup(conn.close)
        return conn

    def rows(self, sql, *args):
        with self.conn.cursor() as cur:
            cur.execute(sql, args or (self.tenant,))
            return cur.fetchall()

    def pages(self, kind="stopped_beat"):
        return self.rows("SELECT page_id::text, subject_id::text, acked_at, acked_by FROM spine.pages "
                         "WHERE tenant_id = %s AND subject_kind = %s ORDER BY sent_at",
                         self.tenant, kind)

    def attempts(self):
        return self.rows("SELECT page_id::text, try_no, state, wire, client_ref::text "
                         "FROM spine.page_delivery_attempts WHERE tenant_id = %s ORDER BY created_at")

    def staged(self, literal):
        return [r[0] for r in self.rows("SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
                                        "AND literal = %s", self.tenant, literal)]

    def last_beat(self):
        return self.rows("SELECT last_beat_at FROM spine.tenants WHERE tenant_id = %s")[0][0]

    def frames(self):
        if not (self.directory / "receiver.sqlite").exists():
            return []
        return [m for m in self.receiver_read()["messages"] if m["payload"]["kind"] == "page"]

    def wait(self, predicate, seconds=15, what="condition"):
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            value = predicate()
            if value:
                return value
            time.sleep(0.2)
        return predicate()

    def console_get(self, route, dsn=None):
        """The real route and its response model, the operator gate overridden
        because the T0 gate binds one campus; returns (status, JSON)."""
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        from packages.spine.api.session import WitnessedOperator, require_operator
        app.dependency_overrides[require_operator] = lambda: WitnessedOperator(
            tenant_id=self.tenant, **FIXTURE_OPERATOR)
        self.addCleanup(app.dependency_overrides.pop, require_operator, None)
        with mock.patch.dict(os.environ, {"SPINE_DATABASE_URL": dsn or ALARM_DSN, "SPINE_TENANT_ID": self.tenant,
                                          "SPINE_SESSION_SECRET": "test-session-secret"}):
            r = TestClient(app, raise_server_exceptions=False).get(route)
        return r.status_code, r.json() if r.headers.get("content-type", "").startswith("application/json") else r.text

    def alarm_read(self):
        status, said = self.console_get("/api/console/beat-alarm")
        self.assertEqual(status, 200, f"the console has no alarm read: {said}")
        return said

    def beat_in_process(self, conn, wire=None, **kw):
        from packages.spine import worker
        return worker.beat(conn, tenant_id=self.tenant, adapter=wire, window_at=AFTER_HOURS, **kw)

    def alarms(self):
        return self.exported().get("alarms", [])

    def worker_once(self):
        self.run_child(WORKER, "--once")

    def watch(self, budget):
        return self.spawn(ENTRY, "run", "--config", self.config_path, "--run-budget", budget)

    def finish(self, proc):
        proc.wait(timeout=45)
        self.assertEqual(proc.returncode, 0)

    def stopped_beat_pages_now(self):
        return len(self.pages())


class StoppedBeatAlarm(AlarmFixture, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.open_conn()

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
        worker.wait(timeout=30)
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

    def _frozen_leg(self, n, scope):
        from packages.spine.notify.freeze import set_freeze
        self.campus(tenant_id(n))
        self.observer("init")
        self.worker_once()
        stamp = self.last_beat()
        conn = self.session()
        set_freeze(conn, actor_ref=SEAT, reason="alarm witness", frozen=True,
                   tenant_id=self.tenant if scope == "campus" else None)
        if scope == "platform":
            self.addCleanup(lambda: set_freeze(self.session(), actor_ref=SEAT, reason="alarm witness lifts",
                                               frozen=False) if self._platform_frozen() else None)
        self.receiver(seconds=30)
        watcher = self.watch(6)
        held = self.wait(lambda: [a for a in self.alarms()
                                  if (a.get("delivery") or {}).get("frozen") == scope], 20)
        self.finish(watcher)
        self.assertEqual(len(self.pages()), 1, "no stopped_beat page row was written under the freeze")
        self.assertTrue(held, "the observer's journal never recorded the hold")
        self.assertGreaterEqual(held[-1]["delivery"]["held"], 1)
        self.assertEqual(self.attempts(), [], "an attempt row was written under the freeze")
        self.assertEqual(self.frames(), [], "a page frame reached the wire under the freeze")
        self.assertTrue([p for p in self.staged("page.sent") if p["subject_kind"] == "stopped_beat"])
        self.assertEqual(self.alarm_read()["delivery"], "held_by_send_freeze")
        self.assertEqual(self.last_beat(), stamp)
        return conn, stamp

    def _platform_frozen(self):
        from packages.spine.notify.freeze import send_frozen
        with self.session().cursor() as cur:
            return send_frozen(cur, self.tenant)[0]

    def test_W_freeze_campus_holds_the_alarm_by_name_with_no_wire_call(self):
        """F2. The campus switch thrown: the page row and its page.sent
        exist; zero attempt rows, zero page frames; the journal names the
        hold; the console says held by the send freeze."""
        self._frozen_leg(2, "campus")

    def test_W_freeze_platform_holds_the_alarm_by_name_with_no_wire_call(self):
        """F2, the platform switch."""
        self._frozen_leg(3, "platform")

    def test_W_freeze_lift_the_observers_next_pass_sends_it_once_beat_still_stopped(self):
        """F2. After the lift, the next pass sends the held page once, try 1,
        while the beat is still stopped."""
        from packages.spine.notify.freeze import set_freeze
        conn, stamp = self._frozen_leg(4, "campus")
        set_freeze(conn, actor_ref=SEAT, reason="alarm witness lifts", frozen=False, tenant_id=self.tenant)
        watcher = self.watch(6)
        self.wait(lambda: [a for a in self.attempts() if a[2] == "accepted"], 20)
        self.finish(watcher)
        [(page_id, *_)] = self.pages()
        self.assertEqual([(a[0], a[1], a[2]) for a in self.attempts()], [(page_id, 1, "accepted")])
        self.assertEqual(len(self.frames()), 1)
        self.assertEqual(self.last_beat(), stamp, "the beat moved: the lift witness needs it stopped")
        self.assertEqual(self.alarm_read()["delivery"], "handed_to_wire")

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

    def test_W_db_down_an_observer_that_read_first_keeps_its_episode_with_no_new_beat(self):
        """F5, W-db-down-read-first. An observer that read the mark before the
        outage opens the outage episode on that mark. The database returns
        inside the stale bound with no new beat: an unchanged mark is no
        recovery at any speed, so that episode stays open, reaches a stop and
        takes the one page."""
        self.campus(tenant_id(24))
        self.config["policy"]["stale_seconds"] = 15.0  # the return must come inside the bound; a slow host's too
        self.save_config()
        stale = self.config["policy"]["stale_seconds"]
        self.observer("init")
        self.worker_once()
        stamp = self.last_beat()
        self.observer("run", "--samples", 2)
        self.env["BEAT_WATCH_DSN"] = UNAVAILABLE_LOCAL_DSN
        self.observer("run", "--samples", 3)
        self.assertEqual(self.pages(), [])
        self.env["BEAT_WATCH_DSN"] = db_util.DSN
        self.receiver(seconds=stale + 15)
        watcher = self.watch(stale + 10)
        self.assertTrue(self.wait(lambda: self.pages(), stale + 30),
                        f"no page after the database returned: {self.exported()['episodes']}")
        self.finish(watcher)
        artifact = self.exported()
        episodes = artifact["episodes"]
        first, down, back = [r["run_id"] for r in artifact["runs"]]
        [mark] = {o["sample"]["mark"] for o in artifact["observations"] if o["run_id"] == first}
        self.assertEqual(datetime.fromisoformat(mark), stamp, "the observer's first run did not read the mark")
        self.assertEqual([(e["run_id"], e["reason"], e["opening_mark"]) for e in episodes],
                         [(down, "source_observation_unavailable", mark)], episodes)
        returned = [o["decision"] for o in artifact["observations"] if o["run_id"] == back]
        self.assertTrue([d for d in returned if d["clock_consistent"] and d["source_age_seconds"] < stale],
                        f"no consistent read came inside the stale bound, so this path was not reached: {returned}")
        self.assertEqual([e["state"] for e in episodes], ["open"], f"the unchanged mark ended the outage: {episodes}")
        self.assertEqual([e for e in artifact["events"] if e["kind"] == "episode_recovered"], [], episodes)
        [(_page, subject, _acked, _by)] = self.pages()
        self.assertEqual(subject, episodes[0]["episode_id"], f"the page is not the outage episode's: {episodes}")
        self.assertTrue(STOPPED_OVER_A_MARK & set(episodes[0]["reason_history"]), episodes)
        self.assertEqual(self.last_beat(), stamp)

    def test_W_db_down_no_page_is_claimed_and_it_is_written_when_the_database_returns(self):
        """F5, W-db-down. The observer has never read, and the mark is already
        past the stale bound when the database returns, by the database's own
        clock, so the outage episode cannot end at any speed. Against an
        unreachable database the observer writes no page and claims none; the
        console's health route answers db_reachable false; when the database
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
        self.assertEqual((status, health["db_reachable"]), (200, False), health)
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

    def test_W_organs_fail_a_completed_beat_with_failed_organs_is_not_a_stop(self):
        """F6. A beat whose page and page-delivery organs raise still stamps
        completion; the observer opens no episode and writes no page; the
        console reads completion only."""
        from packages.spine import page_delivery, worker
        self.campus(tenant_id(7))
        self.config["policy"]["stale_seconds"] = 25.0  # a slow host's gap between beats must not read as a stop
        self.save_config()
        conn = self.session()
        self.beat_in_process(conn, FakeWire())  # a mark to watch, so the startup grace is not what this measures
        self.observer("init")

        def boom(*a, **k):
            raise RuntimeError("witness: this organ fails every beat")
        watcher = self.watch(15)
        marks = []
        with mock.patch.object(worker, "sweep_pages", boom), mock.patch.object(page_delivery, "beat", boom):
            deadline = time.monotonic() + 16
            while time.monotonic() < deadline:
                out = self.beat_in_process(conn, FakeWire())
                self.assertIn("page", out["errors"])
                self.assertIn("page_delivery", out["errors"])
                marks.append(self.last_beat())
                time.sleep(0.4)
        self.finish(watcher)
        self.assertTrue(all(a < b for a, b in zip(marks, marks[1:])), "a beat with failed organs did not stamp")
        artifact = self.exported()
        self.assertEqual(artifact["episodes"], [], "failed organs opened a stopped-beat episode")
        self.assertEqual(self.pages(), [])
        said = self.alarm_read()
        self.assertIsNone(said["page_id"])
        status, posture = self.console_get("/api/console/send-posture")
        self.assertEqual(datetime.fromisoformat(posture["last_beat_at"].replace("Z", "+00:00")), marks[-1])
        self.assertNotIn("healthy", json.dumps(posture) + json.dumps(said))
        self.assertIsNotNone(said["observer_looked_at"], "the observer did not stamp its own mark")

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

    def _stops_across_a_change(self, n, change, acknowledged):
        """F18. Three stops of a real worker process under one observer journal,
        each observer run the real CLI with a fresh fictional receiver. Stop 1 is
        paged and its page left standing or acknowledged by the console's route;
        the file is changed (or, in the control, not); a restart reads stop 1
        still standing and pages nothing new; beats resume past the bound and
        stop again: a second page, delivered try 1 to the roster's fictional
        endpoint and named by the console's read; a restart inside stop 2 pages
        nothing new; beats resume and stop again: a third page, the same way. At
        every read the pages equal the stops, one each."""
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        from packages.spine.api.session import WitnessedOperator, require_operator
        receiver = "packages.spine.tests.beat_watch_receiver"
        self.campus(tenant_id(n))
        self.config["policy"]["stale_seconds"] = 10.0  # each stop one stop: a slow host's gap must not open another
        self.save_config()
        self.observer("init")
        states, stops = [], 0
        processes = {}  # evidence only: how each worker and the first watcher ended, for the dump

        def term(worker, label):
            """SIGTERM, then the worker's exit and its seconds to the dump, even when the wait times out."""
            sent = time.monotonic()
            worker.send_signal(signal.SIGTERM)
            try:
                worker.wait(timeout=30)
            finally:
                processes[label + " worker"] = dict(returncode=worker.poll(),
                                                    seconds_to_exit=round(time.monotonic() - sent, 3))
                self.save_evidence(f"alarm-change-{n:x}-{label}-worker", processes=processes)

        def phase(k):  # the receiver serves 60 s at most and needs fresh state: one per observer run
            sock, state = self.directory / f"r{k}.sock", self.directory / f"receiver{k}.sqlite"
            self.config["socket_path"] = str(sock)
            self.save_config()
            self.spawn(receiver, "serve", "--state", state, "--socket", sock, "--receiver-id",
                       self.config["receiver_id"], "--budget", 60, "--refuse-first", 0)
            self.assertTrue(self.wait(lambda: sock.exists(), 20), "the fictional receiver never served")
            states.append(state)

        def frames():
            return [m for s in states if s.exists()
                    for m in json.loads(self.run_child(receiver, "export", "--state", s).stdout)["messages"]
                    if m["payload"]["kind"] == "page"]

        def holds(label):
            """The facts to the evidence dump first; then pages equal stops, one each."""
            art = self.exported()
            [(last_beat_at, db_now)] = self.rows("SELECT last_beat_at, now() FROM spine.tenants WHERE tenant_id = %s")
            newest = art["runs"][-1]["run_id"] if art["runs"] else None
            facts = dict(label=label, stops=stops, pages=self.pages(), attempts=self.attempts(), frames=frames(),
                         console=self.alarm_read(),
                         episodes=[{k: e[k] for k in ("episode_id", "state", "recovery_status", "source_epoch",
                                                      "reason_history")} for e in art["episodes"]],
                         alarms=[{k: a[k] for k in ("run_id", "episode_id", "page")} for a in art["alarms"]],
                         processes=processes, last_beat_at=last_beat_at, db_now=db_now,
                         runs=[{k: r.get(k) for k in ("run_id", "started_at", "ended_at")} for r in art["runs"]],
                         episodes_opened=[{k: e[k] for k in ("episode_id", "run_id", "opened_at", "opening_mark")}
                                          for e in art["episodes"]],
                         newest_run_observations=[
                             dict(outcome=o["sample"]["outcome"], mark=o["sample"]["mark"], db_time=o["sample"]["db_time"],
                                  **{k: o["decision"][k] for k in ("condition", "reason", "progress", "recover",
                                                                   "clock_consistent", "source_age_seconds")})
                             for o in art["observations"] if o["run_id"] == newest])
            facts = json.loads(json.dumps(facts, default=str))  # the rows' times as text, for the dump
            self.save_evidence(f"alarm-change-{n:x}-{label}", **facts)
            why = json.dumps(dict(at=label, episodes=facts["episodes"], pages=facts["pages"]), default=str)
            self.assertEqual(len(facts["pages"]), stops, why)
            self.assertEqual(len({p[1] for p in facts["pages"]}), stops, why)
            return facts, why

        def accepted():
            return [a for a in self.attempts() if a[2] == "accepted"]

        def restart_inside_the_stop(k, label):
            phase(k)
            self.observer("run", "--run-budget", 6)
            art = self.exported()
            seen = [a["page"] for a in art["alarms"] if a["run_id"] == art["runs"][-1]["run_id"]]
            _facts, why = holds(label)
            self.assertTrue(seen, "the restarted observer never read the stop: " + why)
            self.assertEqual(set(seen), {"exists"}, why)

        def resume_then_stop(k, label):
            nonlocal stops
            stamp = self.last_beat()
            worker = self.spawn(WORKER, "--interval", 1)
            self.assertTrue(self.wait(lambda: self.last_beat() > stamp, 40), "beats did not resume")
            phase(k)
            runs = len(self.exported()["runs"])
            watcher = self.watch(45)

            def progressed():
                art = self.exported()
                return len(art["runs"]) > runs and any(
                    o["run_id"] == art["runs"][-1]["run_id"] and o["decision"]["progress"] for o in art["observations"])
            self.assertTrue(self.wait(progressed, 20), "the observer never read the beats resume")
            time.sleep(self.config["policy"]["stale_seconds"] + 1)  # beats go on past the bound
            term(worker, label)
            stops += 1
            self.wait(lambda: len(self.pages()) >= stops and len(accepted()) >= stops, 30)
            facts, why = holds(label)
            newest = facts["pages"][-1][0]
            self.assertEqual([tuple(a[1:4]) for a in facts["attempts"] if a[0] == newest], [(1, "accepted", WIRE)], why)
            [frame] = [f for f in facts["frames"] if newest in f["payload"]["body"]]
            self.assertEqual(frame["payload"]["endpoint"], EP)
            self.assertEqual({k: facts["console"][k] for k in ("page_id", "delivery", "seat_ref", "acknowledged_by")},
                             dict(page_id=newest, delivery="handed_to_wire", seat_ref=ONCALL, acknowledged_by=None))
            self.finish(watcher)

        phase(1)
        worker = self.spawn(WORKER, "--interval", 1)
        self.assertTrue(self.wait(lambda: self.last_beat() is not None, 40), "the worker never beat")
        term(worker, "stop-1")
        stops = 1
        began = time.monotonic()
        watcher = self.watch(25)
        self.wait(lambda: self.pages() and accepted(), 25)
        try:
            self.finish(watcher)
        finally:
            ended = watcher.poll() is not None
            processes["stop-1 watcher"] = dict(
                returncode=watcher.poll(), seconds_from_spawn_to_reap=round(time.monotonic() - began, 3),
                stderr_tail=watcher.stderr.read().splitlines()[-20:] if ended else "still running")
        facts, why = holds("stop-1")
        first = facts["pages"][0][0]
        if acknowledged:
            app.dependency_overrides[require_operator] = lambda: WitnessedOperator(
                tenant_id=self.tenant, **FIXTURE_OPERATOR)
            self.addCleanup(app.dependency_overrides.pop, require_operator, None)
            with mock.patch.dict(os.environ, {"SPINE_DATABASE_URL": ALARM_DSN, "SPINE_TENANT_ID": self.tenant,
                                              "SPINE_SESSION_SECRET": "test-session-secret"}):
                r = TestClient(app).post(f"/api/console/pages/{first}/acknowledge", json={})
            self.assertEqual(r.status_code, 200, r.text)
        if change == "generation":
            self.config["configured_generation"] = "fictional-generation-2"
        elif change == "policy":
            self.config["policy"]["poll_seconds"] = 0.2
        self.save_config()
        restart_inside_the_stop(2, "restart-in-stop-1")
        resume_then_stop(3, "stop-2")
        restart_inside_the_stop(4, "restart-in-stop-2")
        resume_then_stop(5, "stop-3")
        facts, why = holds("end")
        self.assertEqual(facts["pages"][0][2] is not None, acknowledged, why)
        if change:
            old = facts["episodes"][0]
            self.assertEqual((old["state"], old["recovery_status"]), ("open", "suspended_configuration_changed"), why)
        self.close_children()

    def test_W_change_generation_a_later_stop_pages_with_stop_1_standing(self):
        self._stops_across_a_change(0x40, "generation", False)

    def test_W_change_generation_a_later_stop_pages_with_stop_1_acknowledged(self):
        self._stops_across_a_change(0x41, "generation", True)

    def test_W_change_policy_a_later_stop_pages_with_stop_1_standing(self):
        self._stops_across_a_change(0x42, "policy", False)

    def test_W_change_policy_a_later_stop_pages_with_stop_1_acknowledged(self):
        self._stops_across_a_change(0x43, "policy", True)

    def test_W_change_control_no_change_one_page_per_stop_never_more(self):
        self._stops_across_a_change(0x44, None, False)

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

    def _login_role(self, name, *grants):
        """A real login role in the fixture's own database. Returns its DSN."""
        with self.conn.cursor() as cur:
            cur.execute(f"DROP ROLE IF EXISTS {name}")
            cur.execute(f"CREATE ROLE {name} LOGIN PASSWORD 'fictional' NOSUPERUSER")
            for grant in grants:
                cur.execute(grant.format(name=name))
        self.addCleanup(lambda: self.conn.execute(f"DROP OWNED BY {name}; DROP ROLE {name}"))
        return db_util.DSN.replace("postgres:test@", f"{name}:fictional@")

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

    def _lapsed_mark(self):
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.tenants SET observer_run_id = gen_random_uuid(), observer_looked_at = now(), "
                        "observer_look_again_by = now() - interval '1 second' WHERE tenant_id = %s", (self.tenant,))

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

    def test_W_schema_admits_the_two_subjects_and_the_mark(self):
        """F11. 0135: both new subjects admitted, a kind outside the list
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


class StoppedBeatAlarmEndToEnd(AlarmFixture, unittest.TestCase):
    """On the seeded campus, through the console's own routes."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.open_conn()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = A
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app)
        r = cls.client.post("/api/console/session/login", json={"handle": SEAT, "password": PW})
        assert r.status_code == 200, r.text
        r = cls.client.put("/api/console/oncall/roster", json={"primary_ref": ONCALL, "primary_endpoint": EP})
        assert r.status_code == 200, r.text

    def setUp(self):
        super().setUp()
        self.use(A)

    def alarm_json(self):
        """Through the real operator gate, on the seeded campus."""
        r = self.client.get("/api/console/beat-alarm")
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def mine(self, episode_id):
        return [p for p in self.pages() if p[1] == episode_id]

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
        r = self.client.post(f"/api/console/pages/{page_id}/acknowledge", json={})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self.alarm_json()["acknowledged_by"], SEAT)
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
        r = self.client.post(f"/api/console/pages/{page_id}/acknowledge", json={})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self.alarm_json()["acknowledged_by"], SEAT)
        self.close_children()
        self.assertEqual(receiver.returncode, 0)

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


def _long_lived_tsa(d, days, name="Alarm Fixture TSA"):
    """Copied from test_proof_tenant_checkpoint's W1 drive (unit 7625): the
    repo's local TSA recipe with a longer certificate life."""
    def run(*args):
        subprocess.run(["openssl", *args], check=True, capture_output=True, cwd=d, timeout=30)
    run("req", "-x509", "-newkey", "rsa:2048", "-keyout", "ca.key", "-out", "ca.crt", "-days", str(days),
        "-nodes", "-subj", f"/CN={name} CA")
    run("req", "-newkey", "rsa:2048", "-keyout", "tsa.key", "-out", "tsa.csr", "-nodes", "-subj", f"/CN={name}")
    with open(os.path.join(d, "ext.cnf"), "w") as f:
        f.write("[ext]\nextendedKeyUsage=critical,timeStamping\n")
    run("x509", "-req", "-in", "tsa.csr", "-CA", "ca.crt", "-CAkey", "ca.key", "-CAcreateserial",
        "-out", "tsa.crt", "-days", str(days), "-extfile", "ext.cnf", "-extensions", "ext")
    with open(os.path.join(d, "tsa.cnf"), "w") as f:
        f.write("[tsa]\nserial=./serial\ncrypto_device=builtin\nsigner_cert=./tsa.crt\ncerts=./ca.crt\n"
                "signer_key=./tsa.key\nsigner_digest=sha256\ndefault_policy=1.2.3.4.1\ndigests=sha256\n"
                "accuracy=secs:1\nclock_precision_digits=0\nordering=yes\ntsa_name=yes\n"
                "ess_cert_id_chain=no\n")
    with open(os.path.join(d, "serial"), "w") as f:
        f.write("01\n")


class StoppedBeatAlarmExport(AlarmFixture, unittest.TestCase):
    """F3, MEASURED AND PINNED: the alarm's card-free seals and a campus's card
    export. The alarm is driven by the real observer CLI over a stopped worker,
    then the real chain organ (`worker._seal`), a real export and both
    verifiers."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.open_conn()
        from packages.spine.store.anchor import local_tsa_signer
        cls.tsa = tempfile.mkdtemp(prefix="alarm-tsa-")
        cls.addClassCleanup(shutil.rmtree, cls.tsa, True)
        _long_lived_tsa(cls.tsa, 2)
        cls.ca_path = os.path.join(cls.tsa, "ca.crt")
        cls.ca = pathlib.Path(cls.ca_path).read_bytes()
        cls.sign = staticmethod(local_tsa_signer(cls.tsa))
        cls.work = tempfile.mkdtemp(prefix="alarm-export-")
        cls.addClassCleanup(shutil.rmtree, cls.work, True)

    def card(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES (%s,'triaged') RETURNING card_id",
                        (self.tenant,))
            card = str(cur.fetchone()[0])
            cur.execute("INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                        "VALUES (%s,%s,'notice.approved',%s)",
                        (self.tenant, card, json.dumps({"notice_id": "n-1", "_actor": {"type": "human", "ref": SEAT}})))
        return card

    def verdicts(self, card, name):
        """Seal, export, both verifiers; each verdict printed verbatim."""
        from packages.spine.proof.export import export_card, read_export, write_export
        from packages.spine.proof.verify import verify_export
        from packages.spine.worker import _seal
        out = _seal(self.conn, tenant_id=self.tenant, sign=self.sign)
        path = os.path.join(self.work, name)
        write_export(path, export_card(self.conn, tenant_id=self.tenant, card_id=card))
        res = verify_export(read_export(path), trusted_ca_pem=self.ca)
        r = subprocess.run([sys.executable, str(pathlib.Path(__file__).resolve().parents[3] / "verifier"
                                                / "verify_libration_export.py"), path, "--ca", self.ca_path],
                           capture_output=True, text=True, timeout=300)
        print(f"\nW-export {name}: sealed {out.get('sealed')}; in-process ok={res.ok} "
              f"layer={res.failed_layer!r} detail={res.detail!r}; CLI exit {r.returncode}: {r.stdout!r}",
              file=sys.stderr)
        free = self.rows("SELECT seq, literal FROM spine.events WHERE tenant_id = %s AND card_id IS NULL ORDER BY seq")
        return res, r.returncode, r.stdout, free

    def assert_green_inside_the_tenant_checkpoint(self, verdict, name, literals):
        """Each card-free event, by seq and literal, lies inside the signed
        range of the tenant checkpoint the verifier names as verified, in
        process and by the CLI; that checkpoint is a row of the export with
        that range; then the export verifies GREEN."""
        res, rc, line, free = verdict
        self.assertEqual([lit for _s, lit in free], literals)
        tenant = [ln for ln in res.detail.splitlines() if ln.startswith("anchored: tenant chain seq ")]
        self.assertEqual(len(tenant), 1, f"no verified tenant checkpoint covers the card-free events: {res.detail!r}")
        span, checkpoint = tenant[0].split("tenant chain seq ")[1].split()[0], tenant[0].split("(checkpoint ")[1][:-1]
        first, last = (int(s) for s in span.split(".."))
        for seq, lit in free:
            self.assertTrue(first <= seq <= last, f"{lit} at seq {seq} lies outside tenant checkpoint {first}..{last}")
        with open(os.path.join(self.work, name)) as f:
            rows = {c["checkpoint_id"]: (c["seq_from"], c["seq_to"]) for c in json.load(f)["checkpoints"]}
        self.assertEqual(rows.get(checkpoint), (first, last), "the verified tenant checkpoint is not the export's row")
        self.assertIn(tenant[0], [ln.strip() for ln in line.splitlines()[1:]],
                      "the CLI does not name the same tenant checkpoint")
        self.assertEqual((res.ok, res.failed_layer, rc), (True, None, 0), line)
        self.assertTrue(line.startswith(f"GREEN: 1 anchored card(s); all {len(free) + 1} events covered and verified "),
                        line)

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
