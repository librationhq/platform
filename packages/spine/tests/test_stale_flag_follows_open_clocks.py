"""THE OPEN-ESCALATION FLAG FOLLOWS THE OPEN CLOCKS (issue #1095).

A card's `stale_pending` is what the operator's queue shows as "stale
escalation open", and what 0115's `stale_blocks_terminals` reads as the
store's own wall against closing the card before a named human answered. The
rule these witnesses hold, in both directions: after every commit, a card's
`stale_pending` is true if and only if the card has at least one open task
(`resolved_at IS NULL`), whatever the interleaving of openers and answers.

The failures driven here, each through the public entries (the console's
`/api/console/stale/{id}/resolve`, the worker's beat, the reporter's
`POST /n/{token}/{word}`), on a real PostgreSQL:
  1. THE ISSUE'S ORDER, for every production caller of
     `escalation.open_task` (a table read from the tree, never retyped): the
     opener parked after its card UPDATE with its new clock uncommitted, the
     answer to another clock seen blocked behind it. The flag must end true
     over the new clock. (On the uncured store it ends false.)
  2. THE SAME, read from the receiving side: the queue, the open-clock lane,
     the store's own wall, then a lawful close once the clock is answered.
  3. THE REVERSE: two and three seats answering all of a card's clocks at
     once. Each must wait on the one before, and the flag must end false.
     (On the uncured store none waits and the flag stays true over nothing,
     and every close is refused.)
  4. Guards that pass on the uncured store and must still pass: the opposite
     order, two of three answered at once, the same kind against the sweep,
     a reporter's later No beside an answer on a card with another clock in
     both orders, two seats on one task, answers that need no lock, another
     campus, an unsigned seat.

HOW A RACE IS HELD (`test_proxy_ack_opens_resolution_attack_r2.py`'s way).
One act is parked on an Event at a named statement inside its own
transaction. `pg_blocking_pids` confirms that the other act's own backend is
blocked by the parked act's own backend; between reads the watcher waits on
the other act's own thread, so an act that never waits ends the watch at
once. Deadlocks are read from `pg_stat_database.deadlocks` after the racing
backends exited. Ages are written into fixture rows (the sweep reads the
database's clock); the beat is handed its clocks.

The campus is the living-loop campus (`test_living_loop.prepare_living_campus`),
with a rival campus (`...000000001095`); every seat and person is fictional.

The limit this module does not test, by decision: a reporter's later No
beside a seat answering the card's ONLY open `ride_back_negatives` clock can
deadlock, before and after this change (issue #1126).
"""
import ast
import importlib
import json
import pathlib
import threading
import time
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

import psycopg

from packages.spine import escalation, worker
from packages.spine.notify import draft
from packages.spine.notify.compose import record_approval
from packages.spine.tests import db_util
from packages.spine.tests import test_living_audience as la
from packages.spine.tests import test_living_loop as loop

CAMPUS, NOW = loop.T1, loop.NOW
RIVAL = "00000000-0000-4000-8000-000000001095"
#: The beat's send clock, handed in: noon on the campus's own clock.
SEND_AT = datetime(2026, 8, 12, 19, 0, tzinfo=timezone.utc)
PW = loop.PW
SEATS = (loop.SEAT, "stale-seat-moreau", "stale-seat-achebe")
PLACES = tuple(f"space-stale-{c}" for c in "ab")
REASON = "the facilities lead walked the hall and answered the clock"
TASK_UPDATE = "UPDATE spine.escalation_tasks"
CLEARING = "UPDATE spine.cards c SET stale_pending"
#: The store's refusal of an answer to a clock that is not open, whole.
REFUSED = ("no OPEN escalation task {!r} in this campus — it may be already "
           "answered, or not exist. Nothing was written")
ROOT = pathlib.Path(__file__).resolve().parents[3]


class _Park:
    """Parks the FIRST arrival at a named point until `release` is set."""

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
        if not self.release.wait(90):
            raise RuntimeError("the parked act was never released")


class _ParkingCursor:
    """A cursor that parks right after a statement `when` names."""

    def __init__(self, cur, when, park):
        self._cur, self._when, self._park = cur, when, park

    def __enter__(self):
        self._cur.__enter__()
        return self

    def __exit__(self, *exc):
        return self._cur.__exit__(*exc)

    def __getattr__(self, name):
        return getattr(self._cur, name)

    def execute(self, sql, params=None):
        out = self._cur.execute(sql, params)
        if self._when(sql):
            self._park.park(self._cur.connection)
        return out


class _ParkingConn:
    def __init__(self, conn, when, park):
        self._conn, self._when, self._park = conn, when, park

    def __getattr__(self, name):
        return getattr(self._conn, name)

    def cursor(self, *a, **kw):
        return _ParkingCursor(self._conn.cursor(*a, **kw), self._when,
                              self._park)


def _after(prefix):
    return lambda sql: sql.startswith(prefix)


class _Answers:
    """Wraps the console's store call: records each answer's backend by its
    task (every arrival, in order), and parks the answers `parks` names at
    their statement (the first arrival on that task)."""

    def __init__(self, parks=None):
        self.parks = parks or {}
        self.calls, self._entered = {}, {}
        self._lock = threading.Lock()

    def entered(self, task, nth=1):
        with self._lock:
            return self._entered.setdefault((task, nth), threading.Event())

    def pid(self, task, nth=1):
        return self.calls[task][nth - 1]

    @property
    def pids(self):
        return [p for ps in self.calls.values() for p in ps]

    def patched(self):
        from packages.spine.api import console_api
        real = console_api.resolve_stale_task

        def resolve(conn, **kw):
            task = kw["task_id"]
            with self._lock:
                self.calls.setdefault(task, []).append(
                    conn.info.backend_pid)
                nth = len(self.calls[task])
            self.entered(task, nth).set()
            if task in self.parks and nth == 1:
                when, park = self.parks[task]
                conn = _ParkingConn(conn, when, park)
            return real(conn, **kw)
        return mock.patch.object(console_api, "resolve_stale_task", resolve)


def _openers():
    """Every production caller of `escalation.open_task`, as
    `(path, innermost enclosing function)`, read from the tree by its
    syntax: `packages/`, tests excluded."""
    found = set()
    for path in sorted((ROOT / "packages").rglob("*.py")):
        rel = path.relative_to(ROOT).as_posix()
        if "tests" in rel.split("/") or "node_modules" in rel.split("/"):
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=rel)
        stack = ["<module>"]

        class Visit(ast.NodeVisitor):
            def visit_FunctionDef(self, node):
                stack.append(node.name)
                self.generic_visit(node)
                stack.pop()

            visit_AsyncFunctionDef = visit_FunctionDef

            def visit_Call(self, node):
                fn = node.func
                name = (fn.id if isinstance(fn, ast.Name) else
                        fn.attr if isinstance(fn, ast.Attribute) else None)
                if name == "open_task":
                    found.add((rel, stack[-1]))
                self.generic_visit(node)
        Visit().visit(tree)
    return found


class StaleFlagFollowsOpenClocks(la._Campus, unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        la._open_campus(cls)
        cls.sessions = {}
        cls.addClassCleanup(lambda: [c.close() for c in
                                     cls.sessions.values()])
        with cls.conn.cursor() as cur:
            for place in PLACES:
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,'space',%s,'asserted_fact',"
                    "'{\"source_document\":\"plan.pdf\"}')",
                    (CAMPUS, loop.RELEASE, cls.ontology, place,
                     f"Stale Hall {place[-1].upper()}"))
            for seat in SEATS[1:]:
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, "
                    "display_name, password_hash) VALUES (%s,%s,%s,"
                    "crypt(%s,gen_salt('bf')))", (CAMPUS, seat, seat, PW))
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,'stale-flag-rival','Stale Flag "
                "Rival',true)", (RIVAL,))
        for place in PLACES:
            for r in "abcd":
                la._member(cls.conn, f"stale-{place[-1]}-{r}", place)
        # ANOTHER CAMPUS's card with the same kinds open, and THIS campus's
        # bystander with a clock of its own: both untouched by every race.
        cls.rival_card = cls._card_in(RIVAL, "received")
        for kind in ("notice_draft", "card_waiting_received",
                     "ride_back_negatives", la.PARK_KIND):
            cls._clock_in(RIVAL, cls.rival_card, kind)
        cls.rival_was = cls._rival_now()
        cls.bystander = cls._card_in(CAMPUS, "active")
        cls.bystander_task = cls._clock_in(CAMPUS, cls.bystander,
                                           "assignment_ack")

    # ── fixtures (writes to the store, never the act under test) ─────────
    @classmethod
    def _card_in(cls, tenant, base, *, resolve=None, report=False):
        with psycopg.connect(db_util.DSN, autocommit=True) as c:
            c.execute("SELECT set_config('app.tenant_id',%s,false)",
                      (tenant,))
            card = str(c.execute(
                "INSERT INTO spine.cards (tenant_id, base"
                + (", resolve" if resolve else "") + ") VALUES (%s, %s"
                + (", %s" if resolve else "") + ") RETURNING card_id",
                (tenant, base, *((resolve,) if resolve else ()))
            ).fetchone()[0])
            if report:
                c.execute(
                    "INSERT INTO spine.reports (tenant_id, card_id, "
                    "reporter_ref, source_channel, verification_tier, "
                    "content_text, provenance, intake_priority) VALUES "
                    "(%s, %s, 'member-stale@example.edu', 'member_web', "
                    "'unverified', 'the hall light is out', '{}', "
                    "'normal')", (tenant, card))
        return card

    @classmethod
    def _clock_in(cls, tenant, card, kind):
        """A clock opened by the store's one writer of the task and the
        flag, `escalation.open_task`, in a fixture transaction."""
        with psycopg.connect(db_util.DSN) as c:
            c.execute("SELECT set_config('app.tenant_id',%s,false)",
                      (tenant,))
            with c.cursor() as cur:
                task = escalation.open_task(cur, tenant_id=tenant,
                                            card_id=card, kind=kind)
            c.commit()
        assert task is not None, (card, kind)
        return task

    @classmethod
    def _rival_now(cls):
        with psycopg.connect(db_util.DSN, autocommit=True) as c:
            return (c.execute(
                "SELECT task_id::text, kind, resolved_at, resolved_by, "
                "resolution_note FROM spine.escalation_tasks WHERE "
                "tenant_id = %s ORDER BY task_id", (RIVAL,)).fetchall(),
                c.execute("SELECT card_id::text, base, stale_pending FROM "
                          "spine.cards WHERE tenant_id = %s ORDER BY card_id",
                          (RIVAL,)).fetchall())

    def _card(self, base="received", **kw):
        return self._card_in(CAMPUS, base, **kw)

    def _clock(self, card, kind):
        return self._clock_in(CAMPUS, card, kind)

    def _aged(self, card, minutes=300):
        self.conn.execute(
            "UPDATE spine.cards SET created_at = now() - make_interval("
            "mins => %s) WHERE tenant_id = %s AND card_id = %s",
            (minutes, CAMPUS, card))

    def _living_card(self, place):
        """`test_living_audience.py`'s `_own_notice` on `place`: a signed
        notice that reached its people, then one newcomer, so the next beat
        parks."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (CAMPUS,))
            card = str(cur.fetchone()[0])
        drafted = draft.assess_and_draft(
            self.conn, tenant_id=CAMPUS, card_id=card, entities=[place],
            owner_ref=loop.DESK, now=NOW)
        notice = str(drafted["notice_id"])
        record_approval(self.conn, tenant_id=CAMPUS, notice_id=notice,
                        approver_ref=loop.SEAT,
                        reason="the outage affects this hall")
        out = self._beat(wire=loop.FakeWire())
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(self.conn.execute(
            "SELECT state FROM spine.notices WHERE tenant_id=%s AND "
            "notice_id=%s", (CAMPUS, notice)).fetchone()[0], "notice_active")
        la._member(self.conn, f"stale-{place[-1]}-newcomer", place)
        return card

    def _ride_back_card(self):
        """A card at `(active, work_done)` whose reporter already said No
        once and holds a live link to say it again (the second No opens
        `ride_back_negatives`): fixture rows in existing tables, as
        `test_verification.py::_fixture_ask` writes them."""
        card = self._card("active", resolve="work_done", report=True)
        report = str(self.conn.execute(
            "SELECT report_id FROM spine.reports WHERE tenant_id = %s AND "
            "card_id = %s", (CAMPUS, card)).fetchone()[0])
        asks = []
        for state, extra in (("answered", {"answer": "no"}),
                             ("sent", {"provider_ref": "SM-fixture",
                                       "wire": "fake"})):
            approval = str(self.conn.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, "
                "approver_ref, reason, rendering_hash, artifact) VALUES "
                "(%s,%s,%s,%s,%s,%s) RETURNING approval_id",
                (CAMPUS, card, loop.SEAT, "a fixture approval of the ask",
                 b"fixture", json.dumps({"fixture": "issue 1095"}))
            ).fetchone()[0])
            row = {"tenant_id": CAMPUS, "card_id": card,
                   "report_id": report, "approval_id": approval,
                   "leaf": "access.entrance", "channel": "sms",
                   "state": state, **extra}
            cols = ", ".join(row)
            marks = ", ".join(["%s"] * len(row))
            asks.append(str(self.conn.execute(
                f"INSERT INTO spine.ride_back_asks ({cols}, window_ends_at"
                + (", answered_at" if state == "answered" else "")
                + f") VALUES ({marks}, now() + interval '72 hours'"
                + (", now()" if state == "answered" else "")
                + ") RETURNING page_token", tuple(row.values())
            ).fetchone()[0]))
        return card, asks[1]

    def _refused_in(self, card, owner=loop.SEAT):
        """A notice on `card` whose signed audience the last-inch sweep
        cannot read (an approval naming no readable snapshot), ended by
        rows on an audience slot of its own, as
        `test_last_inch_refused.py` builds its arm (a): the next beat's
        sweep tells it on a `last_inch_refused` follow-up (issue 844)."""
        idx = self.conn.execute(
            "SELECT coalesce(max(audience_idx) + 1, 0) FROM spine.audiences "
            "WHERE tenant_id = %s AND card_id = %s",
            (CAMPUS, card)).fetchone()[0]
        self.conn.execute(
            "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, "
            "status) VALUES (%s,%s,%s,'unserved')", (CAMPUS, card, idx))
        approval = str(self.conn.execute(
            "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
            "reason, rendering_hash, artifact) VALUES (%s,%s,%s,"
            "'the outage affects the hall',%s,%s::jsonb) "
            "RETURNING approval_id",
            (CAMPUS, card, loop.SEAT, b"\x00",
             json.dumps({"snapshot_id": "stale-flag-not-a-snapshot"}))
        ).fetchone()[0])
        notice = str(self.conn.execute(
            "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, "
            "state, owner_ref, approval_id, expiry, harm_correction) VALUES "
            "(%s,%s,%s,'dispatch_expired',%s,%s,clock_timestamp(),false) "
            "RETURNING notice_id", (CAMPUS, card, idx, owner, approval)
        ).fetchone()[0])
        self.conn.execute(
            "UPDATE spine.audiences SET status = 'served' WHERE tenant_id = "
            "%s AND card_id = %s AND audience_idx = %s", (CAMPUS, card, idx))
        return notice

    # ── the acts, through their public entries ───────────────────────────
    def _seat(self, handle):
        if handle not in self.sessions:
            client = self.TestClient(self.app, raise_server_exceptions=False)
            r = client.post("/api/console/session/login",
                            json={"handle": handle, "password": PW})
            self.assertEqual(r.status_code, 200, r.text)
            self.sessions[handle] = client
        return self.sessions[handle]

    @property
    def TestClient(self):
        from fastapi.testclient import TestClient
        return TestClient

    @property
    def app(self):
        from packages.spine.api.app import app
        return app

    def _answer(self, task, seat=SEATS[0], reason=REASON):
        r = self._seat(seat).post(f"/api/console/stale/{task}/resolve",
                                  json={"reason": reason})
        try:
            return r.status_code, r.json()
        except ValueError:
            return r.status_code, r.text

    def _race_beat(self):
        """One beat on its own connection: no understanding seam (organ 1
        picks nothing), business hours, its clocks handed in. Answers the
        beat's errors (none, when every organ ran)."""
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        try:
            conn.execute("SELECT set_config('app.tenant_id',%s,false)",
                         (CAMPUS,))
            return worker.beat(conn, tenant_id=CAMPUS, adapter=None,
                               understanding=None, sign=None,
                               window_at=lambda now: "business_hours",
                               now=NOW, send_clock=SEND_AT)["errors"]
        finally:
            conn.close()

    def _no(self, token):
        from packages.spine import ride_back
        client = self.TestClient(self.app, raise_server_exceptions=False)
        try:
            r = client.post(f"/n/{token}/no")
            return r.status_code, r.text == ride_back.thanks()
        finally:
            client.close()

    # ── reads ────────────────────────────────────────────────────────────
    def _open_kinds(self, card):
        return sorted(k for (k,) in self.conn.execute(
            "SELECT kind FROM spine.escalation_tasks WHERE tenant_id = %s "
            "AND card_id = %s AND resolved_at IS NULL", (CAMPUS, card)))

    def _flag(self, card):
        return self.conn.execute(
            "SELECT stale_pending FROM spine.cards WHERE tenant_id = %s AND "
            "card_id = %s", (CAMPUS, card)).fetchone()[0]

    def _rule(self, card, why):
        """Decision 1, both directions, read from the store."""
        opened = self._open_kinds(card)
        self.assertEqual(self._flag(card), bool(opened),
                         f"{why}: stale_pending is {self._flag(card)} with "
                         f"open clocks {opened}")

    def _answered(self, task):
        return self.conn.execute(
            "SELECT resolved_at IS NOT NULL, resolved_by, resolution_note "
            "FROM spine.escalation_tasks WHERE task_id = %s",
            (task,)).fetchone()

    def _lane(self, card):
        r = self._seat(SEATS[0]).get("/api/console/stale")
        self.assertEqual(r.status_code, 200, r.text)
        return sorted((t["task_id"], t["kind"]) for t in r.json()["tasks"]
                      if t["card_id"] == card)

    def _queue_flag(self, card):
        r = self._seat(SEATS[0]).get("/api/console/queue")
        self.assertEqual(r.status_code, 200, r.text)
        rows = [row for row in r.json()["rows"] if row["card_id"] == card]
        self.assertEqual(len(rows), 1, f"the queue does not list {card}")
        return rows[0]["stale_pending"]

    def _holds_tasks(self, card):
        r = self._seat(SEATS[0]).get(f"/api/console/cards/{card}/holds")
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()["open_tasks"]

    def _not_campus(self, card):
        r = self._seat(SEATS[0]).post(
            f"/api/console/cards/{card}/not-campus",
            json={"reason": "a duplicate of a report the city owns"})
        return r.status_code, r.json()

    def _deadlocks(self):
        with psycopg.connect(db_util.DSN, autocommit=True) as c:
            c.execute("SELECT pg_stat_clear_snapshot()")
            return c.execute(
                "SELECT deadlocks FROM pg_stat_database WHERE datname = "
                "current_database()").fetchone()[0]

    def _blocked_or_done(self, waiter, blocker, thread):
        """`blocked` once `waiter`'s backend is seen blocked by `blocker`'s
        (or by any of them, given a list), `done` if its act ended first.
        Between reads it waits on the act's own thread."""
        blockers = blocker if isinstance(blocker, list) else [blocker]
        with psycopg.connect(db_util.DSN, autocommit=True) as w:
            end = time.monotonic() + 30
            while time.monotonic() < end:
                if w.execute("SELECT pg_blocking_pids(%s) && %s::int[]",
                             (waiter, blockers)).fetchone()[0]:
                    return "blocked"
                thread.join(0.05)
                if not thread.is_alive():
                    return "done"
        self.fail(f"backend {waiter} neither waited on {blocker} nor ended")

    def _wait_gone(self, pids):
        pids = [p for p in pids if p is not None]
        with psycopg.connect(db_util.DSN, autocommit=True) as w:
            end = time.monotonic() + 30
            while time.monotonic() < end:
                if not w.execute("SELECT count(*) FROM pg_stat_activity "
                                 "WHERE pid = ANY(%s)", (pids,)
                                 ).fetchone()[0]:
                    return
                w.execute("SELECT pg_stat_clear_snapshot()")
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

    def _joined(self, t, out, within=90):
        t.join(within)
        self.assertFalse(t.is_alive(), "an act hung")
        if "error" in out:
            raise out["error"]
        return out["r"]

    def _opener_patch(self, module, card, *, park=None, seen=None,
                      before=False):
        """`module.open_task` wrapped for `card` alone: `seen` records the
        opener's backend on entry; `park` parks it after the real call (its
        card UPDATE is the last statement), or before it."""
        real = module.open_task

        def wrapped(cur, **kw):
            mine = str(kw.get("card_id")) == card
            if mine and seen is not None and "pid" not in seen:
                seen["pid"] = cur.connection.info.backend_pid
                seen["entered"].set()
            if mine and park is not None and before:
                park.park(cur.connection)
            out = real(cur, **kw)
            if mine and park is not None and not before:
                park.park(cur.connection)
            return out
        return mock.patch.object(module, "open_task", wrapped)

    # ── the table over the openers ───────────────────────────────────────
    def _rows(self):
        """One row per production caller of `escalation.open_task`: how to
        set its card up with a waiting clock T1 of another kind, how to
        drive the caller's own public entry, what that entry answers, and
        the kind of the clock T2 it opens."""
        def sweep():
            card = self._card("received", report=True)
            self._aged(card)
            return card, None

        def sweep_drive(_ctx):
            return self._race_beat()

        def ride_back():
            return self._ride_back_card()

        def ride_back_drive(token):
            return self._no(token)

        def living():
            place = PLACES[self._living_used]
            self.__class__._living_used += 1
            return self._living_card(place), None

        def refused():
            # issue 844: the sweep's one writer of a refusal's follow-up
            card = self._card("received", report=True)
            self._refused_in(card)
            return card, None

        return {
            ("packages/spine/notify/restore_reach.py", "_open_follow_up"):
                (refused, sweep_drive, {}, "last_inch_refused"),
            ("packages/spine/escalation.py", "_open"):
                (sweep, sweep_drive, {}, "card_waiting_received"),
            ("packages/spine/ride_back.py", "answer"):
                (ride_back, ride_back_drive, (200, True),
                 "ride_back_negatives"),
            ("packages/spine/notify/living_audience.py", "_observe"):
                (living, sweep_drive, {}, la.PARK_KIND),
        }

    _living_used = 0

    def _module_of(self, path):
        return importlib.import_module(path[:-3].replace("/", "."))

    def _issue_order(self, key, setup, drive, expect, t2_kind, *,
                     read_store=True):
        """The issue's order on one opener: it parks after its card UPDATE
        with T2 uncommitted; the answer to T1 must be seen blocked behind
        it; then both land."""
        card, ctx = setup()
        t1 = self._clock(card, "notice_draft")
        before = self._deadlocks()
        park, answers = _Park(), _Answers()
        with self._opener_patch(self._module_of(key[0]), card, park=park), \
                answers.patched():
            try:
                ot, oout = self._thread(lambda: drive(ctx))
                self.assertTrue(park.reached.wait(60),
                                f"{key}: the opener never parked")
                at, aout = self._thread(lambda: self._answer(t1))
                self.assertTrue(answers.entered(t1).wait(30))
                how = self._blocked_or_done(answers.pid(t1), park.pid, at)
            finally:
                park.release.set()
            opened = self._joined(ot, oout)
            answered = self._joined(at, aout)
        self._wait_gone([park.pid, answers.pid(t1)])
        self.assertEqual(answered, (200, {"resolved": True, "task_id": t1}))
        self.assertEqual(opened, expect, f"{key}: the opener's own answer")
        self.assertEqual(self._deadlocks(), before, "a deadlock was counted")
        self.assertEqual(self._answered(t1), (True, SEATS[0], REASON))
        self.assertEqual(self._open_kinds(card), [t2_kind])
        if read_store:
            self.assertTrue(
                self._flag(card),
                f"{key}: the flag was lowered while {t2_kind} is open")
        self.assertEqual(how, "blocked",
                         f"{key}: the answer never waited on the opener")
        return card

    def test_a_the_ISSUES_ORDER_for_EVERY_opener_leaves_the_flag_RAISED(
            self):
        rows = self._rows()
        self.assertEqual(
            set(rows), _openers(),
            "the production callers of escalation.open_task are not the "
            "rows of this table: decide the new caller's row")
        for key, (setup, drive, expect, t2_kind) in sorted(rows.items()):
            with self.subTest(opener=key):
                card = self._issue_order(key, setup, drive, expect, t2_kind)
                self.assertEqual([k for _, k in self._lane(card)], [t2_kind])
                self._rule(card, str(key))
        # The bystander's clock and another campus's cards stay as they were.
        self.assertEqual(self._open_kinds(self.bystander), ["assignment_ack"])
        self.assertTrue(self._flag(self.bystander))
        self.assertEqual(self._rival_now(), self.rival_was)

    def test_b_the_ISSUES_ORDER_read_from_the_RECEIVING_side_then_closed(
            self):
        """After the issue's race on the sweep's opener: the queue shows the
        flag, the lane lists T2, and a write to a terminal base made on the
        application's own connection is refused by the store's wall. A seat
        answers T2 at the lane; the queue says false and the card closes by
        its lawful door."""
        key = ("packages/spine/escalation.py", "_open")
        setup, drive, expect, kind = self._rows()[key]
        card = self._issue_order(key, setup, drive, expect, kind,
                                 read_store=False)
        self.assertIs(self._queue_flag(card), True,
                      "the queue shows no open escalation on a card whose "
                      "clock is open")
        [(t2, lane_kind)] = self._lane(card)
        self.assertEqual(lane_kind, "card_waiting_received")
        with psycopg.connect(db_util.DSN, autocommit=True) as c:
            c.execute("SELECT set_config('app.tenant_id',%s,false)",
                      (CAMPUS,))
            with self.assertRaises(psycopg.errors.CheckViolation) as caught:
                c.execute("UPDATE spine.cards SET base = 'closed_not_campus'"
                          " WHERE tenant_id = %s AND card_id = %s",
                          (CAMPUS, card))
        self.assertEqual(caught.exception.diag.constraint_name,
                         "stale_blocks_terminals")
        self.assertEqual(self._answer(t2, SEATS[1]),
                         (200, {"resolved": True, "task_id": t2}))
        self.assertIs(self._queue_flag(card), False)
        self.assertEqual(self._not_campus(card),
                         (200, {"disposed": "not_campus", "card_id": card}))
        self._rule(card, "after the close")

    # ── the reverse: every clock answered at once ────────────────────────
    def test_c_TWO_and_THREE_seats_answering_ALL_clocks_at_once_lower_it(
            self):
        """The first answer parks after its clearing statement; each next
        answer is sent after it and must be seen waiting on the one before.
        All land; the flag ends false, the card closes by its lawful door,
        and its holds and the lane name no clock."""
        kinds = ("notice_draft", "card_waiting_received", "assignment_ack")
        for n in (2, 3):
            with self.subTest(seats=n):
                card = self._card("received", report=True)
                tasks = [self._clock(card, k) for k in kinds[:n]]
                before = self._deadlocks()
                park = _Park()
                answers = _Answers({tasks[0]: (_after(CLEARING), park)})
                threads, waits = [], []
                with answers.patched():
                    try:
                        for i, task in enumerate(tasks):
                            threads.append(self._thread(
                                lambda t=task, s=SEATS[i]: self._answer(
                                    t, s)))
                            self.assertTrue(answers.entered(task).wait(30))
                            if i == 0:
                                self.assertTrue(park.reached.wait(30))
                                continue
                            waits.append(self._blocked_or_done(
                                answers.pid(task),
                                answers.pid(tasks[i - 1]),
                                threads[-1][0]))
                    finally:
                        park.release.set()
                    replies = [self._joined(t, o) for t, o in threads]
                self._wait_gone(answers.pids)
                self.assertEqual(replies, [
                    (200, {"resolved": True, "task_id": t}) for t in tasks])
                self.assertEqual(self._deadlocks(), before)
                self.assertEqual([self._answered(t) for t in tasks],
                                 [(True, SEATS[i], REASON)
                                  for i in range(n)])
                self.assertEqual(self._open_kinds(card), [])
                self.assertFalse(
                    self._flag(card),
                    "every clock was answered and the flag stayed raised")
                self.assertEqual(self._holds_tasks(card), [])
                self.assertEqual(self._lane(card), [])
                self.assertEqual(
                    self._not_campus(card),
                    (200, {"disposed": "not_campus", "card_id": card}))
                self.assertEqual(waits, ["blocked"] * (n - 1),
                                 "an answer did not wait on the one before")
        self.assertEqual(self._rival_now(), self.rival_was)

    # ── guards: pass on the uncured store, and must still pass ───────────
    def test_d_the_OPPOSITE_order_the_answer_holds_the_card_the_opener_waits(
            self):
        """T1 is the card's only clock; its answer parks after its clearing
        statement, holding the card; the opener (the sweep's, and the
        reporter's later No) is seen blocked by it. T2 opens and the flag
        ends true."""
        from packages.spine import ride_back
        for who in ("sweep", "ride_back"):
            with self.subTest(opener=who):
                if who == "sweep":
                    card = self._card("received", report=True)
                    self._aged(card)
                    t2_kind = "card_waiting_received"
                else:
                    card, token = self._ride_back_card()
                    t2_kind = "ride_back_negatives"
                t1 = self._clock(card, "notice_draft")
                before = self._deadlocks()
                park, seen = _Park(), {"entered": threading.Event()}
                answers = _Answers({t1: (_after(CLEARING), park)})
                if who == "sweep":
                    spy = self._opener_patch(escalation, card, seen=seen)
                    act = self._race_beat
                else:
                    real_lock = ride_back._lock

                    def lock(cur, tenant_id, ask_id, _s=seen):
                        if "pid" not in _s:
                            _s["pid"] = cur.connection.info.backend_pid
                            _s["entered"].set()
                        return real_lock(cur, tenant_id, ask_id)
                    spy = mock.patch.object(ride_back, "_lock", lock)
                    act = (lambda t=token: self._no(t))
                with answers.patched(), spy:
                    try:
                        at, aout = self._thread(lambda: self._answer(t1))
                        self.assertTrue(park.reached.wait(30))
                        ot, oout = self._thread(act)
                        self.assertTrue(seen["entered"].wait(60))
                        how = self._blocked_or_done(seen["pid"], park.pid, ot)
                    finally:
                        park.release.set()
                    answered = self._joined(at, aout)
                    opened = self._joined(ot, oout)
                self._wait_gone([park.pid, seen["pid"]])
                self.assertEqual(how, "blocked")
                self.assertEqual(answered,
                                 (200, {"resolved": True, "task_id": t1}))
                self.assertEqual(opened, {} if who == "sweep" else (200, True))
                self.assertEqual(self._deadlocks(), before)
                self.assertEqual(self._open_kinds(card), [t2_kind])
                self.assertTrue(self._flag(card))

    def test_e_TWO_of_THREE_answered_at_once_keep_the_flag_until_the_third(
            self):
        card = self._card("received", report=True)
        t1, t2, t3 = (self._clock(card, k) for k in (
            "notice_draft", "card_waiting_received", "assignment_ack"))
        before = self._deadlocks()
        park = _Park()
        answers = _Answers({t1: (_after(CLEARING), park)})
        with answers.patched():
            try:
                at, aout = self._thread(lambda: self._answer(t1))
                self.assertTrue(park.reached.wait(30))
                bt, bout = self._thread(lambda: self._answer(t2, SEATS[1]))
                self.assertTrue(answers.entered(t2).wait(30))
                self._blocked_or_done(answers.pid(t2), park.pid, bt)
            finally:
                park.release.set()
            replies = [self._joined(at, aout), self._joined(bt, bout)]
        self._wait_gone(answers.pids)
        self.assertEqual(replies, [(200, {"resolved": True, "task_id": t})
                                   for t in (t1, t2)])
        self.assertEqual(self._deadlocks(), before)
        self.assertEqual(self._open_kinds(card), ["assignment_ack"])
        self.assertTrue(self._flag(card), "the third clock is still open")
        self.assertEqual(self._lane(card), [(t3, "assignment_ack")])
        self.assertEqual(self._answer(t3, SEATS[2]),
                         (200, {"resolved": True, "task_id": t3}))
        self.assertEqual(self._open_kinds(card), [])
        self.assertFalse(self._flag(card))

    def test_f_the_SAME_KIND_answer_first_against_the_SWEEP(self):
        """The answer to the card's waiting clock parks after its clearing
        statement; the sweep's insert of the same kind is seen waiting on it,
        then opens T2. The flag ends true over T2."""
        card = self._card("received", report=True)
        self._aged(card)
        t1 = self._clock(card, "card_waiting_received")
        before = self._deadlocks()
        park, seen = _Park(), {"entered": threading.Event()}
        answers = _Answers({t1: (_after(CLEARING), park)})
        with answers.patched(), self._opener_patch(escalation, card,
                                                   seen=seen):
            try:
                at, aout = self._thread(lambda: self._answer(t1))
                self.assertTrue(park.reached.wait(30))
                ot, oout = self._thread(self._race_beat)
                self.assertTrue(seen["entered"].wait(60))
                how = self._blocked_or_done(seen["pid"], park.pid, ot)
            finally:
                park.release.set()
            answered = self._joined(at, aout)
            opened = self._joined(ot, oout)
        self._wait_gone([park.pid, seen["pid"]])
        self.assertEqual(how, "blocked")
        self.assertEqual(answered, (200, {"resolved": True, "task_id": t1}))
        self.assertEqual(opened, {})
        self.assertEqual(self._deadlocks(), before)
        [(t2, kind)] = self._lane(card)
        self.assertEqual(kind, "card_waiting_received")
        self.assertNotEqual(t2, t1)
        self.assertTrue(self._flag(card))

    def test_g_a_later_NO_beside_an_answer_on_a_card_with_ANOTHER_clock(
            self):
        """The reporter's later No opens `ride_back_negatives` while a seat
        answers the card's open `ride_back_negatives` clock, on a card that
        also has another open clock. No first: the No parks under its card
        lock before it opens its clock, and the answer must not wait on it.
        Answer first: the answer parks after its clearing statement and the
        No's insert is seen waiting on it. Each: both land, no deadlock, the
        new clock and the other clock open, the flag true."""
        from packages.spine import ride_back
        for order in ("no first", "answer first"):
            with self.subTest(order):
                card, token = self._ride_back_card()
                self._clock(card, "notice_draft")
                t1 = self._clock(card, "ride_back_negatives")
                before = self._deadlocks()
                park, seen = _Park(), {"entered": threading.Event()}
                if order == "no first":
                    answers = _Answers()
                    opener = self._opener_patch(ride_back, card, park=park,
                                                seen=seen, before=True)
                else:
                    answers = _Answers({t1: (_after(CLEARING), park)})
                    opener = self._opener_patch(ride_back, card, seen=seen)
                with answers.patched(), opener:
                    try:
                        if order == "no first":
                            nt, nout = self._thread(lambda: self._no(token))
                            self.assertTrue(park.reached.wait(30))
                            at, aout = self._thread(lambda: self._answer(t1))
                            self.assertTrue(answers.entered(t1).wait(30))
                            how = self._blocked_or_done(answers.pid(t1),
                                                        park.pid, at)
                        else:
                            at, aout = self._thread(lambda: self._answer(t1))
                            self.assertTrue(park.reached.wait(30))
                            nt, nout = self._thread(lambda: self._no(token))
                            self.assertTrue(seen["entered"].wait(30))
                            how = self._blocked_or_done(seen["pid"],
                                                        park.pid, nt)
                    finally:
                        park.release.set()
                    said = self._joined(nt, nout)
                    answered = self._joined(at, aout)
                self._wait_gone([park.pid, seen.get("pid"), *answers.pids])
                self.assertEqual(self._deadlocks(), before,
                                 "a deadlock was counted")
                self.assertEqual(answered,
                                 (200, {"resolved": True, "task_id": t1}))
                self.assertEqual(said, (200, True))
                self.assertEqual(self._open_kinds(card),
                                 ["notice_draft", "ride_back_negatives"])
                self.assertNotIn(t1, [t for t, _ in self._lane(card)])
                self.assertTrue(self._flag(card))
                self.assertEqual(how, "done" if order == "no first"
                                 else "blocked")

    def test_h_TWO_seats_answering_the_SAME_clock_one_lands_one_is_refused(
            self):
        """The first answer parks after its clearing statement; the second
        seat's answer to the same clock is seen waiting on it, then is
        refused in the store's whole sentence and writes nothing."""
        card = self._card("received", report=True)
        task = self._clock(card, "notice_draft")
        before = self._deadlocks()
        park = _Park()
        answers = _Answers({task: (_after(CLEARING), park)})
        with answers.patched():
            try:
                at, aout = self._thread(lambda: self._answer(task))
                self.assertTrue(park.reached.wait(30))
                bt, bout = self._thread(lambda: self._answer(
                    task, SEATS[1], "the night seat answered it too"))
                self.assertTrue(answers.entered(task, 2).wait(30))
                how = self._blocked_or_done(answers.pid(task, 2), park.pid,
                                            bt)
            finally:
                park.release.set()
            first = self._joined(at, aout)
            second = self._joined(bt, bout)
        self._wait_gone(answers.pids)
        self.assertEqual(how, "blocked")
        self.assertEqual(first, (200, {"resolved": True, "task_id": task}))
        self.assertEqual(second, (409, {"detail": REFUSED.format(task)}))
        self.assertEqual(self._answered(task), (True, SEATS[0], REASON))
        self.assertEqual(self._deadlocks(), before)
        self.assertFalse(self._flag(card))

    def test_i_answers_that_need_no_LOCK_do_not_wait_on_ONE_that_holds_one(
            self):
        """One answer holds card X (parked after its clearing statement) and
        the sweep's opener holds card Z (parked after its card UPDATE). While
        both are parked, each of these lands without waiting on either: an
        answer to card Y's only clock; a repeat answer of X's earlier clock
        and an answer to an id that never existed (409, writing nothing); an
        answer to a clock with no card (200, no card's flag moved)."""
        x, y = (self._card("received", report=True) for _ in "xy")
        z = self._card("received", report=True)
        self._aged(z)
        x_earlier = self._clock(x, "card_waiting_received")
        self.assertEqual(self._answer(x_earlier),
                         (200, {"resolved": True, "task_id": x_earlier}))
        tx = self._clock(x, "notice_draft")
        ty = self._clock(y, "notice_draft")
        cardless = str(self.conn.execute(
            "INSERT INTO spine.escalation_tasks (tenant_id, card_id, kind) "
            "VALUES (%s, NULL, 'notice_draft') RETURNING task_id",
            (CAMPUS,)).fetchone()[0])
        never = str(uuid.uuid4())
        others = ("SELECT card_id::text, stale_pending FROM spine.cards "
                  "WHERE tenant_id = %s AND card_id <> ALL(%s::uuid[]) "
                  "ORDER BY card_id")
        flags_were = self.conn.execute(others, (CAMPUS, [x, y, z])).fetchall()
        x_park, z_park = _Park(), _Park()
        answers = _Answers({tx: (_after(CLEARING), x_park)})
        before = self._deadlocks()
        acts = (("y", ty, SEATS[1]), ("repeat", x_earlier, SEATS[1]),
                ("never", never, SEATS[2]), ("cardless", cardless, SEATS[2]))
        hows, threads = {}, {}
        with answers.patched(), self._opener_patch(escalation, z,
                                                   park=z_park):
            try:
                xt, xout = self._thread(lambda: self._answer(tx))
                self.assertTrue(x_park.reached.wait(30))
                zt, zout = self._thread(self._race_beat)
                self.assertTrue(z_park.reached.wait(60),
                                "the sweep's opener never reached card Z: "
                                "the answer on card X holds a card it does "
                                "not answer for")
                for name, task, seat in acts:
                    nth = len(answers.calls.get(task, [])) + 1
                    threads[name] = self._thread(
                        lambda _t=task, _s=seat: self._answer(_t, _s))
                    self.assertTrue(answers.entered(task, nth).wait(30))
                    hows[name] = self._blocked_or_done(
                        answers.pid(task, nth), [x_park.pid, z_park.pid],
                        threads[name][0])
            finally:
                x_park.release.set()
                z_park.release.set()
            replies = {name: self._joined(*threads[name]) for name in threads}
            self.assertEqual(self._joined(xt, xout),
                             (200, {"resolved": True, "task_id": tx}))
            self.assertEqual(self._joined(zt, zout), {})
        self._wait_gone([x_park.pid, z_park.pid, *answers.pids])
        self.assertEqual(self._deadlocks(), before)
        self.assertEqual(replies, {
            "y": (200, {"resolved": True, "task_id": ty}),
            "repeat": (409, {"detail": REFUSED.format(x_earlier)}),
            "never": (409, {"detail": REFUSED.format(never)}),
            "cardless": (200, {"resolved": True, "task_id": cardless})})
        self.assertEqual(self._answered(x_earlier), (True, SEATS[0], REASON))
        self.assertEqual(self._answered(cardless), (True, SEATS[2], REASON))
        for card, kinds in ((x, []), (y, []), (z, ["card_waiting_received"])):
            self.assertEqual(self._open_kinds(card), kinds)
            self._rule(card, card)
        self.assertEqual(self.conn.execute(others, (CAMPUS, [x, y, z]))
                         .fetchall(), flags_were)
        self.assertEqual(self._rival_now(), self.rival_was)
        self.assertEqual(hows, dict.fromkeys(("y", "repeat", "never",
                                              "cardless"), "done"),
                         "an answer that needs no lock another holds waited")

    def test_j_an_UNSIGNED_seat_is_refused_and_nothing_is_written(self):
        from packages.spine.api import session
        card = self._card("received", report=True)
        task = self._clock(card, "notice_draft")
        client = self.TestClient(self.app, raise_server_exceptions=False)
        try:
            r = client.post(f"/api/console/stale/{task}/resolve",
                            json={"reason": REASON})
        finally:
            client.close()
        self.assertEqual((r.status_code, r.json()),
                         (session._UNWITNESSED.status_code,
                          {"detail": session._UNWITNESSED.detail}))
        self.assertEqual(self._answered(task), (False, None, None))
        self.assertEqual(self._open_kinds(card), ["notice_draft"])
        self.assertTrue(self._flag(card))


if __name__ == "__main__":
    unittest.main()
