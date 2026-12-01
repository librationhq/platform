"""ONE CARD CLOSED IN THE MIDDLE OF THE SWEEP NO LONGER SILENCES THE OTHERS
(issue 1205, life safety). RED-FIRST.

Every beat the worker's stale clock (`escalation.sweep_stale`) reads, arm by
arm, the people left waiting: a draft nobody approved, a card nobody moved, an
assignment nobody acknowledged, a routed card nobody assigned, a claimed
emergency whose owner went quiet. For each it opens a task a named human
answers, and after hours the page lane pages the on-call. Before this change
one card closed between the arm's read and its write made the store refuse the
write (0115's `stale_blocks_terminals`), and the refusal stopped the whole
sweep: every card read after it got no task and no page, the silent emergency
included, and the beat lost its report.

The ways it can fail, each driven below (the number is the test's):
  1. the issue's order: a seat's not-campus close is parked after its card
     write, the beat's sweep is seen waiting on it, then the seat commits; the
     other cards of that arm and every later arm are starved;
  2. the other order: the sweep holds the card, the close waits and must be
     refused with the floor's own sentence while the task stands;
  3. a close into ANY of the four terminal bases (read from the constraint
     itself) between the read and the write;
  4. a card that moves to another waiting base in between is opened under its
     old base's kind (every waiting base, imported);
  5. any arm's own predicate falsified in between (a notice refused by a named
     human, both kinds of acknowledgment, an assignment made, a new recorded
     attempt, a re-claim, the handoff confirmed) is escalated anyway;
  6. with no race, an arm stops opening its task, or opens it with another
     payload than main's (the handoff arm must not count its own new task);
  7. a seat answering a clock while the sweep re-opens the same kind, in both
     orders, deadlocks, leaves two open tasks or the flag wrong;
  8. two sweeps at once open a task twice;
  9. a card that fails another way (another constraint, a statement timeout,
     a deadlock) is swallowed silently, or stops the others;
 10. more failing cards than the sentence names lose the rest;
 11. a closed connection is treated as one card's failure;
 12. one arm's statement failing stops the other arms (a table over every arm
     the product declares);
 13. a missing clock row stops arms that do not read it (decision 4), and the
     beat must name the arms it stopped;
 14. another campus's cards are read or locked;
 15. the tenancy guard stops refusing the whole sweep before anything is read.

Fixture rows date the ages; the clock is the database's, as on main. A claimed
emergency's age cannot be backdated (its seal is kept), so the four campuses
that need one are built once and the class waits, on the DATABASE clock, until
the newest claim is past the two-minute cadence. Every other test builds its
own campus. Every campus, seat and number is fictional.
"""
import os
import pathlib
import re
import sys
import threading
import time
import unittest
import uuid
from contextlib import contextmanager
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import escalation  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

SEED = db_util.TENANT  # the migration-seeded campus whose graph is copied
PW = "meridian-sandbox"
RIVERA = "dean-rivera"
SECOND = "fictional-second-seat"
D1 = "dispatch-achebe"
D2 = "dispatch-moreau"
ALICE = "facilities-day-a"
ONCALL = "night-warden-fictional"
AFTER_HOURS = lambda now: "after_hours"  # noqa: E731 — the window seam
COUNTS = ("notice_tasks", "card_tasks", "ack_tasks", "routed_tasks",
          "handoff_tasks")
STALE_SEALS = ("notice.stale_escalated", "report.stale_escalated",
               "assign.stale_escalated")
ACTOR = {"type": "system_job", "ref": "escalation.sweep"}
#: `_a_refusal`'s sentence for an open escalation (console_api.py), whole.
DOOR_SENTENCE = (
    "this card carries an OPEN escalation — the clock noticed silence, and a "
    "named human must answer it before the card can close (resolve its stale "
    "task first). The store's `stale_blocks_terminals` check is floor 4's "
    "wall: a quiet veto cannot be buried by closing the card over it.")


def _letters():
    return uuid.uuid4().hex.translate(str.maketrans("0123456789",
                                                    "ghijklmnop"))


def _opened(**kw):
    out = dict.fromkeys(COUNTS, 0)
    out.update(kw)
    return out


class _Park:
    """Parks the first arrival at a named point until `release` is set."""

    def __init__(self):
        self.reached = threading.Event()
        self.release = threading.Event()
        self.pid = None
        self.used = False

    def park(self, conn):
        if self.used:
            return
        self.used = True
        self.pid = conn.info.backend_pid
        self.reached.set()
        if not self.release.wait(60):
            raise RuntimeError("the parked act was never released")


class _ParkedCursor:
    """A cursor that parks just before (or after) a statement it names."""

    def __init__(self, cur, prefix, park, before=True):
        self._cur, self._prefix, self._park, self._before = (
            cur, prefix, park, before)

    def __getattr__(self, name):
        return getattr(self._cur, name)

    def __enter__(self):
        self._cur.__enter__()
        return self

    def __exit__(self, *exc):
        return self._cur.__exit__(*exc)

    def execute(self, sql, params=None, **kw):
        hit = sql.startswith(self._prefix)
        if hit and self._before:
            self._park.park(self._cur.connection)
        out = self._cur.execute(sql, params, **kw)
        if hit and not self._before:
            self._park.park(self._cur.connection)
        return out


class _ParkedConn:
    """A connection whose cursors park at a named statement."""

    def __init__(self, conn, prefix, park, before=True):
        self._conn, self._prefix, self._park, self._before = (
            conn, prefix, park, before)

    def __getattr__(self, name):
        return getattr(self._conn, name)

    def cursor(self, *a, **kw):
        return _ParkedCursor(self._conn.cursor(*a, **kw), self._prefix,
                             self._park, self._before)


class OneClosedCardDoesNotStopTheSweep(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.TestClient, cls.app = TestClient, app
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.sessions = {}
        cls.tconns = {}
        # THE FOUR CAMPUSES WITH A CLAIMED EMERGENCY, built first so one wait
        # on the database clock serves all of them.
        cls.race = cls._campus(graph=True)
        cls.race_h = cls._claimed(cls.race)
        cls.between = cls._campus(graph=True)
        cls.between_h = {name: cls._claimed(cls.between,
                                            render=(name == "confirm"))
                         for name in ("control", "attempt", "reclaim",
                                      "confirm")}
        cls.calm = cls._campus(graph=True)
        cls.calm_h = cls._claimed(cls.calm)
        cls.clocks = cls._campus(graph=True)
        cls.clocks_h = cls._claimed(cls.clocks)
        campuses = [cls.race, cls.between, cls.calm, cls.clocks]
        end = time.monotonic() + 240
        while time.monotonic() < end:
            if cls.conn.execute(
                    "SELECT clock_timestamp() > max(created_at) "
                    "+ interval '125 seconds' FROM spine.event_staging "
                    "WHERE tenant_id = ANY(%s::uuid[]) "
                    "AND literal = 'redirect.handoff_progress' "
                    "AND payload->>'operation' = 'owner_claimed'",
                    (campuses,)).fetchone()[0]:
                break
            time.sleep(1)
        else:
            raise RuntimeError("FIXTURE: the claims never passed the cadence")

    @classmethod
    def tearDownClass(cls):
        for client in cls.sessions.values():
            client.close()
        for conn in cls.tconns.values():
            conn.close()
        cls.conn.close()

    # ── campuses and seats ───────────────────────────────────────────────
    @classmethod
    def _campus(cls, graph=False):
        tenant = str(uuid.uuid4())
        s = cls.conn
        s.execute("INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                  "synthetic) VALUES (%s,%s,'Fictional Sweep Campus',true)",
                  (tenant, "sweep-" + _letters()[:12]))
        if graph:
            for table in ("graph_releases", "graph_nodes", "graph_edges"):
                cols = [r[0] for r in s.execute(
                    "SELECT a.attname FROM pg_attribute a JOIN pg_class c "
                    "ON c.oid = a.attrelid WHERE c.relnamespace = "
                    "'spine'::regnamespace AND c.relname = %s AND a.attnum > 0 "
                    "AND NOT a.attisdropped AND a.attgenerated = '' "
                    "ORDER BY a.attnum", (table,)).fetchall()]
                names = ",".join(f'"{c}"' for c in cols)
                picked = ",".join("%s::uuid" if c == "tenant_id" else f'g."{c}"'
                                  for c in cols)
                s.execute(f"INSERT INTO spine.{table} ({names}) SELECT "
                          f"{picked} FROM spine.{table} g WHERE tenant_id = %s",
                          (tenant, SEED))
        for handle in (RIVERA, SECOND, D1, D2, ALICE):
            s.execute("INSERT INTO spine.operators (tenant_id, handle, "
                      "display_name, password_hash) VALUES (%s,%s,%s,"
                      "crypt(%s,gen_salt('bf')))", (tenant, handle, handle, PW))
        s.execute("INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
                  "VALUES (%s,%s)", (tenant, ONCALL))
        return tenant

    @classmethod
    def _use(cls, tenant):
        os.environ["SPINE_TENANT_ID"] = tenant

    @classmethod
    def _seat(cls, tenant, handle):
        cls._use(tenant)
        key = (tenant, handle)
        if key not in cls.sessions:
            client = cls.TestClient(cls.app, raise_server_exceptions=False)
            r = client.post("/api/console/session/login",
                            json={"handle": handle, "password": PW})
            if r.status_code != 200:
                raise RuntimeError(f"FIXTURE: {handle} could not sign in")
            cls.sessions[key] = client
        return cls.sessions[key]

    @classmethod
    def _tc(cls, tenant):
        """A superuser connection whose session sees `tenant`."""
        if tenant not in cls.tconns:
            conn = psycopg.connect(db_util.DSN, autocommit=True)
            conn.execute("SELECT set_config('app.tenant_id',%s,false)",
                         (tenant,))
            cls.tconns[tenant] = conn
        return cls.tconns[tenant]

    def _fresh(self, tenant, app=False):
        """A new connection for one sweep, closed when the test ends."""
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
        if app:
            conn.execute("SET ROLE spine_app")
        return conn

    # ── fixtures: one overdue card per arm ───────────────────────────────
    @classmethod
    def _claimed(cls, tenant, render=False):
        """A web danger report whose manual emergency episode `dean-rivera`
        has claimed: (card, episode). Rendered after the episode opens when
        asked, so the card is at `contact_attempted` (a handoff a seat can
        confirm)."""
        cls._use(tenant)
        anon = cls.TestClient(cls.app, raise_server_exceptions=False)
        r = anon.post("/api/reports", json={
            "content_text": "There is a fire near the fictional gym "
                            + _letters()})
        if r.status_code != 200 or r.json().get("emergency_redirect") is not True:
            raise RuntimeError("FIXTURE: no danger report")
        data = r.json()
        card = data["card_id"]
        with psycopg.connect(db_util.DSN, autocommit=True) as c:
            c.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
            with c.transaction():
                c.execute("SET LOCAL ROLE spine_app")
                c.execute("INSERT INTO spine.emergency_handoffs (tenant_id, "
                          "card_id) VALUES (%s,%s)", (tenant, card))
            episode, phase = c.execute(
                "SELECT episode_id::text, phase FROM spine.emergency_handoffs "
                "WHERE tenant_id = %s AND card_id = %s",
                (tenant, card)).fetchone()
        if phase != "manual_required":
            raise RuntimeError(f"FIXTURE: the episode is {phase}")
        if render:
            rendered = anon.post(
                f"/api/reports/{data['report_id']}/deflection-rendered",
                json={"render_token": data["render_token"]})
            if rendered.status_code != 200:
                raise RuntimeError("FIXTURE: the render was refused")
        anon.close()
        claim = cls._seat(tenant, RIVERA).post(
            f"/api/console/emergency-handoffs/{episode}/claim",
            json={"request_id": str(uuid.uuid4()),
                  "reason": "Fictional on-call takes the web report."})
        if claim.status_code != 200:
            raise RuntimeError("FIXTURE: the claim was refused")
        return card, episode

    def _waiting(self, tenant, base="received", minutes=300):
        return str(self._tc(tenant).execute(
            "INSERT INTO spine.cards (tenant_id, base, created_at) VALUES "
            "(%s,%s, now() - make_interval(mins => %s)) RETURNING card_id",
            (tenant, base, minutes)).fetchone()[0])

    def _active(self, tenant, minutes=0):
        return str(self._tc(tenant).execute(
            "INSERT INTO spine.cards (tenant_id, base, resolve, protect, "
            "overlay, created_at) VALUES (%s,'active','owner_assigned',"
            "'impact_assessing','none', now() - make_interval(mins => %s)) "
            "RETURNING card_id", (tenant, minutes)).fetchone()[0])

    def _draft(self, tenant, card, urgency="urgent", minutes=45):
        self._tc(tenant).execute(
            "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx) "
            "VALUES (%s,%s,0) ON CONFLICT DO NOTHING", (tenant, card))
        return str(self._tc(tenant).execute(
            "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, "
            "owner_ref, urgency, created_at) VALUES (%s,%s,0,'ops-lead',%s, "
            "now() - make_interval(mins => %s)) RETURNING notice_id",
            (tenant, card, urgency, minutes)).fetchone()[0])

    def _drafted(self, tenant):
        card = self._active(tenant)
        return card, self._draft(tenant, card)

    def _assigned(self, tenant, card=None):
        """An assignment to Alice whose own ack clock ran out ten minutes
        ago: (card, assignment)."""
        card = card or self._active(tenant)
        r = self._seat(tenant, D1).post(
            f"/api/console/cards/{card}/assign",
            json={"assignee_ref": ALICE, "ack_minutes": 30})
        self.assertEqual(r.status_code, 200, r.text)
        assignment = r.json()["assignment_id"]
        self._tc(tenant).execute(
            "UPDATE spine.assignment_states SET assigned_at = now() - "
            "interval '40 minutes', ack_deadline = now() - interval "
            "'10 minutes' WHERE tenant_id = %s AND assignment_id = %s",
            (tenant, assignment))
        return card, assignment

    def _routed(self, tenant):
        """Routed to an owner five hours ago and assigned to nobody."""
        return self._active(tenant, minutes=300)

    # ── reads ────────────────────────────────────────────────────────────
    def _tasks(self, card):
        return sorted(r[0] for r in self.conn.execute(
            "SELECT kind FROM spine.escalation_tasks WHERE card_id = %s "
            "AND resolved_at IS NULL", (card,)).fetchall())

    def _all_tasks(self, card):
        return self.conn.execute(
            "SELECT count(*) FROM spine.escalation_tasks WHERE card_id = %s",
            (card,)).fetchone()[0]

    def _seals(self, card):
        return [p for (p,) in self.conn.execute(
            "SELECT payload FROM spine.event_staging WHERE card_id = %s AND "
            "literal = ANY(%s) ORDER BY staging_seq",
            (card, list(STALE_SEALS))).fetchall()]

    def _base_and_flag(self, card):
        return self.conn.execute(
            "SELECT base, stale_pending FROM spine.cards WHERE card_id = %s",
            (card,)).fetchone()

    def _nothing_written(self, card, why):
        self.assertEqual(
            (self._all_tasks(card), self._seals(card),
             self._base_and_flag(card)[1]), (0, [], False),
            f"{why}: the sweep wrote a task, a seal or the flag on it")

    def _one_open(self, card, kind):
        self.assertEqual(self._tasks(card), [kind], card)
        self.assertEqual(len(self._seals(card)), 1, card)
        self.assertTrue(self._base_and_flag(card)[1], card)

    def _policy(self, key):
        return self.conn.execute(
            "SELECT value FROM spine.send_policy WHERE policy_key = %s "
            "ORDER BY version DESC LIMIT 1", (key,)).fetchone()[0]

    def _deadlocks(self):
        with psycopg.connect(db_util.DSN, autocommit=True) as c:
            c.execute("SELECT pg_stat_clear_snapshot()")
            return c.execute(
                "SELECT deadlocks FROM pg_stat_database WHERE datname = "
                "current_database()").fetchone()[0]

    def _wait_blocked(self, waiter, blocker):
        with psycopg.connect(db_util.DSN, autocommit=True) as w:
            end = time.monotonic() + 20
            while time.monotonic() < end:
                if w.execute("SELECT %s = ANY(pg_blocking_pids(%s))",
                             (blocker, waiter)).fetchone()[0]:
                    return
                time.sleep(0.05)
        self.fail(f"backend {waiter} was never blocked by {blocker}: the "
                  "interleaving was not forced and this proves nothing")

    def _wait_gone(self, pids):
        pids = [p for p in pids if p is not None]
        with psycopg.connect(db_util.DSN, autocommit=True) as w:
            end = time.monotonic() + 20
            while time.monotonic() < end:
                if not w.execute("SELECT count(*) FROM pg_stat_activity "
                                 "WHERE pid = ANY(%s)", (pids,)).fetchone()[0]:
                    return
                time.sleep(0.05)
        self.fail(f"backends {pids} never exited")

    @staticmethod
    def _thread(fn):
        out = {}

        def run():
            try:
                out["r"] = fn()
            except BaseException as exc:  # reported, never swallowed
                out["error"] = exc
        t = threading.Thread(target=run)
        t.start()
        return t, out

    def _joined(self, t, out):
        t.join(90)
        self.assertFalse(t.is_alive(), "an act hung")
        if "error" in out:
            raise out["error"]
        return out["r"]

    @contextmanager
    def _between(self, acts):
        """Runs `acts[card]()` when the sweep reaches that card, after the
        arm's read and before its write: the act commits on its own
        connection, so the write meets a card that has moved."""
        real = escalation.open_task
        calls = []

        def open_task(cur, **kw):
            calls.append(kw["card_id"])
            act = acts.pop(kw["card_id"], None)
            if act is not None:
                act()
            return real(cur, **kw)
        with mock.patch.object(escalation, "open_task", open_task):
            yield calls
        self.assertEqual(acts, {}, "the sweep never reached these cards")

    # ── 1. THE ISSUE'S ORDER, THROUGH THE WORKER'S BEAT ──────────────────
    def test_1_a_card_CLOSED_under_the_beats_sweep_starves_NOBODY_else(self):
        """The issue, from the receiving side. A seat's
        `POST /cards/{id}/not-campus` is parked after its card write; the
        beat (the application's role, after hours) is seen waiting on it
        inside the stale clock; then the seat commits. Two other cards wait in
        the same arm, and one overdue card waits in every other arm, the
        claimed and silent emergency among them. Afterwards a signed-in seat's
        `GET /stale` lists every other card's task, the same beat paged each,
        the closed card carries nothing, and the beat has no `stale` error.
        RED on main: the beat's `stale` error is the store's CheckViolation
        and the later arms opened nothing."""
        from packages.spine.route import apply as apply_mod
        from packages.spine.worker import beat
        t = self.race
        closing = self._waiting(t)
        others = [self._waiting(t), self._waiting(t)]
        approval, _ = self._drafted(t)
        ack, _ = self._assigned(t)
        routed = self._routed(t)
        handoff, _ = self.race_h
        park, reached = _Park(), threading.Event()
        real_write, real_open = apply_mod._write, escalation.open_task

        def write(cur, *a, **kw):
            real_write(cur, *a, **kw)
            if str(a[1]) == closing:
                park.park(cur.connection)

        def open_task(cur, **kw):
            if kw["card_id"] == closing:
                reached.set()
            return real_open(cur, **kw)
        worker_conn = self._fresh(t, app=True)
        worker_pid = worker_conn.info.backend_pid
        self.assertEqual(worker_conn.execute(
            "SELECT current_user").fetchone()[0], "spine_app")
        seat = self._seat(t, D1)
        with mock.patch.object(apply_mod, "_write", write), \
                mock.patch.object(escalation, "open_task", open_task):
            try:
                dt, dout = self._thread(lambda: seat.post(
                    f"/api/console/cards/{closing}/not-campus",
                    json={"reason": "Fictional: a neighbour's matter."}))
                self.assertTrue(park.reached.wait(30), "the close never parked")
                bt, bout = self._thread(lambda: beat(
                    worker_conn, tenant_id=t, window_at=AFTER_HOURS))
                self.assertTrue(reached.wait(60), "the sweep never reached "
                                "the closing card")
                self._wait_blocked(worker_pid, park.pid)
            finally:
                park.release.set()
            closed = self._joined(dt, dout)
            out = self._joined(bt, bout)
        self.assertEqual(closed.status_code, 200, closed.text)
        self.assertNotIn("stale", out["errors"],
                         "one closed card stopped the clock for everybody")
        self.assertEqual(out["stale"], _opened(
            notice_tasks=1, card_tasks=2, ack_tasks=1, routed_tasks=1,
            handoff_tasks=1))
        listed = self._seat(t, D1).get("/api/console/stale")
        self.assertEqual(listed.status_code, 200, listed.text)
        tasks = listed.json()["tasks"]
        self.assertEqual(
            sorted((x["card_id"], x["kind"]) for x in tasks),
            sorted([(others[0], "card_waiting_received"),
                    (others[1], "card_waiting_received"),
                    (approval, "notice_draft"), (ack, "assignment_ack"),
                    (routed, "card_waiting_owner_assigned"),
                    (handoff, "handoff_unconfirmed")]))
        for task in tasks:
            self.assertEqual(self.conn.execute(
                "SELECT count(*) FROM spine.pages WHERE tenant_id = %s AND "
                "subject_kind = 'escalation_task' AND subject_id = %s",
                (t, task["task_id"])).fetchone()[0], 1,
                f"the beat's page lane did not page {task['kind']}")
        self.assertEqual(self._base_and_flag(closing),
                         ("closed_not_campus", False))
        self._nothing_written(closing, "the closed card")

    # ── 2. THE OTHER ORDER: THE SWEEP HOLDS THE CARD ─────────────────────
    def test_2_a_close_that_WAITS_behind_the_sweep_is_REFUSED_and_the_task_stands(self):
        """The sweep has opened its task and holds the card; the seat's
        not-campus close is seen waiting on it. Released, the sweep commits,
        and the close answers 409 with the floor's own sentence, whole: the
        task stands, the card is still `received`, no deadlock."""
        from packages.spine.api import console_api
        t = self._campus()
        held, other = self._waiting(t), self._waiting(t)
        park = _Park()
        real_open, real_dispose = escalation.open_task, console_api.dispose_not_campus
        entered, door = threading.Event(), {}

        def open_task(cur, **kw):
            task = real_open(cur, **kw)
            if kw["card_id"] == held:
                park.park(cur.connection)
            return task

        def dispose(conn, **kw):
            door["pid"] = conn.info.backend_pid
            entered.set()
            return real_dispose(conn, **kw)
        before = self._deadlocks()
        sweep_conn = self._fresh(t)
        seat = self._seat(t, D1)
        with mock.patch.object(escalation, "open_task", open_task), \
                mock.patch.object(console_api, "dispose_not_campus", dispose):
            try:
                st, sout = self._thread(lambda: escalation.sweep_stale(
                    sweep_conn, tenant_id=t))
                self.assertTrue(park.reached.wait(30), "the sweep never parked")
                dt, dout = self._thread(lambda: seat.post(
                    f"/api/console/cards/{held}/not-campus",
                    json={"reason": "Fictional: a neighbour's matter."}))
                self.assertTrue(entered.wait(30))
                self._wait_blocked(door["pid"], park.pid)
            finally:
                park.release.set()
            swept = self._joined(st, sout)
            refused = self._joined(dt, dout)
        sweep_conn.close()
        self._wait_gone([park.pid, door.get("pid")])
        self.assertEqual(self._deadlocks(), before, "a deadlock was counted")
        self.assertEqual((refused.status_code, refused.json()["detail"]),
                         (409, DOOR_SENTENCE))
        self.assertEqual(swept, _opened(card_tasks=2))
        self.assertEqual(self._base_and_flag(held), ("received", True))
        self._one_open(held, "card_waiting_received")
        self._one_open(other, "card_waiting_received")

    # ── 3. A CLOSE INTO EVERY TERMINAL BASE THE STORE NAMES ──────────────
    def test_3_a_close_into_EVERY_terminal_base_between_read_and_write_is_skipped(self):
        """A table over the bases 0115's `stale_blocks_terminals` declares,
        READ from `pg_constraint`: each row names the act that closes a card
        into that base, and a base with no row fails the table. Each act runs
        between its arm's read and its write; the closed card carries nothing,
        and a second card in the same arm opens. One sweep, no failure.
        RED on main: the first close raises CheckViolation out of the sweep."""
        from packages.spine.route.apply import commit_action
        definition = self.conn.execute(
            "SELECT pg_get_constraintdef(oid) FROM pg_constraint WHERE "
            "conname = 'stale_blocks_terminals' AND conrelid = "
            "'spine.cards'::regclass").fetchone()[0]
        bases = re.findall(r"'(\w+)'::text", definition)
        self.assertTrue(bases, definition)
        t = self._campus()
        tc = self._tc(t)
        actor = {"_actor": {"type": "human", "ref": D1}}

        def waiting():
            return self._waiting(t)

        def ack_on(resolve, protect, base="active"):
            card, _ = self._assigned(t)
            tc.execute(
                "UPDATE spine.cards SET base = %s, resolve = %s, protect = %s "
                "WHERE card_id = %s", (base, resolve, protect, card))
            return card

        def engine(action):
            return lambda card: commit_action(tc, t, card, action, actor)

        def not_campus(card):
            r = self._seat(t, D1).post(
                f"/api/console/cards/{card}/not-campus",
                json={"reason": "Fictional: a neighbour's matter."})
            self.assertEqual(r.status_code, 200, r.text)
        acts = {
            "closed_not_campus": (waiting, not_campus),
            "merged": (waiting, engine("merge")),
            "resolved": (lambda: ack_on("verified_resolved",
                                        "protect_complete",
                                        "resolved_pending_proof"),
                         engine("seal_proof")),
            "closed_unverified": (lambda: ack_on("work_done",
                                                 "protect_complete"),
                                  engine("close_unverified")),
        }
        self.assertEqual(sorted(acts), sorted(bases),
                         "a terminal base the store declares has no row here")
        closing = {base: make() for base, (make, _) in acts.items()}
        stay_waiting = self._waiting(t)
        stay_ack, _ = self._assigned(t)
        with self._between({card: (lambda c=card, b=base: acts[b][1](c))
                            for base, card in closing.items()}):
            swept = escalation.sweep_stale(self._fresh(t), tenant_id=t)
        self.assertEqual(swept, _opened(card_tasks=1, ack_tasks=1))
        for base, card in closing.items():
            self.assertEqual(self._base_and_flag(card)[0], base)
            self._nothing_written(card, f"closed into {base}")
        self._one_open(stay_waiting, "card_waiting_received")
        self._one_open(stay_ack, "assignment_ack")

    # ── 4. A CARD MOVED TO ANOTHER WAITING BASE ──────────────────────────
    def test_4_a_card_MOVED_to_another_waiting_base_opens_under_its_NEW_kind_next_beat(self):
        """A table over `_CARD_WAITING_BASES`, imported: for each base one
        card moves to the next base between the read and the write, and one
        stays. This beat the mover gets nothing (its kind names a base it
        left), the stayer its own kind; the next beat the mover opens under
        its new base's kind with that base in its seal.
        RED on main: the mover is escalated as waiting in the base it left."""
        bases = escalation._CARD_WAITING_BASES
        t = self._campus()
        moving = {b: self._waiting(t, b) for b in bases}
        staying = {b: self._waiting(t, b) for b in bases}
        nxt = {b: bases[(i + 1) % len(bases)] for i, b in enumerate(bases)}

        def move(card, to):
            self._tc(t).execute("UPDATE spine.cards SET base = %s WHERE "
                              "card_id = %s", (to, card))
        with self._between({moving[b]: (lambda c=moving[b], to=nxt[b]:
                                        move(c, to)) for b in bases}):
            first = escalation.sweep_stale(self._fresh(t), tenant_id=t)
        self.assertEqual(first, _opened(card_tasks=len(bases)))
        for b in bases:
            self._nothing_written(moving[b], f"moved from {b} to {nxt[b]}")
            self._one_open(staying[b], f"card_waiting_{b}")
            self.assertEqual(self._seals(staying[b])[0]["base"], b)
        second = escalation.sweep_stale(self._fresh(t), tenant_id=t)
        self.assertEqual(second, _opened(card_tasks=len(bases)))
        for b in bases:
            self._one_open(moving[b], f"card_waiting_{nxt[b]}")
            self.assertEqual(self._seals(moving[b])[0]["base"], nxt[b])

    # ── 5. EACH ARM'S OWN PREDICATE, FALSIFIED IN BETWEEN ────────────────
    def test_5_an_act_that_ENDS_the_wait_between_read_and_write_is_never_escalated(self):
        """Between each arm's read and its write a named human ends the wait,
        through the act's own route: a draft refused (the seat's No), the
        assignee's own acknowledgment, an acknowledgment on her behalf, an
        assignment made, a new recorded attempt, a re-claim by another seat,
        the handoff confirmed. Nothing is written for any of them, and the
        control card of each arm opens.
        RED on main: each of the seven is escalated as still waiting."""
        t = self.between
        refused, refused_notice = self._drafted(t)
        n_control, _ = self._drafted(t)
        direct, a_direct = self._assigned(t)
        proxy, a_proxy = self._assigned(t)
        k_control, _ = self._assigned(t)
        to_assign, r_control = self._routed(t), self._routed(t)
        h = {name: card for name, (card, _) in self.between_h.items()}
        episode = self.between_h["reclaim"][1]
        answers = {}

        def post(handle, path, body, name):
            answers[name] = self._seat(t, handle).post(path, json=body)

        def reclaim():
            self._tc(t).execute("UPDATE spine.operators SET active = false "
                              "WHERE tenant_id = %s AND handle = %s",
                              (t, RIVERA))
            try:
                post(SECOND, f"/api/console/emergency-handoffs/{episode}/claim",
                     {"request_id": str(uuid.uuid4()),
                      "reason": "Fictional second seat takes it over."},
                     "reclaim")
            finally:
                self._tc(t).execute("UPDATE spine.operators SET active = true "
                                  "WHERE tenant_id = %s AND handle = %s",
                                  (t, RIVERA))
        acts = {
            refused: lambda: post(D1, f"/api/console/notices/{refused_notice}"
                                  "/reject", {"reason": "Fictional: not this "
                                              "one."}, "reject"),
            direct: lambda: post(ALICE, f"/api/console/assignments/{a_direct}"
                                 "/acknowledge", {}, "acknowledge"),
            proxy: lambda: post(D2, f"/api/console/assignments/{a_proxy}"
                                "/acknowledge-on-behalf",
                                {"reason": "Fictional: she radioed in."},
                                "on behalf"),
            to_assign: lambda: post(D1, f"/api/console/cards/{to_assign}"
                                    "/assign", {"assignee_ref": ALICE,
                                                "ack_minutes": 30}, "assign"),
            h["attempt"]: lambda: post(RIVERA, f"/api/console/cards/"
                                       f"{h['attempt']}/contact-attempted",
                                       {"reason": "Fictional: called the "
                                                  "desk again."}, "attempt"),
            h["reclaim"]: reclaim,
            h["confirm"]: lambda: post(RIVERA, f"/api/console/cards/"
                                       f"{h['confirm']}/handoff-confirmed",
                                       {"reason": "Fictional: the desk took "
                                                  "the call."}, "confirm"),
        }
        with self._between(acts):
            swept = escalation.sweep_stale(self._fresh(t), tenant_id=t)
        self.assertEqual({k: v.status_code for k, v in answers.items()},
                         dict.fromkeys(("reject", "acknowledge", "on behalf",
                                        "assign", "attempt", "reclaim",
                                        "confirm"), 200),
                         {k: v.text[:200] for k, v in answers.items()})
        for card, why in ((refused, "a refused draft"),
                          (direct, "an acknowledged assignment"),
                          (proxy, "an assignment acknowledged on her behalf"),
                          (to_assign, "a routed card just assigned"),
                          (h["attempt"], "a handoff with a new attempt"),
                          (h["reclaim"], "a re-claimed handoff"),
                          (h["confirm"], "a confirmed handoff")):
            self._nothing_written(card, why)
        self.assertEqual(swept, _opened(notice_tasks=1, ack_tasks=1,
                                        routed_tasks=1, handoff_tasks=1))
        self._one_open(n_control, "notice_draft")
        self._one_open(k_control, "assignment_ack")
        self._one_open(r_control, "card_waiting_owner_assigned")
        self._one_open(h["control"], "handoff_unconfirmed")

    # ── 6. WITH NO RACE, MAIN'S TASKS AND MAIN'S PAYLOADS ────────────────
    def test_6_with_no_race_every_arm_opens_ONE_task_with_mains_whole_payload(self):
        """Every arm opens its task with main's payload, every key and value
        (the approval arm over two drafts, the routed arm on both clocks);
        a second sweep opens nothing; a named human's answer to the handoff's
        task is not undone by the next sweep. The handoff arm's re-check must
        not count the task its own transaction just opened."""
        t = self.calm
        approval = self._active(t)
        self._draft(t, approval, urgency="routine", minutes=300)
        self._draft(t, approval, urgency="urgent", minutes=45)
        waiting = self._waiting(t)
        ack, assignment = self._assigned(t)
        by_row = self._routed(t)
        sealed = self._active(t)
        self._tc(t).execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) VALUES (%s,%s,'route.resolved', jsonb_build_object("
            "'owner_ref','fictional-grounds','ack_deadline', "
            "now() - interval '10 minutes'))", (t, sealed))
        handoff, episode = self.calm_h
        swept = escalation.sweep_stale(self._fresh(t), tenant_id=t)
        self.assertEqual(swept, _opened(notice_tasks=1, card_tasks=1,
                                        ack_tasks=1, routed_tasks=2,
                                        handoff_tasks=1))
        ap, wa = (self._policy("approval_escalation"),
                  self._policy("waiting_card_escalation"))
        q = self.conn.execute

        def task(card):
            return str(q("SELECT task_id FROM spine.escalation_tasks WHERE "
                         "card_id = %s", (card,)).fetchone()[0])
        notice_id, oldest = q(
            "SELECT min(notice_id::text), min(created_at) FROM spine.notices "
            "WHERE card_id = %s", (approval,)).fetchone()
        born = q("SELECT created_at, created_at + make_interval(mins => %s) "
                 "FROM spine.cards WHERE card_id = %s",
                 (wa["minutes"], by_row)).fetchone()
        deadline = q("SELECT ack_deadline FROM spine.assignment_states WHERE "
                     "assignment_id = %s", (assignment,)).fetchone()[0]
        sealed_at = q("SELECT (payload->>'ack_deadline')::timestamptz FROM "
                      "spine.event_staging WHERE card_id = %s AND literal = "
                      "'route.resolved'", (sealed,)).fetchone()[0]
        claimed = q("SELECT max(created_at) FROM spine.event_staging WHERE "
                    "card_id = %s AND literal = 'redirect.handoff_progress' "
                    "AND payload->>'operation' = 'owner_claimed'",
                    (handoff,)).fetchone()[0]
        waiting_born = q("SELECT created_at FROM spine.cards WHERE card_id = "
                         "%s", (waiting,)).fetchone()[0]
        expected = {
            approval: {"notice_id": notice_id,
                       "clock_minutes": ap["urgent_minutes"],
                       "oldest_draft_at": oldest.isoformat(),
                       "kind": "notice_draft"},
            waiting: {"base": "received", "clock_minutes": wa["minutes"],
                      "card_created_at": waiting_born.isoformat(),
                      "kind": "card_waiting_received"},
            ack: {"assignment_id": assignment, "assignee": ALICE,
                  "ack_deadline": deadline.isoformat(),
                  "kind": "assignment_ack"},
            by_row: {"resolve": "owner_assigned", "card_id": by_row,
                     "clock": "waiting_card_escalation",
                     "clock_minutes": wa["minutes"],
                     "card_created_at": born[0].isoformat(),
                     "deadline": born[1].isoformat(),
                     "kind": "card_waiting_owner_assigned"},
            sealed: {"resolve": "owner_assigned", "card_id": sealed,
                     "clock": "ack_deadline",
                     "deadline": sealed_at.isoformat(),
                     "kind": "card_waiting_owner_assigned"},
            handoff: {"episode_id": episode,
                      "cadence_from": claimed.isoformat(),
                      "minutes_per_contact":
                          escalation.HANDOFF_MINUTES_PER_CONTACT,
                      "attempts_per_rung":
                          escalation.HANDOFF_ATTEMPTS_PER_RUNG,
                      "kind": "handoff_unconfirmed"},
        }
        for card, payload in expected.items():
            self.assertEqual(self._seals(card), [
                {**payload, "task_id": task(card), "_actor": ACTOR}])
            self.assertEqual(self._tasks(card), [payload["kind"]])
            self.assertTrue(self._base_and_flag(card)[1])
        self.assertEqual(escalation.sweep_stale(self._fresh(t), tenant_id=t),
                         _opened())
        answered = self._seat(t, RIVERA).post(
            f"/api/console/stale/{task(handoff)}/resolve",
            json={"reason": "Fictional: the on-call desk took the call-backs."})
        self.assertEqual(answered.status_code, 200, answered.text)
        self.assertEqual(escalation.sweep_stale(self._fresh(t), tenant_id=t),
                         _opened())
        self.assertEqual(self._all_tasks(handoff), 1,
                         "a named human's answer was undone by the next sweep")

    # ── 7. A SEAT ANSWERS WHILE THE SWEEP RE-OPENS THE SAME KIND ─────────
    def _answered_once(self, t):
        card = self._waiting(t)
        self.assertEqual(escalation.sweep_stale(self._fresh(t), tenant_id=t),
                         _opened(card_tasks=1))
        task = str(self.conn.execute(
            "SELECT task_id FROM spine.escalation_tasks WHERE card_id = %s",
            (card,)).fetchone()[0])
        return card, task

    def _end_state(self, card):
        return (self._tasks(card), self._all_tasks(card),
                self._base_and_flag(card)[1], len(self._seals(card)))

    def test_7a_the_ANSWER_holds_the_task_and_the_sweep_waits(self):
        """The seat's answer is parked after its card write (holding the task
        row and the card); the sweep re-opening the same kind is seen waiting
        on it. Released: no deadlock, the answer stands, ONE open task (the
        new one), the flag set, a second seal."""
        from packages.spine.api import console_api
        t = self._campus()
        card, task = self._answered_once(t)
        park = _Park()
        real_resolve = console_api.resolve_stale_task

        def resolve(conn, **kw):
            return real_resolve(_ParkedConn(
                conn, "UPDATE spine.cards c SET stale_pending = false", park,
                before=False), **kw)
        before = self._deadlocks()
        sweep_conn = self._fresh(t)
        sweep_pid = sweep_conn.info.backend_pid
        seat = self._seat(t, D1)
        with mock.patch.object(console_api, "resolve_stale_task", resolve):
            try:
                at, aout = self._thread(lambda: seat.post(
                    f"/api/console/stale/{task}/resolve",
                    json={"reason": "Fictional: the desk called the reporter."}))
                self.assertTrue(park.reached.wait(30), "the answer never parked")
                st, sout = self._thread(lambda: escalation.sweep_stale(
                    sweep_conn, tenant_id=t))
                self._wait_blocked(sweep_pid, park.pid)
            finally:
                park.release.set()
            answered = self._joined(at, aout)
            swept = self._joined(st, sout)
        sweep_conn.close()
        self._wait_gone([park.pid, sweep_pid])
        self.assertEqual(self._deadlocks(), before, "a deadlock was counted")
        self.assertEqual(answered.status_code, 200, answered.text)
        self.assertEqual(swept, _opened(card_tasks=1))
        self.assertEqual(self._end_state(card),
                         (["card_waiting_received"], 2, True, 2))

    def test_7b_the_SWEEP_reads_first_and_the_answer_commits_before_its_write(self):
        """The sweep has read the card and is parked before its write; the
        seat answers the open task to the end. Released, the sweep re-opens
        the same kind once: no deadlock, ONE open task, the flag set."""
        t = self._campus()
        card, task = self._answered_once(t)
        park = _Park()
        real_open = escalation.open_task

        def open_task(cur, **kw):
            if kw["card_id"] == card:
                park.park(cur.connection)
            return real_open(cur, **kw)
        before = self._deadlocks()
        sweep_conn = self._fresh(t)
        with mock.patch.object(escalation, "open_task", open_task):
            try:
                st, sout = self._thread(lambda: escalation.sweep_stale(
                    sweep_conn, tenant_id=t))
                self.assertTrue(park.reached.wait(30), "the sweep never parked")
                answered = self._seat(t, D1).post(
                    f"/api/console/stale/{task}/resolve",
                    json={"reason": "Fictional: the desk called the reporter."})
            finally:
                park.release.set()
            swept = self._joined(st, sout)
        sweep_conn.close()
        self._wait_gone([park.pid])
        self.assertEqual(self._deadlocks(), before, "a deadlock was counted")
        self.assertEqual(answered.status_code, 200, answered.text)
        self.assertEqual(swept, _opened(card_tasks=1))
        self.assertEqual(self._end_state(card),
                         (["card_waiting_received"], 2, True, 2))

    # ── 8. TWO SWEEPS AT ONCE ────────────────────────────────────────────
    def test_8_two_SWEEPS_at_once_open_each_task_ONCE(self):
        """The first sweep holds one card after its write; the second is seen
        waiting on it. Released: each card has one task and one seal, the two
        reports add up to the cards, neither sweep failed, no deadlock."""
        t = self._campus()
        cards = [self._waiting(t) for _ in range(3)]
        park = _Park()
        real_open = escalation.open_task

        def open_task(cur, **kw):
            task = real_open(cur, **kw)
            if kw["card_id"] == cards[0]:
                park.park(cur.connection)
            return task
        before = self._deadlocks()
        one, two = self._fresh(t), self._fresh(t)
        with mock.patch.object(escalation, "open_task", open_task):
            try:
                at, aout = self._thread(lambda: escalation.sweep_stale(
                    one, tenant_id=t))
                self.assertTrue(park.reached.wait(30))
                bt, bout = self._thread(lambda: escalation.sweep_stale(
                    two, tenant_id=t))
                self._wait_blocked(two.info.backend_pid, park.pid)
            finally:
                park.release.set()
            first, second = self._joined(at, aout), self._joined(bt, bout)
        one.close()
        two.close()
        self._wait_gone([park.pid])
        self.assertEqual(self._deadlocks(), before)
        self.assertEqual(first["card_tasks"] + second["card_tasks"], 3)
        for card in cards:
            self._one_open(card, "card_waiting_received")

    # ── 9. A CARD THAT FAILS ANOTHER WAY ─────────────────────────────────
    def test_9a_another_CONSTRAINT_and_a_statement_TIMEOUT_fail_ONE_card_each(self):
        """One card meets another constraint (a fixture CHECK on the task
        table), one waits on a lock past the session's statement timeout.
        Both are failures, not skips: the others open, and the sweep raises
        its partial report naming both cards and counting each type, its
        sentence whole and free of any exception's text."""
        t = self._campus()
        refused, timed_out, fine = (self._waiting(t), self._waiting(t),
                                    self._waiting(t))
        ack, _ = self._assigned(t)
        self.conn.execute(
            "ALTER TABLE spine.escalation_tasks ADD CONSTRAINT "
            "fictional_refuses_one_card CHECK (card_id IS DISTINCT FROM "
            f"'{refused}'::uuid) NOT VALID")
        self.addCleanup(self.conn.execute,
                        "ALTER TABLE spine.escalation_tasks DROP CONSTRAINT "
                        "fictional_refuses_one_card")
        holder = psycopg.connect(db_util.DSN)
        self.addCleanup(holder.close)
        holder.execute("SELECT 1 FROM spine.cards WHERE card_id = %s "
                       "FOR NO KEY UPDATE", (timed_out,))
        conn = self._fresh(t)
        conn.execute("SET statement_timeout = '1500ms'")
        try:
            with self.assertRaises(escalation.StaleSweepPartial) as caught:
                escalation.sweep_stale(conn, tenant_id=t)
        finally:
            holder.rollback()
        ids = sorted([refused, timed_out])
        self.assertEqual(caught.exception.report, {
            **_opened(card_tasks=1, ack_tasks=1),
            "failed": {"CheckViolation": 1, "QueryCanceled": 1},
            "failed_arms": [], "failed_cards": ids})
        self.assertEqual(str(caught.exception), (
            "2 failure(s) stopped part of the stale sweep this beat "
            "(CheckViolation 1, QueryCanceled 1). Arm(s) that could not run: "
            f"none. Card(s) that could not be escalated: {ids[0]}, {ids[1]}. "
            "Opened this beat: 0 notice, 1 waiting-card, 1 acknowledgment, "
            "0 routed and 0 handoff task(s)."))
        for card in ids:
            self._nothing_written(card, "a failed card")
        self._one_open(fine, "card_waiting_received")
        self._one_open(ack, "assignment_ack")

    def test_9b_a_DEADLOCK_on_one_card_fails_that_card_alone(self):
        """A real deadlock: the sweep's task insert is held by a transaction
        that also holds the card, and the sweep's card write then closes the
        cycle; the database aborts the sweep's side (its detector runs first).
        The other card opens; the partial report counts DeadlockDetected and
        names the card."""
        t = self._campus()
        locked, fine = self._waiting(t), self._waiting(t)
        park = _Park()
        real_open = escalation.open_task

        def open_task(cur, **kw):
            if kw["card_id"] == locked:
                cur = _ParkedCursor(cur, "UPDATE spine.cards SET stale_pending",
                                    park)
            return real_open(cur, **kw)
        sweep_conn = self._fresh(t)
        sweep_conn.execute("SET deadlock_timeout = '100ms'")
        holder = psycopg.connect(db_util.DSN)
        self.addCleanup(holder.close)
        holder.execute("SET deadlock_timeout = '60s'")
        with mock.patch.object(escalation, "open_task", open_task):
            try:
                st, sout = self._thread(lambda: escalation.sweep_stale(
                    sweep_conn, tenant_id=t))
                self.assertTrue(park.reached.wait(30))
                holder.execute("SELECT 1 FROM spine.cards WHERE card_id = %s "
                               "FOR NO KEY UPDATE", (locked,))
                ht, hout = self._thread(lambda: holder.execute(
                    "INSERT INTO spine.escalation_tasks (tenant_id, card_id, "
                    "kind) VALUES (%s,%s,'card_waiting_received') ON CONFLICT "
                    "(tenant_id, card_id, kind) WHERE resolved_at IS NULL "
                    "DO NOTHING", (t, locked)))
                self._wait_blocked(holder.info.backend_pid, park.pid)
            finally:
                park.release.set()
            self._joined(ht, hout)
            holder.rollback()
            with self.assertRaises(escalation.StaleSweepPartial) as caught:
                self._joined(st, sout)
        self.assertEqual(caught.exception.report, {
            **_opened(card_tasks=1), "failed": {"DeadlockDetected": 1},
            "failed_arms": [], "failed_cards": [locked]})
        self.assertEqual(str(caught.exception), (
            "1 failure(s) stopped part of the stale sweep this beat "
            "(DeadlockDetected 1). Arm(s) that could not run: none. Card(s) "
            f"that could not be escalated: {locked}. Opened this beat: 0 "
            "notice, 1 waiting-card, 0 acknowledgment, 0 routed and 0 "
            "handoff task(s)."))
        self._nothing_written(locked, "the deadlocked card")
        self._one_open(fine, "card_waiting_received")

    # ── 10. MORE FAILING CARDS THAN THE SENTENCE NAMES ───────────────────
    def test_10_more_failing_cards_than_the_sentence_NAMES_are_all_in_the_report(self):
        """Two more cards fail than the sentence names: the sentence names the
        first by id and says how many more; the report carries every id."""
        bound = escalation._NAMED_IN_SENTENCE
        t = self._campus()
        failing = sorted(self._waiting(t) for _ in range(bound + 2))
        fine = self._waiting(t)
        listed = ",".join(f"'{c}'::uuid" for c in failing)
        self.conn.execute(
            "ALTER TABLE spine.escalation_tasks ADD CONSTRAINT "
            "fictional_refuses_many_cards CHECK (card_id IS NULL OR card_id "
            f"NOT IN ({listed})) NOT VALID")
        self.addCleanup(self.conn.execute,
                        "ALTER TABLE spine.escalation_tasks DROP CONSTRAINT "
                        "fictional_refuses_many_cards")
        with self.assertRaises(escalation.StaleSweepPartial) as caught:
            escalation.sweep_stale(self._fresh(t), tenant_id=t)
        self.assertEqual(caught.exception.report, {
            **_opened(card_tasks=1), "failed": {"CheckViolation": bound + 2},
            "failed_arms": [], "failed_cards": failing})
        self.assertEqual(str(caught.exception), (
            f"{bound + 2} failure(s) stopped part of the stale sweep this beat "
            f"(CheckViolation {bound + 2}). Arm(s) that could not run: none. "
            "Card(s) that could not be escalated: "
            + ", ".join(failing[:bound])
            + " and 2 more (every id is in the report). Opened this beat: 0 "
            "notice, 1 waiting-card, 0 acknowledgment, 0 routed and 0 handoff "
            "task(s)."))
        self._one_open(fine, "card_waiting_received")

    # ── 11. A CLOSED CONNECTION IS THE WORLD, NOT A CARD ─────────────────
    def test_11_a_connection_CLOSED_mid_arm_is_reraised_and_nothing_more_tried(self):
        """The sweep's backend is terminated (a) as the sweep reaches its
        first card and (b) after the tenancy guard, before the first arm
        reads. Each time the sweep raises `OperationalError` at once, never
        its partial report, and opens no further transaction on the dead
        connection: no other card, no other arm."""
        t = self._campus()
        cards = [self._waiting(t), self._waiting(t)]
        real_open, real_guard = escalation.open_task, escalation.assert_session_tenant

        class Counting:
            """The sweep's connection, counting the transactions it opens."""

            def __init__(self, conn):
                self._conn, self.opened = conn, 0

            def __getattr__(self, name):
                return getattr(self._conn, name)

            def transaction(self, *a, **kw):
                self.opened += 1
                return self._conn.transaction(*a, **kw)

        def kill(conn):
            pid = conn.info.backend_pid
            self.conn.execute("SELECT pg_terminate_backend(%s)", (pid,))
            self._wait_gone([pid])
        for leg in ("at the first card", "before the first arm reads"):
            with self.subTest(leg=leg):
                conn = Counting(self._fresh(t))
                at_kill = []

                def open_task(cur, **kw):
                    if leg == "at the first card" and not at_kill:
                        kill(conn)
                        at_kill.append(conn.opened)
                    return real_open(cur, **kw)

                def guard(cur, tenant_id):
                    real_guard(cur, tenant_id)
                    if leg == "before the first arm reads":
                        kill(conn)
                        at_kill.append(conn.opened)
                with mock.patch.object(escalation, "open_task", open_task), \
                        mock.patch.object(escalation, "assert_session_tenant",
                                          guard):
                    with self.assertRaises(psycopg.OperationalError) as caught:
                        escalation.sweep_stale(conn, tenant_id=t)
                self.assertNotIsInstance(caught.exception,
                                         escalation.StaleSweepPartial)
                self.assertTrue(conn.closed)
                self.assertEqual(len(at_kill), 1, "FIXTURE: never killed")
                # the transaction it died in (or, before any arm, the first
                # arm's), and not one more
                self.assertEqual(conn.opened, at_kill[0] + (
                    0 if leg == "at the first card" else 1),
                    "the sweep went on over a dead connection")
                for card in cards:
                    self._nothing_written(card, "a card on a dead connection")

    # ── 12. ONE ARM'S STATEMENT FAILS: EVERY OTHER ARM RUNS ──────────────
    def test_12_one_arms_statement_failing_STOPS_NO_OTHER_ARM(self):
        """A table over every arm the product declares (`STALE_ARMS`): each
        row makes that one arm's statement fail (for this row only, its own
        text with its first relation renamed to one that does not exist), and
        the four other arms, the claimed emergency's among them, open their
        tasks; the partial report names exactly that arm. Each row runs in a
        transaction that is rolled back. (The statements are module
        constants since this change, so this table has no run on main; test
        13 is the red witness there.) (A table lock was tried first and refused as a witness: the card
        write's commit-time checks read the same tables, so it stalled every
        arm, not one.)"""
        statements = {"approval": "_APPROVAL_DUE",
                      "waiting_card": "_WAITING_DUE",
                      "assignment_ack": "_ACK_DUE",
                      "routed_unassigned": "_ROUTED_DUE",
                      "handoff_unconfirmed": "_HANDOFF_DUE"}
        self.assertEqual(sorted(statements), sorted(escalation.STALE_ARMS),
                         "an arm the sweep declares has no row here")
        t = self.clocks
        cards = self._one_per_arm(t)
        for arm, constant in statements.items():
            ran = [a for a in escalation.STALE_ARMS if a != arm]
            with self.subTest(arm=arm):
                conn = psycopg.connect(db_util.DSN)
                caught = None
                try:
                    conn.execute("SELECT set_config('app.tenant_id',%s,"
                                 "false)", (t,))
                    broken = getattr(escalation, constant).replace(
                        "FROM spine.", "FROM spine.fictional_missing_", 1)
                    with mock.patch.object(escalation, constant, broken):
                        try:
                            escalation.sweep_stale(conn, tenant_id=t)
                        except Exception as exc:  # noqa: BLE001 — judged below
                            caught = exc
                    for other, (card, kind) in cards.items():
                        self.assertEqual(self._tasks_in(conn, card),
                                         [kind] if other in ran else [],
                                         f"{arm} failed: the {other} arm")
                    self.assertIsInstance(caught,
                                          escalation.StaleSweepPartial)
                    self.assertEqual(caught.report, {
                        **self._expected_counts(ran),
                        "failed": {"UndefinedTable": 1},
                        "failed_arms": [arm], "failed_cards": []})
                    self.assertEqual(str(caught), (
                        "1 failure(s) stopped part of the stale sweep this "
                        "beat (UndefinedTable 1). Arm(s) that could not run: "
                        f"{arm}. Card(s) that could not be escalated: none. "
                        "Opened this beat: " + self._opened_words(ran) + "."))
                finally:
                    conn.rollback()
                    conn.close()

    def _one_per_arm(self, t):
        """One overdue card per arm on the `clocks` campus (built once)."""
        if not hasattr(type(self), "_clock_cards"):
            approval, _ = self._drafted(t)
            ack, _ = self._assigned(t)
            type(self)._clock_cards = {
                "approval": (approval, "notice_draft"),
                "waiting_card": (self._waiting(t), "card_waiting_received"),
                "assignment_ack": (ack, "assignment_ack"),
                "routed_unassigned": (self._routed(t),
                                      "card_waiting_owner_assigned"),
                "handoff_unconfirmed": (self.clocks_h[0],
                                        "handoff_unconfirmed"),
            }
        return type(self)._clock_cards

    @staticmethod
    def _expected_counts(ran):
        keys = dict(zip(escalation.STALE_ARMS, COUNTS))
        return _opened(**{keys[a]: 1 for a in ran})

    def _opened_words(self, ran):
        o = self._expected_counts(ran)
        return (f"{o['notice_tasks']} notice, {o['card_tasks']} waiting-card, "
                f"{o['ack_tasks']} acknowledgment, {o['routed_tasks']} routed "
                f"and {o['handoff_tasks']} handoff task(s)")

    @staticmethod
    def _tasks_in(conn, card):
        return sorted(r[0] for r in conn.execute(
            "SELECT kind FROM spine.escalation_tasks WHERE card_id = %s "
            "AND resolved_at IS NULL", (card,)).fetchall())

    # ── 13. A MISSING CLOCK ROW STOPS ONLY THE ARMS THAT READ IT ─────────
    def test_13_a_MISSING_clock_row_stops_ONLY_the_arms_that_read_it(self):
        """Decision 4. A table over the two clock rows the sweep reads: with
        a row deleted (in a transaction that is rolled back), the arms that
        read it are refused loudly before they write, and every other arm,
        the acknowledgment and the emergency handoff among them, opens its
        task. The beat names the arms it stopped as its `stale` error.
        RED on main: the missing row stops all five arms."""
        rows = (("approval_escalation", ("approval",)),
                ("waiting_card_escalation", ("waiting_card",
                                             "routed_unassigned")))
        t = self.clocks
        cards = self._one_per_arm(t)
        for key, failing in rows:
            ran = [a for a in escalation.STALE_ARMS if a not in failing]
            sentence = (
                f"{len(failing)} failure(s) stopped part of the stale sweep "
                f"this beat (LookupError {len(failing)}). Arm(s) that could "
                f"not run: {', '.join(failing)}. Card(s) that could not be "
                "escalated: none. Opened this beat: "
                + self._opened_words(ran) + ".")
            with self.subTest(key=key):
                conn = psycopg.connect(db_util.DSN)
                try:
                    conn.execute("SELECT set_config('app.tenant_id',%s,"
                                 "false)", (t,))
                    self.assertGreater(conn.execute(
                        "DELETE FROM spine.send_policy WHERE policy_key = %s",
                        (key,)).rowcount, 0)
                    caught = None
                    try:
                        escalation.sweep_stale(conn, tenant_id=t)
                    except Exception as exc:  # noqa: BLE001 — judged below
                        caught = exc
                    for arm, (card, kind) in cards.items():
                        self.assertEqual(
                            self._tasks_in(conn, card),
                            [kind] if arm in ran else [],
                            f"{key} missing: the {arm} arm")
                    self.assertIsInstance(caught,
                                          escalation.StaleSweepPartial)
                    self.assertEqual(caught.report, {
                        **self._expected_counts(ran),
                        "failed": {"LookupError": len(failing)},
                        "failed_arms": list(failing), "failed_cards": []})
                    self.assertEqual(str(caught), sentence)
                finally:
                    conn.rollback()
                    conn.close()
        # the beat, with the approval clock gone (rolled back after)
        from packages.spine.worker import beat
        failing = ("approval",)
        ran = [a for a in escalation.STALE_ARMS if a not in failing]
        conn = psycopg.connect(db_util.DSN)
        try:
            conn.execute("SELECT set_config('app.tenant_id',%s,false)", (t,))
            conn.execute("DELETE FROM spine.send_policy WHERE policy_key = "
                         "'approval_escalation'")
            out = beat(conn, tenant_id=t, window_at=AFTER_HOURS)
            self.assertEqual(out["errors"].get("stale"), (
                "StaleSweepPartial: 1 failure(s) stopped part of the stale "
                "sweep this beat (LookupError 1). Arm(s) that could not run: "
                "approval. Card(s) that could not be escalated: none. Opened "
                "this beat: " + self._opened_words(ran) + "."))
            for arm, (card, kind) in cards.items():
                self.assertEqual(self._tasks_in(conn, card),
                                 [kind] if arm in ran else [], arm)
        finally:
            conn.rollback()
            conn.close()

    # ── 14. ANOTHER CAMPUS IS NEVER READ OR LOCKED ───────────────────────
    def test_14_another_campus_card_is_never_READ_or_LOCKED(self):
        """Another campus has an overdue card in each arm, every one of them
        locked by an open transaction; this campus's sweep, on a one-second
        lock timeout, opens its own card and nothing else, with no failure."""
        mine, theirs = self._campus(), self._campus()
        own = self._waiting(mine)
        approval, _ = self._drafted(theirs)
        ack, _ = self._assigned(theirs)
        others = [self._waiting(theirs), approval, ack, self._routed(theirs)]
        holder = psycopg.connect(db_util.DSN)
        self.addCleanup(holder.close)
        holder.execute("SELECT 1 FROM spine.cards WHERE card_id = ANY("
                       "%s::uuid[]) FOR UPDATE", (others,))
        conn = self._fresh(mine)
        conn.execute("SET lock_timeout = '1s'")
        try:
            swept = escalation.sweep_stale(conn, tenant_id=mine)
        finally:
            holder.rollback()
        self.assertEqual(swept, _opened(card_tasks=1))
        self._one_open(own, "card_waiting_received")
        for card in others:
            self._nothing_written(card, "another campus's card")

    # ── 15. THE TENANCY GUARD STILL REFUSES THE WHOLE SWEEP ──────────────
    def test_15_the_TENANCY_guard_refuses_the_whole_sweep_before_any_read(self):
        """A session that sees one campus asked to sweep another: the guard's
        own refusal (`ValueError`), never a partial report, and nothing is
        written on either campus."""
        mine, theirs = self._campus(), self._campus()
        own, foreign = self._waiting(mine), self._waiting(theirs)
        with self.assertRaises(ValueError) as caught:
            escalation.sweep_stale(self._fresh(mine), tenant_id=theirs)
        self.assertNotIsInstance(caught.exception,
                                 escalation.StaleSweepPartial)
        for card in (own, foreign):
            self._nothing_written(card, "a refused sweep")


if __name__ == "__main__":
    unittest.main()
