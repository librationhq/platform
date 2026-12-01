"""#1042, THIRD ROUND'S ATTACK — whose clock ended a notice, on the merged
tree, as the application's own database role.

The change's witnesses run the sweep on the owner's connection, in UTC, one
sweep at a time, and on a tree that did not yet carry who HOLDS a follow-up
(pull request 1118). These run what they do not:

  A. the beat as `spine_app` (0116) ends an ordinary dispatch the clock
     overtook and opens its follow-ups, each held by a seat; a confession's
     window ends on the same role. The sealed sentence, the approval the
     export carries, the follow-ups on the escalations and the dispatch lane,
     and the notice read's withheld classes are read together: does anything
     main gained contradict whose clock the end says it was?
  B. two seats in turn: a seat chooses a window and withdraws the
     confession before it flies; a second seat confesses the same correction
     with another window. The sweep ends only the second, credited to its
     own seat, and never the withdrawn one. And a sweep on a session whose
     time zone is not UTC, over seals written by a session in a third zone.
  C. two sweeps at once over one due notice, held on the card's lock and
     seen waiting, one of them with a failed read: one end, and it carries
     the winner's own answer.

Every human act is a console route; the machine's are `worker.beat` and the
lifecycle organ with the clock passed in. Fictional data only (example.edu,
201-555-01xx through the living campus's own constants).
"""
import os
import shutil
import tempfile
import threading
import time
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

import psycopg

from packages.spine import worker
from packages.spine.notify import lifecycle
from packages.spine.notify.lifecycle import expire_due_notices
from packages.spine.tests import db_util
from packages.spine.tests import test_confession_authorizer_sealed as na1
from packages.spine.tests import test_living_loop as loop
from packages.spine.tests import test_notice_end_says_whose_clock as c1042
from packages.spine.tests.local_tsa import _generate_local_tsa

T1 = loop.T1
A, B = c1042.A, c1042.B
DISPATCH, UNREAD = c1042.DISPATCH, c1042.UNREAD
RULE = c1042.RULE
BOUND = 60
#: Every person's ref, number and address on the living campus: none of it
#: may appear in what the end seals or logs.
PEOPLE = (tuple(loop.EP) + tuple(loop.EP.values())
          + tuple(loop.MAIL.values()))


def _frame(expiry, whose):
    return (f"the notice's own expiry {expiry.isoformat()} passed — {whose}, "
            f"and the sweeper enforces it")


class NoticeEndAttackR3(unittest.TestCase):
    _understanding = loop.LivingLoop._understanding
    _report = loop.LivingLoop._report
    _notice_of = loop.LivingLoop._notice_of
    _sign_in = loop.LivingLoop._sign_in
    _beat = loop.LivingLoop._beat
    _work_orders_of = loop.LivingLoop._work_orders_of
    _tuple_of = loop.LivingLoop._tuple_of
    _to_the_gate = loop.LivingLoop._to_the_gate
    _close_the_circuit = loop.LivingLoop._close_the_circuit
    _signed_beat = na1.ConfessionAuthorizerSealed._signed_beat
    _sealed = na1.ConfessionAuthorizerSealed._sealed
    _corrected_card = na1.ConfessionAuthorizerSealed._corrected_card
    _post_confession = na1.ConfessionAuthorizerSealed._post_confession
    _db_now = c1042.NoticeEndSaysWhoseClock._db_now
    _send_beat = c1042.NoticeEndSaysWhoseClock._send_beat
    _approved = c1042.NoticeEndSaysWhoseClock._approved
    _state_and_expiry = c1042.NoticeEndSaysWhoseClock._state_and_expiry
    _sealed_end = c1042.NoticeEndSaysWhoseClock._sealed_end

    LOGIN = "r3_1042_login"

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        loop.prepare_living_campus(cls)
        cls.tsa = tempfile.mkdtemp(prefix="libration-1042-r3-tsa-")
        _generate_local_tsa(cls.tsa)
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": cls.tsa})
        cls.sign = staticmethod(sign)
        with open(os.path.join(cls.tsa, "ca.crt"), "rb") as f:
            cls.ca = f.read()
        cls.login_password = "r3-1042-fictional"
        with cls.conn.cursor() as cur:
            cur.execute(f"DROP ROLE IF EXISTS {cls.LOGIN}")
            cur.execute(f"CREATE ROLE {cls.LOGIN} LOGIN PASSWORD "
                        f"'{cls.login_password}' NOSUPERUSER NOBYPASSRLS")
            cur.execute(f"GRANT spine_app TO {cls.LOGIN}")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tsa, True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT pg_terminate_backend(pid) FROM "
                        "pg_stat_activity WHERE usename = %s", (cls.LOGIN,))
            cur.execute(f"DROP ROLE IF EXISTS {cls.LOGIN}")
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        self._close_the_circuit()

    # ── the application's own role ──────────────────────────────────────
    def _app(self, name, zone=None):
        """A connection as the runtime role (`worker._connect`'s shape:
        autocommit, the tenant GUC set), proven `spine_app`, unprivileged;
        in the session time zone `zone` when one is given."""
        dsn = db_util.DSN.replace(
            "postgres:test@", f"{self.LOGIN}:{self.login_password}@")
        conn = psycopg.connect(dsn, autocommit=True, application_name=name)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SET ROLE spine_app")
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            if zone is not None:
                cur.execute("SELECT set_config('TimeZone',%s,false)", (zone,))
            cur.execute("SELECT current_user, (SELECT rolsuper OR "
                        "rolbypassrls FROM pg_roles WHERE rolname = "
                        "current_user)")
            who, privileged = cur.fetchone()
        self.assertEqual((who, privileged), ("spine_app", False))
        return conn

    def _app_beat(self, conn, send_clock):
        out = worker.beat(conn, tenant_id=T1, adapter=loop.FakeWire(),
                          email_adapter=loop.FakeMail(), sign=self.sign,
                          trusted_ca_pem=self.ca, now=loop.NOW,
                          send_clock=send_clock)
        for organ in ("lifecycle", "dispatch", "last_inch", "chain"):
            self.assertNotIn(organ, out["errors"], out["errors"])
        return out

    def _export(self, card):
        self._sign_in(A)
        r = self.client.get(f"/api/console/cards/{card}/export")
        self.assertEqual(r.status_code, 200, r.text[:400])
        return r.json()["events"]

    def _of(self, events, literal, notice):
        return [e["payload"] for e in events if e["literal"] == literal
                and e["payload"].get("notice_id") == notice]

    def _keeps_people_out(self, text):
        for value in PEOPLE:
            self.assertNotIn(value, text, "a person's data in the end")

    def _confession_active(self, conn, card, correction, seat, window):
        posted = self._post_confession(card, correction, seat, window)
        self.assertEqual(posted.status_code, 200, posted.text)
        notice = posted.json()["notice_id"]
        return notice

    # ── A ───────────────────────────────────────────────────────────────
    def test_A_on_the_app_role_each_clock_end_agrees_with_what_main_gained(
            self):
        app = self._app("r3-1042-beat")
        card_o, ordinary = self._approved(
            "The Loop Hall service lift is stuck between floors.")
        s0 = self._db_now() - timedelta(days=8)
        self._app_beat(app, s0)
        state, expiry = self._state_and_expiry(ordinary)
        self.assertEqual((state, expiry), ("dispatching", s0 + RULE))
        out = self._app_beat(app, self._db_now())
        self.assertGreaterEqual(out["lifecycle"].get("dispatch_expired", 0),
                                1, out)
        self.assertEqual(self._state_and_expiry(ordinary)[0],
                         "dispatch_expired")
        events = self._export(card_o)
        [end] = self._of(events, "notice.expired", ordinary)
        self.assertEqual(end["reason"], _frame(expiry, DISPATCH))
        self._keeps_people_out(end["reason"])
        # the record shows no seat chose this clock: the approval carries
        # neither a chooser nor a window; the dispatch sealed this instant
        [approved] = self._of(events, "notice.approved", ordinary)
        self.assertNotIn("authorized_by", approved)
        self.assertNotIn("expiry", approved)
        [dispatched] = self._of(events, "notice.dispatched", ordinary)
        self.assertEqual(datetime.fromisoformat(dispatched["expiry"]), expiry)

        # what main gained: each follow-up the end owes is held by a seat,
        # and the seat holding it is not who the end says set the clock
        self._sign_in(A)
        esc = self.client.get("/api/console/escalations")
        self.assertEqual(esc.status_code, 200, esc.text)
        owed = [e for e in esc.json()["escalations"]
                if e["notice_id"] == ordinary]
        self.assertTrue(owed, "the clock-ended dispatch owes nobody")
        opened = self._of(events, "restore_reach.opened", ordinary)
        self.assertEqual(len(opened), len(owed))
        for e in owed:
            self.assertEqual(e["notice_state"], "dispatch_expired")
            self.assertIsNotNone(e["held_by"], e)
            self.assertNotIn(e["held_by"], end["reason"])
        lane = self.client.get("/api/console/dispatch")
        self.assertEqual(lane.status_code, 200, lane.text)
        listed = {f["task_id"]: f["held_by"] for f in lane.json()["follow_ups"]
                  if f["notice_id"] == ordinary}
        self.assertEqual(listed, {e["task_id"]: e["held_by"] for e in owed})
        # the operator's notice read classes the withdrawn rows by the end
        read = self.client.get(f"/api/console/cards/{card_o}/notices")
        self.assertEqual(read.status_code, 200, read.text)
        [n] = [n for n in read.json()["notices"]
               if n["notice_id"] == ordinary]
        whys = {r["why"] for r in n["deliveries"]
                if r["state"] == "endpoint_suppressed"}
        self.assertIn("notice_dispatch_expired", whys)

        # a confession's window, ended on the same role
        card_c, _, correction = self._corrected_card(
            "The Loop Hall roof hatch stair is dark.")
        window = (self._db_now().astimezone(timezone.utc)
                  + timedelta(days=2, microseconds=123457))
        confession = self._confession_active(app, card_c, correction, B,
                                             window)
        self._app_beat(app, self._db_now())
        self.assertEqual(self._state_and_expiry(confession),
                         ("notice_active", window))
        errors = []
        ended = expire_due_notices(app, tenant_id=T1,
                                   now=window + timedelta(seconds=1),
                                   errors=errors)
        self.assertEqual(errors, [])
        self.assertIn(confession, {e["notice_id"] for e in ended})
        self._app_beat(app, self._db_now())
        events = self._export(card_c)
        [end] = self._of(events, "notice.expired", confession)
        self.assertEqual(end["reason"], _frame(window, f"{B} chose this clock "
                                               "when authorizing this notice"))
        [approved] = self._of(events, "notice.approved", confession)
        self.assertEqual(approved["authorized_by"]["handle"], B)
        self.assertEqual(datetime.fromisoformat(approved["expiry"]), window)
        self._keeps_people_out(end["reason"])

    # ── B ───────────────────────────────────────────────────────────────
    def test_B1_two_seats_in_turn_the_withdrawn_window_ends_nothing(self):
        app = self._app("r3-1042-turns")
        card, _, correction = self._corrected_card(
            "The Loop Hall east stair is dark.")
        first = (self._db_now().astimezone(timezone.utc)
                 + timedelta(days=1)).replace(microsecond=0)
        withdrawn = self._confession_active(app, card, correction, A, first)
        self._sign_in(A)
        r = self.client.post(f"/api/console/notices/{withdrawn}/withdraw",
                             json={"reason": "the window was wrong"})
        self.assertEqual(r.status_code, 200, r.text)
        second = (self._db_now().astimezone(timezone.utc)
                  + timedelta(days=2, minutes=7)).replace(microsecond=0)
        confession = self._confession_active(app, card, correction, B, second)
        self.assertNotEqual(confession, withdrawn)
        self._app_beat(app, self._db_now())
        self.assertEqual(self._state_and_expiry(confession),
                         ("notice_active", second))
        self.assertEqual(self._state_and_expiry(withdrawn)[0], "withdrawn")
        errors = []
        ended = expire_due_notices(app, tenant_id=T1,
                                   now=second + timedelta(seconds=1),
                                   errors=errors)
        self.assertEqual(errors, [])
        ids = {e["notice_id"] for e in ended}
        self.assertIn(confession, ids)
        self.assertNotIn(withdrawn, ids, "the sweep ended a withdrawn notice")
        self.assertEqual(self._state_and_expiry(withdrawn)[0], "withdrawn")
        self._app_beat(app, self._db_now())
        events = self._export(card)
        [end] = self._of(events, "notice.expired", confession)
        self.assertEqual(end["reason"], _frame(second, f"{B} chose this clock "
                                               "when authorizing this notice"))
        self.assertNotIn(A, end["reason"])
        self.assertEqual(self._of(events, "notice.expired", withdrawn), [])

    def test_B2_a_sweep_in_another_time_zone_credits_each_setter(self):
        """The dispatch seals on a session in Los Angeles; the sweep runs on
        a session in Kolkata. Each end names its own setter."""
        west = self._app("r3-1042-west", zone="America/Los_Angeles")
        east = self._app("r3-1042-east", zone="Asia/Kolkata")
        card_o, ordinary = self._approved(
            "The Loop Hall west fire door is jammed.")
        self._app_beat(west, self._db_now())
        state, expiry = self._state_and_expiry(ordinary)
        self.assertEqual(state, "notice_active")
        card_c, _, correction = self._corrected_card(
            "The Loop Hall annex stair is dark.")
        window = (self._db_now().astimezone(timezone.utc)
                  + timedelta(days=3)).replace(microsecond=0)
        confession = self._confession_active(west, card_c, correction, B,
                                             window)
        self._app_beat(west, self._db_now())
        self.assertEqual(self._state_and_expiry(confession),
                         ("notice_active", window))
        errors = []
        ended = expire_due_notices(east, tenant_id=T1,
                                   now=expiry + timedelta(seconds=1),
                                   errors=errors)
        self.assertEqual(errors, [])
        self.assertTrue({ordinary, confession}
                        <= {e["notice_id"] for e in ended}, ended)
        self._app_beat(west, self._db_now())
        [o_end] = self._of(self._export(card_o), "notice.expired", ordinary)
        [c_end] = self._of(self._export(card_c), "notice.expired", confession)
        o_whose = c1042.FRAME.fullmatch(o_end["reason"])
        c_whose = c1042.FRAME.fullmatch(c_end["reason"])
        self.assertEqual(o_whose.group(2), DISPATCH)
        self.assertEqual(datetime.fromisoformat(o_whose.group(1)), expiry)
        self.assertEqual(c_whose.group(2),
                         f"{B} chose this clock when authorizing this notice")
        self.assertEqual(datetime.fromisoformat(c_whose.group(1)), window)

    # ── C ───────────────────────────────────────────────────────────────
    def test_C_two_sweeps_held_on_one_lock_seal_one_end_told_truly(self):
        card, notice = self._approved(
            "The Loop Hall south lift doors will not close.")
        app = self._app("r3-1042-dispatch")
        self._app_beat(app, self._db_now())
        state, expiry = self._state_and_expiry(notice)
        self.assertEqual(state, "notice_active")
        names = ("r3-1042-sweep-fails", "r3-1042-sweep-reads")
        conns = [self._app(n) for n in names]
        failing = conns[0]
        real = lifecycle._whose_clock

        def read(conn, tenant_id, notice_id, expiry_):
            if conn is failing and str(notice_id) == notice:
                with conn.cursor() as cur:
                    cur.execute("SELECT 1 / 0")
            return real(conn, tenant_id, notice_id, expiry_)

        lock = psycopg.connect(db_util.DSN)
        self.addCleanup(lock.close)
        with lock.cursor() as cur:
            cur.execute("SELECT 1 FROM spine.cards WHERE tenant_id = %s AND "
                        "card_id = %s FOR NO KEY UPDATE", (T1, card))
        results = {}

        def sweep(conn, name):
            errs = []
            try:
                results[name] = (expire_due_notices(
                    conn, tenant_id=T1, now=expiry + timedelta(seconds=1),
                    errors=errs), errs)
            except BaseException as exc:  # noqa: BLE001 — reported below
                results[name] = exc

        with mock.patch.object(lifecycle, "_whose_clock", read), \
                self.assertLogs(lifecycle._LOG, "ERROR") as logged:
            threads = [threading.Thread(target=sweep, args=(c, n))
                       for c, n in zip(conns, names)]
            for t in threads:
                t.start()
            deadline = time.monotonic() + BOUND
            waiting = []
            while time.monotonic() < deadline:
                with self.conn.cursor() as cur:
                    cur.execute(
                        "SELECT application_name FROM pg_stat_activity "
                        "WHERE application_name = ANY(%s) AND "
                        "wait_event_type = 'Lock'", (list(names),))
                    waiting = [n for (n,) in cur.fetchall()]
                if len(waiting) == 2:
                    break
                time.sleep(0.05)
            lock.rollback()
            for t in threads:
                t.join(BOUND)
        self.assertEqual(sorted(waiting), sorted(names),
                         "fixture: both sweeps were not seen waiting")
        for name in names:
            self.assertNotIsInstance(results[name], BaseException,
                                     results[name])
            self.assertEqual(results[name][1], [], f"{name} counted a refusal")
        winners = [n for n in names
                   if notice in {e["notice_id"] for e in results[n][0]}]
        self.assertEqual(len(winners), 1, results)
        self.assertTrue(any(notice in m for m in logged.output))
        self._app_beat(app, self._db_now())
        ends = self._of(self._export(card), "notice.expired", notice)
        self.assertEqual(len(ends), 1, "two sweeps sealed two ends")
        own = UNREAD if winners[0] == names[0] else DISPATCH
        self.assertEqual(ends[0]["reason"], _frame(expiry, own),
                         "the end carries the losing sweep's answer")
        self.assertEqual(self._state_and_expiry(notice)[0], "expired")


if __name__ == "__main__":
    unittest.main()
