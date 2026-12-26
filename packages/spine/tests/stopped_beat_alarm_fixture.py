"""The stopped-beat alarm's shared fixture: the constants, helpers and fixture classes its test
modules share, moved here byte for byte from test_stopped_beat_alarm. It holds no test.
"""
from datetime import timedelta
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
    ENTRY, RECEIVER, ProcessFixture, UNAVAILABLE_LOCAL_DSN, fixture_config)

A = db_util.TENANT
SEAT, PW = "dean-rivera", "meridian-sandbox"
ONCALL, EP = "r-okafor", "+12025550171"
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

    def seed_operator(self, tenant, handle, *, display_name=None, cur=None):
        """Seed an active non-shield operator seat in `spine.operators`
        (`#3159` `_operational_seat_eligible_sql`)."""
        sql = (
            "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
            "VALUES (%s, %s, %s, crypt(%s, gen_salt('bf'))) "
            "ON CONFLICT (tenant_id, handle) DO NOTHING"
        )
        params = (tenant, handle, display_name or f"Seat {handle}", PW)
        if cur is not None:
            cur.execute(sql, params)
        else:
            with self.conn.cursor() as own:
                own.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
                own.execute(sql, params)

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
                self.seed_operator(tenant, ONCALL, cur=cur)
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
        self.open_sessions = [*getattr(self, "open_sessions", ()), conn]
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

    def observer_looked(self):
        return self.rows("SELECT observer_looked_at FROM spine.tenants WHERE tenant_id = %s")[0][0]

    def last_beat(self):
        return self.rows("SELECT last_beat_at FROM spine.tenants WHERE tenant_id = %s")[0][0]

    def stopped_long_ago(self):
        """The beats stopped an hour ago: the last mark, moved back. For a worker that has ended, while no observer
        runs (a mark that moves back under one is a regression to it, not a stop). Returns the mark as it now is."""
        [(mark,)] = self.rows("UPDATE spine.tenants SET last_beat_at = last_beat_at - interval '1 hour' "
                              "WHERE tenant_id = %s RETURNING last_beat_at")
        self.assertIsNotNone(mark, "there is no beat to stop")
        return mark

    def time_passes(self, seconds):
        """The database's clock moves on and no row is touched. A session that was open before the first step keeps the
        real clock unless it is named, and a worker beating on one writes marks from the past: so every session this
        test opened is named."""
        if not getattr(self, "_stepped", False):
            self._stepped = True
            self.addCleanup(db_util.reset_clock, self.conn)
        db_util.step_clock(seconds, self.conn, *(c for c in getattr(self, "open_sessions", ()) if not c.closed))

    def sessions(self):
        """The server processes of this database's client sessions, but for this fixture's own."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT pid FROM pg_stat_activity WHERE datname = current_database() "
                        "AND backend_type = 'client backend' AND pid <> pg_backend_pid()")
            return {r[0] for r in cur.fetchall()}

    def silence_passes_its_deadline(self, others):
        """An observer process has just ended without clearing its deadline (`others`: the sessions there were before it
        started). The deadline it left is the policy's own sum after its last look; then it is moved to now, as if that
        long had passed. That a deadline also passes by itself is test_stopped_beat_alarm_attack_1240's B2, which waits."""
        self.assertTrue(self.wait(lambda: self.sessions() <= others, 60),
                        "the ended observer's session still runs, and a last mark of it could still commit")
        [(looked, again, now)] = self.rows("SELECT observer_looked_at, observer_look_again_by, clock_timestamp() "
                                           "FROM spine.tenants WHERE tenant_id = %s")
        self.assertIsNotNone(again, "the observer left no deadline")
        policy, rounding = self.config["policy"], timedelta(milliseconds=1)
        bound = timedelta(seconds=sum(policy[k] for k in (
            "stale_seconds", "poll_seconds", "connect_timeout_seconds", "statement_timeout_seconds", "io_timeout_seconds")))
        self.assertLessEqual(looked, again - bound + rounding, "the deadline is nearer than the policy's own waits")
        self.assertLessEqual(again - bound, now + rounding, "the deadline is further than the policy's own waits")
        self.assertGreater(again, now, "the deadline has passed already, so moving it shows nothing")
        self.conn.execute("UPDATE spine.tenants SET observer_look_again_by = clock_timestamp() WHERE tenant_id = %s",
                          (self.tenant,))

    def look(self, samples=8):
        """The observer's own CLI for a count of looks and no wall bound, so a slow runner gives it more time and never
        fewer looks. Eight looks hold seven polls of 0.15 s: past the corroboration (0.4 s) by the fourth."""
        return self.observer("run", "--samples", samples)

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

    def acknowledge_on_the_console(self, page_id):
        """The on-call seat answers the page through the console's own route."""
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        from packages.spine.api.session import WitnessedOperator, require_operator
        app.dependency_overrides[require_operator] = lambda: WitnessedOperator(
            tenant_id=self.tenant, **{**FIXTURE_OPERATOR, "handle": ONCALL, "display_name": "R. Okafor"})
        self.addCleanup(app.dependency_overrides.pop, require_operator, None)
        with mock.patch.dict(os.environ, {"SPINE_DATABASE_URL": ALARM_DSN, "SPINE_TENANT_ID": self.tenant,
                                          "SPINE_SESSION_SECRET": "test-session-secret"}):
            r = TestClient(app).post(f"/api/console/pages/{page_id}/acknowledge", json={})
        self.assertEqual(r.status_code, 200, r.text)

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
        proc.wait(timeout=120)
        self.assertEqual(proc.returncode, 0)

    def stopped_beat_pages_now(self):
        return len(self.pages())

    def spawn(self, module, *args):
        if module == RECEIVER and args[:1] == ("serve",) and "--finish-file" not in args:
            args = (*args, "--finish-file", self.directory / "receivers.finished")
        return super().spawn(module, *args)

    def close_children(self):
        if not self.children:
            return
        finished = self.directory / "receivers.finished"
        # No sender can make another request after every non-receiver has exited.
        # If a test failed early, keep the receiver's original finite budget.
        if all(cmd[2] == RECEIVER or proc.poll() is not None for proc, cmd in self.children):
            finished.touch()
        try:
            super().close_children()
        finally:
            finished.unlink(missing_ok=True)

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



class StoppedBeatAlarmFixture(AlarmFixture):
    def _frozen_leg(self, n, scope):
        from packages.spine.notify.freeze import set_freeze
        self.campus(tenant_id(n))
        self.observer("init")
        self.worker_once()
        stamp = self.stopped_long_ago()
        conn = self.session()
        set_freeze(conn, actor_ref=SEAT, reason="alarm witness", frozen=True,
                   tenant_id=self.tenant if scope == "campus" else None)
        if scope == "platform":
            self.addCleanup(lambda: set_freeze(self.session(), actor_ref=SEAT, reason="alarm witness lifts",
                                               frozen=False) if self._platform_frozen() else None)
        self.receiver()
        self.look()
        held = [a for a in self.alarms() if (a.get("delivery") or {}).get("frozen") == scope]
        self.assertEqual(len(self.pages()), 1, "no stopped_beat page row was written under the freeze")
        self.assertTrue(held, "the observer's journal never recorded the hold")
        self.assertGreaterEqual(held[-1]["delivery"]["held"], 1)
        self.assertEqual(self.attempts(), [], "an attempt row was written under the freeze")
        self.assertEqual(self.frames(), [], "a page frame reached the wire under the freeze")
        self.assertTrue([p for p in self.staged("page.sent") if p["subject_kind"] == "stopped_beat"])
        alarm = self.alarm_read()
        self.assertEqual(alarm["delivery"], "held_by_send_freeze")
        self.assertEqual(alarm["hold_scope"], scope)
        self.assertEqual(self.last_beat(), stamp)
        return conn, stamp

    def _platform_frozen(self):
        from packages.spine.notify.freeze import send_frozen
        with self.session().cursor() as cur:
            return send_frozen(cur, self.tenant)[0]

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

        def phase(k):  # a receiver needs fresh state: one per observer run
            self.config["socket_path"] = str(self.directory / f"r{k}.sock")
            self.save_config()
            self.receiver(state=f"receiver{k}.sqlite", socket=f"r{k}.sock")
            states.append(self.directory / f"receiver{k}.sqlite")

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
            self.look(40)  # by count: six seconds of looks at least, whatever the host does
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

            self.until(lambda art: len(art["runs"]) > runs and any(
                o["run_id"] == art["runs"][-1]["run_id"] and o["decision"]["progress"] for o in art["observations"]),
                "the observer reading the beats resume")
            time.sleep(self.config["policy"]["stale_seconds"] + 1)  # beats go on past the bound
            term(worker, label)
            stops += 1
            self.wait(lambda: len(self.pages()) >= stops and len(accepted()) >= stops, 30)
            self.finish(watcher)  # the export below reads the journal once nobody writes it
            facts, why = holds(label)
            newest = facts["pages"][-1][0]
            self.assertEqual([tuple(a[1:4]) for a in facts["attempts"] if a[0] == newest], [(1, "accepted", WIRE)], why)
            [frame] = [f for f in facts["frames"] if newest in f["payload"]["body"]]
            self.assertEqual(frame["payload"]["endpoint"], EP)
            self.assertEqual({k: facts["console"][k] for k in ("page_id", "delivery", "seat_ref", "acknowledged_by")},
                             dict(page_id=newest, delivery="handed_to_wire", seat_ref=ONCALL, acknowledged_by=None))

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
            self.acknowledge_on_the_console(first)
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

    def _login_role(self, name, *grants):
        """A real login role in the fixture's own database. Returns its DSN."""
        with self.conn.cursor() as cur:
            cur.execute(f"DROP ROLE IF EXISTS {name}")
            cur.execute(f"CREATE ROLE {name} LOGIN PASSWORD 'fictional' NOSUPERUSER")
            for grant in grants:
                cur.execute(grant.format(name=name))
        self.addCleanup(lambda: self.conn.execute(f"DROP OWNED BY {name}; DROP ROLE {name}"))
        return db_util.DSN.replace("postgres:test@", f"{name}:fictional@")

    def _lapsed_mark(self):
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.tenants SET observer_run_id = gen_random_uuid(), observer_looked_at = now(), "
                        "observer_look_again_by = now() - interval '1 second' WHERE tenant_id = %s", (self.tenant,))



class StoppedBeatAlarmEndToEndFixture(AlarmFixture):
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
        cls.oncall_client = TestClient(app)
        r = cls.oncall_client.post("/api/console/session/login", json={"handle": ONCALL, "password": PW})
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



class StoppedBeatAlarmExportFixture(AlarmFixture):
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
