"""WHAT HOLDS HER CONTEST IS SHOWN BESIDE IT, IN FACTS ONLY (issue #814, the
founder's answer 814.1 L, "The listing alone").

Since #806 an answer to her contest, and a colleague's take-over, first wait
until every database transaction that began before her contest has ended,
on any campus (`appeal._settle`). One transaction left open anywhere refuses
them with "try again in a moment", and nobody was shown which. Now the
console's read of open contests (`GET /api/console/appeals`) carries, beside
each contest, `what_holds_it`: the database sessions the wait counts against
that contest, and every session joined to one of them by a lock wait, each in
facts only (since when, whether it has written, idle, running or waiting,
what waits behind it, whose login), with DRAFT sentences on a fictional
campus. It ends nothing, alerts nobody and pages nobody.

Every witness drives the public entries: her report and her contest
(`POST /api/reports`), the console's routes in a signed-in fictional seat's
session, and her page (`GET /r/{receipt}`, holding only her receipt). Each
state is held by an open transaction of the test's own or by a lock seen
waiting (`base._waiters`), never by a sleep; every time compared is the
database's own. The failure each test names is in the charge's list "Ways it
can fail" (issue #814's listing).

Every identity, campus, seat and endpoint here is fictional (the fictional
campus registry's seats; `example.edu`).
"""
import contextlib
import inspect
import os
import pathlib
import re
import sys
import unittest
from datetime import datetime
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import appeal  # noqa: E402
from packages.spine.api.receipt_door import NOT_SEATED  # noqa: E402
from packages.spine.console import contest_sessions as cs  # noqa: E402
from packages.spine.tests import test_appeal_holder_answers as base  # noqa: E402
from packages.spine.tests import (  # noqa: E402
    test_appeal_holder_answers_attack as attack)

T1, OPS, OKAFOR = base.T1, base.OPS, base.OKAFOR
#: The other fictional campus's fixture values (`base._Campus`): none may
#: appear anywhere in the console's answer.
FAR_VALUES = (base.FAR, "appeal-far", "Appeal Far College")
#: The codes the wait can raise, read from its own source, never typed: a
#: code added later turns the agreement table red until a row reaches it.
WAIT_CODES = frozenset(re.findall(r'CardBusy\("([a-z_]+)"',
                                  inspect.getsource(appeal._settle)))
HOLDS_KEYS = {"read", "unread_because", "untracked", "sessions", "words",
              "mark"}
SESSION_KEYS = {"pid", "session_started_at", "in_transaction",
                "transaction_started_at", "start_read", "activity", "written",
                "login", "waits_on", "waited_on_by", "by_the_wait", "words"}
#: The DRAFT sentences as the charge gives them, copied exactly, in the
#: order of its table (the founder strikes them; a maker composes none).
DRAFTS = {
    "id": "Process {pid}. Its session began {session_started_at}; its "
          "transaction began {transaction_started_at}.",
    "id_unread": "Process {pid}. Its session began {session_started_at}; "
                 "when its transaction began cannot be read here.",
    "id_unread_all": "Process {pid}. When its session and its transaction "
                     "began cannot be read here.",
    "id_no_transaction": "Process {pid}. Its session began "
                         "{session_started_at}; it holds no transaction.",
    "holds": "Until its transaction ends, answering or taking over this "
             "contest is refused.",
    "nothing_yet": "It has written nothing yet.",
    "may_have": "It may have written or locked rows.",
    "idle": "It is idle.",
    "running": "It is running a statement.",
    "waiting": "It is waiting for process {pids}.",
    "activity_unread": "Whether it is idle, running or waiting cannot be "
                       "read here.",
    "behind_none": "Nothing waits behind it.",
    "behind": "Process {pids} waits behind it.",
    "login_same": "It uses the product's login.",
    "login_other": "It uses another login.",
    "login_unread": "Its login cannot be read here.",
    "head": "It waits on no other session.",
    "do_not_end": "Do not end it: it waits behind another session.",
    "untracked": "This database is not tracking the console's activity, so "
                 "every answer and take-over is refused.",
    "another_reading": "Not read this time: another reading of the database "
                       "sessions was in progress. Reload to read it.",
    "read_failed": "The database sessions could not be read this time. "
                   "Reload to read them.",
}
#: A session-level advisory key of the test's own (the shape of
#: `notify/confession.py`'s lease), never the listing's own key.
TEST_KEY = "hashtextextended('what_holds_her_contest:test', 0)"


def _say(key, s=None, pids=None):
    """One DRAFT sentence of the module's declared dict, filled with a
    listed session's facts as the answer carries them."""
    fill = {}
    if s is not None:
        fill = {"pid": s["pid"],
                "session_started_at": s["session_started_at"],
                "transaction_started_at": s["transaction_started_at"]}
    if pids is not None:
        fill["pids"] = ", ".join(str(p) for p in pids)
    return cs.WORDS[key].format(**fill)


class WhatHoldsHerContest(base._Campus):
    """The cause beside her listed contest, through the console's read."""

    # ── reads ────────────────────────────────────────────────────────────
    def _read(self, handle=OPS):
        r = self._as(handle, "GET", "/api/console/appeals")
        self.assertEqual(r.status_code, 200, r.text)
        return r

    def _item(self, r, aid):
        mine = [a for a in r.json()["appeals"] if a["appeal_id"] == aid]
        self.assertEqual(len(mine), 1, f"her contest is not listed: {r.text}")
        self.assertIn("what_holds_it", mine[0],
                      "what holds her contest is not shown beside it")
        return mine[0]

    def _holds(self, aid, handle=OPS):
        """Her listed contest's `what_holds_it`, its shape checked."""
        held = self._item(self._read(handle), aid)["what_holds_it"]
        self.assertEqual(set(held), HOLDS_KEYS, held)
        pids = [s["pid"] for s in held["sessions"]]
        self.assertEqual(pids, sorted(set(pids)),
                         "each process is listed once, in order")
        for s in held["sessions"]:
            self.assertEqual(set(s), SESSION_KEYS, s)
        return held

    def _session(self, held, pid):
        found = [s for s in held["sessions"] if s["pid"] == pid]
        self.assertEqual(len(found), 1,
                         f"process {pid} is not listed once: {held}")
        return found[0]

    def _not_listed(self, held, pid):
        self.assertNotIn(pid, [s["pid"] for s in held["sessions"]], held)

    # ── her side, and the sessions the test holds ────────────────────────
    def _contested(self, mine):
        aid = self._contest(mine)["appeal_id"]
        self.assertEqual(self._row(aid)[:2], ("routed", OPS),
                         "fixture: her contest is held by the on-call")
        return aid

    def _began(self, stack):
        """A session of the test's owner login inside a transaction that has
        read one row of FAR and written nothing (K11's shape)."""
        conn = self._connection(autocommit=False)
        stack.callback(conn.close)
        stack.callback(conn.rollback)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                     (base.FAR,))
        conn.execute("SELECT count(*) FROM spine.tenants WHERE tenant_id = %s",
                     (base.FAR,))
        return conn

    def _asks_for(self, stack, conn, sql, params, release):
        """`conn` asks for a lock another session holds and is seen waiting;
        on the way out `release` frees the blocker first, then the waiter's
        answer is awaited."""
        thread, box = base._run(lambda: conn.execute(sql, params).fetchall())

        def done():
            release()
            base._result(self, thread, box)
        stack.callback(done)
        base._waiters(self.conn, 1)
        return thread

    def _attempt(self, aid):
        """A seat that is not the holder answers: the wait runs first
        (`answer_appeal`), so it is refused by the wait (503, a wait code) or
        as not its contest (403); it writes nothing either way."""
        return self._answer(OKAFOR, aid)

    # ── 1 ────────────────────────────────────────────────────────────────
    def test_1_another_campus_s_open_transaction_is_shown_beside_her_contest_in_facts_only(self):  # noqa: E501
        """K11's scenario, wider. Failures: the cause not shown; a part of
        the session that is not a fact (its statement, its application
        name) leaking another campus; her row changed; a read repeated or
        cached, so the cause outlives the transaction."""
        self._on_call(OPS)
        mine = self._report("w814-one")
        with contextlib.ExitStack() as stack:
            far = self._connection(autocommit=False)
            stack.callback(far.close)
            far.execute("SET application_name = 'Appeal Far College'")
            far.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (base.FAR,))
            far.execute("SELECT count(*) FROM spine.cards WHERE "
                        "tenant_id = %s", (base.FAR,))
            began = far.execute("SELECT now()").fetchone()[0]
            # its last statement before idling carries FAR's values as
            # literals, sent without parameters
            far.execute(
                "SELECT count(*) FROM spine.tenants WHERE tenant_id = "
                "'00000000-0000-4000-8000-000000006511' AND slug = "
                "'appeal-far'")
            aid = self._contested(mine)
            r = self._read()
            for value in FAR_VALUES:
                self.assertNotIn(value, r.text,
                                 "another campus's values in the answer")
            item = self._item(r, aid)
            held = item["what_holds_it"]
            self.assertEqual(set(held), HOLDS_KEYS, held)
            self.assertIs(held["read"], True)
            self.assertIsNone(held["unread_because"])
            self.assertIs(held["untracked"], False)
            self.assertEqual(held["mark"], NOT_SEATED)
            self.assertEqual(held["words"], [])
            s = self._session(held, far.info.backend_pid)
            self.assertEqual(set(s), SESSION_KEYS, s)
            self.assertEqual(
                {k: s[k] for k in ("by_the_wait", "in_transaction",
                                   "start_read", "written", "activity",
                                   "waits_on", "waited_on_by", "login")},
                {"by_the_wait": True, "in_transaction": True,
                 "start_read": True, "written": "nothing_yet",
                 "activity": "idle", "waits_on": [], "waited_on_by": [],
                 "login": "same"})
            self.assertEqual(datetime.fromisoformat(
                s["transaction_started_at"]), began)
            self.assertIsNotNone(s["session_started_at"])
            self.assertEqual(s["words"], [
                _say("id", s), _say("holds"), _say("nothing_yet"),
                _say("idle"), _say("behind_none"), _say("login_same"),
                _say("head")])
            for sentence in s["words"]:
                for word in ("safe", "campus", "loses nothing"):
                    self.assertNotIn(word, sentence.lower())
            row = {k: v for k, v in item.items() if k != "what_holds_it"}
            far.rollback()
        r = self._read()
        for value in FAR_VALUES:
            self.assertNotIn(value, r.text)
        after = self._item(r, aid)
        self.assertEqual({k: v for k, v in after.items()
                          if k != "what_holds_it"}, row,
                         "her row changed when the cause was shown")
        self.assertEqual(after["what_holds_it"]["sessions"], [],
                         "the cause is still shown after it ended")
        # the receiving side: with nothing holding it, her holder answers
        # and her page shows it, as before this change
        answered = self._answer(OPS, aid, "should_have_been")
        self.assertEqual(answered.status_code, 200, answered.text)
        self.assertIn("Answered: you should have been covered",
                      self._her_page(mine["receipt"]))

    # ── 2 ────────────────────────────────────────────────────────────────
    def test_2_reading_it_writes_nothing_but_the_route_s_own_access_seal(self):
        """Failure: a read that writes. Every table of the schema counted
        before and after one listing that shows a session: the one row
        added is the route's own access seal (`access.seal`, #1177, on main
        before this change), and her page is byte for byte the same."""
        self._on_call(OPS)
        mine = self._report("w814-two")
        with contextlib.ExitStack() as stack:
            far = self._began(stack)
            aid = self._contested(mine)
            page = self._her_page(mine["receipt"])
            client = attack.EveryRefusalAsTheAppRole._client_as(self, OPS)
            before = attack.EveryRefusalAsTheAppRole._every_table(self)
            [(seq,)] = self._q("SELECT coalesce(max(staging_seq), 0) "
                               "FROM spine.event_staging")
            r = client.get("/api/console/appeals")
            after = attack.EveryRefusalAsTheAppRole._every_table(self)
            self.assertEqual(r.status_code, 200, r.text)
            self._session(self._item(r, aid)["what_holds_it"],
                          far.info.backend_pid)
            self.assertEqual(
                {n: after[n] - before[n] for n in after
                 if after[n] != before[n]}, {"event_staging": 1},
                "the listing wrote a row")
            self.assertEqual(
                self._q("SELECT literal, payload->>'route' FROM "
                        "spine.event_staging WHERE staging_seq > %s", seq),
                [("access.member_view", "GET /api/console/appeals")])
        self.assertEqual(self._her_page(mine["receipt"]), page)

    # ── 3: the agreement table ───────────────────────────────────────────
    def _agrees(self, held, r):
        """A session the wait counts (or an untracked console) is shown
        exactly when the wait refuses: one judgment."""
        shown = held["untracked"] is True or any(
            s["by_the_wait"] for s in held["sessions"])
        code = r.json()["detail"]["code"]
        refused = r.status_code == 503 and code in WAIT_CODES
        self.assertEqual(shown, refused,
                         f"shown {shown}, the wait answered {r.status_code} "
                         f"{r.text}: {held}")
        if not refused:
            self.assertEqual((r.status_code, code), (403, "not_yours"),
                             r.text)
        return code

    def _row_a(self, stack):
        """(a) Idle in a transaction begun before her contest, read only."""
        mine = self._report("w814-a")
        far = self._began(stack)
        aid = self._contested(mine)
        held = self._holds(aid)
        s = self._session(held, far.info.backend_pid)
        self.assertEqual((s["by_the_wait"], s["written"], s["activity"]),
                         (True, "nothing_yet", "idle"))
        self.assertEqual(s["words"], [
            _say("id", s), _say("holds"), _say("nothing_yet"), _say("idle"),
            _say("behind_none"), _say("login_same"), _say("head")])
        return held, self._attempt(aid)

    def _row_b(self, stack):
        """(b) The same, having written a row of FAR."""
        mine = self._report("w814-b")
        far = self._began(stack)
        far.execute("UPDATE spine.tenants SET display_name = display_name "
                    "WHERE tenant_id = %s", (base.FAR,))
        aid = self._contested(mine)
        held = self._holds(aid)
        s = self._session(held, far.info.backend_pid)
        self.assertEqual((s["by_the_wait"], s["written"], s["activity"]),
                         (True, "may_have", "idle"))
        self.assertEqual(s["words"], [
            _say("id", s), _say("holds"), _say("may_have"), _say("idle"),
            _say("behind_none"), _say("login_same"), _say("head")])
        self.assertNotIn(_say("nothing_yet"), s["words"])
        return held, self._attempt(aid)

    def _row_c(self, stack):
        """(c) W began before her contest; H began after it and holds a row
        of FAR; W asks for that row and waits. Failure: the head shown as
        holding the contest, or a waiter not marked "do not end"."""
        mine = self._report("w814-c")
        w = self._began(stack)
        aid = self._contested(mine)
        h = self._began(stack)
        h.execute("SELECT 1 FROM spine.tenants WHERE tenant_id = %s "
                  "FOR UPDATE", (base.FAR,))
        self._asks_for(stack, w, "SELECT 1 FROM spine.tenants WHERE "
                       "tenant_id = %s FOR UPDATE", (base.FAR,), h.rollback)
        held = self._holds(aid)
        ws = self._session(held, w.info.backend_pid)
        hs = self._session(held, h.info.backend_pid)
        self.assertEqual(
            (ws["by_the_wait"], ws["activity"], ws["waits_on"],
             ws["waited_on_by"]),
            (True, "waiting", [hs["pid"]], []))
        self.assertEqual(ws["words"], [
            _say("id", ws), _say("holds"), _say(ws["written"]),
            _say("waiting", pids=[hs["pid"]]), _say("behind_none"),
            _say("login_same"), _say("do_not_end")])
        self.assertEqual(
            (hs["by_the_wait"], hs["activity"], hs["waits_on"],
             hs["waited_on_by"]),
            (False, "idle", [], [ws["pid"]]))
        self.assertEqual(hs["words"], [
            _say("id", hs), _say(hs["written"]), _say("idle"),
            _say("behind", pids=[ws["pid"]]), _say("login_same"),
            _say("head")])
        self.assertNotIn(_say("holds"), hs["words"])
        return held, self._attempt(aid)

    def _row_c2(self, stack):
        """(c2) X began before her contest and holds a row of FAR; M, a
        member's request at the door, began after it and waits for that row.
        Failure: the waiter left out, or the head read as having nothing
        behind it."""
        mine = self._report("w814-c2")
        x = self._began(stack)
        x.execute("SELECT 1 FROM spine.tenants WHERE tenant_id = %s "
                  "FOR UPDATE", (base.FAR,))
        aid = self._contested(mine)
        m = self._began(stack)
        self._asks_for(stack, m, "SELECT 1 FROM spine.tenants WHERE "
                       "tenant_id = %s FOR UPDATE", (base.FAR,), x.rollback)
        held = self._holds(aid)
        xs = self._session(held, x.info.backend_pid)
        ms = self._session(held, m.info.backend_pid)
        self.assertEqual((xs["by_the_wait"], xs["waited_on_by"]),
                         (True, [ms["pid"]]))
        self.assertIn(_say("behind", pids=[ms["pid"]]), xs["words"])
        self.assertIn(_say("head"), xs["words"])
        self.assertNotIn(_say("behind_none"), xs["words"])
        self.assertEqual(
            (ms["by_the_wait"], ms["activity"], ms["waits_on"]),
            (False, "waiting", [xs["pid"]]))
        self.assertIn(_say("do_not_end"), ms["words"])
        self.assertNotIn(_say("head"), ms["words"])
        self.assertNotIn(_say("holds"), ms["words"])
        return held, self._attempt(aid)

    def _row_c3(self, stack):
        """(c3) S holds a session-level advisory lock and is idle outside
        any transaction (the shape of `notify/confession.py`'s lease); W, in
        a transaction begun before her contest, asks for the same key.
        Failure: a head outside any transaction called running, unreadable
        or holding her contest."""
        mine = self._report("w814-c3")
        w = self._began(stack)
        aid = self._contested(mine)
        lease = self._connection()
        stack.callback(lease.close)
        lease.execute(f"SELECT pg_advisory_lock({TEST_KEY})")
        self._asks_for(stack, w, f"SELECT pg_advisory_lock({TEST_KEY})", (),
                       lambda: lease.execute(
                           f"SELECT pg_advisory_unlock({TEST_KEY})"))
        held = self._holds(aid)
        ss = self._session(held, lease.info.backend_pid)
        ws = self._session(held, w.info.backend_pid)
        self.assertEqual(
            {k: ss[k] for k in ("by_the_wait", "in_transaction", "activity",
                                "transaction_started_at", "start_read",
                                "written", "waits_on", "waited_on_by")},
            {"by_the_wait": False, "in_transaction": False,
             "activity": "idle", "transaction_started_at": None,
             "start_read": None, "written": None, "waits_on": [],
             "waited_on_by": [ws["pid"]]})
        self.assertEqual(ss["words"], [
            _say("id_no_transaction", ss), _say("idle"),
            _say("behind", pids=[ws["pid"]]), _say("login_same"),
            _say("head")])
        for word in ("running", "cannot be read"):
            self.assertFalse(any(word in x for x in ss["words"]), ss)
        self.assertEqual((ws["by_the_wait"], ws["activity"], ws["waits_on"]),
                         (True, "waiting", [ss["pid"]]))
        self.assertIn(_say("do_not_end"), ws["words"])
        return held, self._attempt(aid)

    def _row_d(self, stack):
        """(d) A session that holds no transaction and waits on nothing."""
        mine = self._report("w814-d")
        aid = self._contested(mine)
        idle = self._connection()
        stack.callback(idle.close)
        idle.execute("SELECT 1")
        held = self._holds(aid)
        self._not_listed(held, idle.info.backend_pid)
        return held, self._attempt(aid)

    def _row_e(self, stack):
        """(e) A transaction begun after her contest opened, in no chain.
        Failure: the leg widened past the wait's own moment."""
        mine = self._report("w814-e")
        aid = self._contested(mine)
        later = self._began(stack)
        held = self._holds(aid)
        self._not_listed(held, later.info.backend_pid)
        return held, self._attempt(aid)

    def _row_f(self, stack):
        """(f) A session that turned off its own tracking, then began a
        transaction (FIXTURE: the test login is a superuser). Read first,
        as the owner: its session start reads, its transaction's start and
        its state do not ("disabled")."""
        mine = self._report("w814-f")
        aid = self._contested(mine)
        dark = self._connection()
        stack.callback(dark.close)
        dark.execute("SET track_activities = off")
        dark.execute("BEGIN")
        stack.callback(lambda: dark.execute("ROLLBACK"))
        dark.execute("SELECT 1")
        held = self._holds(aid)
        s = self._session(held, dark.info.backend_pid)
        self.assertEqual(
            {k: s[k] for k in ("by_the_wait", "in_transaction", "start_read",
                               "transaction_started_at", "activity",
                               "written", "login")},
            {"by_the_wait": True, "in_transaction": True,
             "start_read": False, "transaction_started_at": None,
             "activity": "unread", "written": "nothing_yet",
             "login": "same"})
        self.assertIsNotNone(s["session_started_at"],
                             "the owner reads its session start")
        self.assertEqual(s["words"], [
            _say("id_unread", s), _say("holds"), _say("nothing_yet"),
            _say("activity_unread"), _say("behind_none"),
            _say("login_same")])
        return held, self._attempt(aid)

    def _row_g(self, stack):
        """(g) The console on the application's own role (`spine_app`, a
        real login for this test only): a session of the test's owner login
        inside a transaction. Read first, as that role: its login reads (not
        the reader's), its session start, transaction start and state do
        not, and whether it has written does (PostgreSQL 18). Only its
        entry is asserted: other owner sessions may read as unseen too."""
        mine = self._report("w814-g")
        aid = self._contested(mine)
        owner = self._began(stack)
        dsn = attack.EveryRefusalAsTheAppRole._app_dsn(self)
        stack.enter_context(mock.patch.dict(os.environ,
                                            {"SPINE_DATABASE_URL": dsn}))
        held = self._holds(aid)
        s = self._session(held, owner.info.backend_pid)
        self.assertEqual(
            {k: s[k] for k in ("by_the_wait", "in_transaction", "start_read",
                               "session_started_at",
                               "transaction_started_at", "activity",
                               "written", "login")},
            {"by_the_wait": True, "in_transaction": True,
             "start_read": False, "session_started_at": None,
             "transaction_started_at": None, "activity": "unread",
             "written": "nothing_yet", "login": "other"})
        self.assertEqual(s["words"], [
            _say("id_unread_all", s), _say("holds"), _say("nothing_yet"),
            _say("activity_unread"), _say("behind_none"),
            _say("login_other")])
        return held, self._attempt(aid)

    def _row_h(self, stack):
        """(h) The console's own sessions untracked (FIXTURE: its address
        carries `track_activities=off`). Failure: the untracked console not
        shown, or its own listing session listed."""
        mine = self._report("w814-h")
        aid = self._contested(mine)
        dsn = (f"postgresql://postgres:test@127.0.0.1:{base.db_util.PORT}"
               "/postgres?options=-c%20track_activities%3Doff")
        stack.enter_context(mock.patch.dict(os.environ,
                                            {"SPINE_DATABASE_URL": dsn}))
        r = self._read()
        for item in r.json()["appeals"]:
            held = item["what_holds_it"]
            self.assertEqual(
                (held["read"], held["untracked"], held["sessions"],
                 held["words"]),
                (True, True, [], [_say("untracked")]), item)
        return self._item(r, aid)["what_holds_it"], self._attempt(aid)

    def test_3_the_listing_shows_a_session_exactly_when_the_wait_refuses(self):
        """One row per shape, both doors: the contest shows a session the
        wait counts (or an untracked console) exactly when a seat's answer
        is refused by the wait; and the rows reach every code the wait can
        raise."""
        self._on_call(OPS)
        reached = set()
        for name in ("a", "b", "c", "c2", "c3", "d", "e", "f", "g", "h"):
            with self.subTest(row=name), contextlib.ExitStack() as stack:
                held, r = getattr(self, f"_row_{name}")(stack)
                reached.add(self._agrees(held, r))
        self.assertEqual(reached - {"not_yours"}, WAIT_CODES)
        self.assertIn("not_yours", reached)

    # ── 4 ────────────────────────────────────────────────────────────────
    def test_4_one_listing_at_a_time_and_none_waits(self):
        """Failure: two listings at once. While another holds the listing's
        own key, the read answers at once, every contest still listed, with
        "not read this time"; released, the next read is made."""
        self._on_call(OPS)
        mine = self._report("w814-four")
        aid = self._contested(mine)
        client = attack.EveryRefusalAsTheAppRole._client_as(self, OPS)
        with contextlib.ExitStack() as stack:
            other = self._connection(autocommit=False)
            stack.callback(other.close)
            stack.callback(other.rollback)
            other.execute(f"SELECT pg_advisory_xact_lock({cs.LISTING_KEY})")
            thread, box = base._run(lambda: client.get("/api/console/appeals"))
            thread.join(base.BOUND)
            self.assertFalse(thread.is_alive(),
                             "the listing waited for another listing")
            r = base._result(self, thread, box)
        self.assertEqual(r.status_code, 200, r.text)
        listed = r.json()["appeals"]
        self.assertIn(aid, [a["appeal_id"] for a in listed])
        for item in listed:
            self.assertEqual(item["what_holds_it"], {
                "read": False, "unread_because": "another_reading",
                "untracked": None, "sessions": [],
                "words": [_say("another_reading")], "mark": NOT_SEATED})
        again = client.get("/api/console/appeals")
        self.assertEqual([a["appeal_id"] for a in again.json()["appeals"]],
                         [a["appeal_id"] for a in listed])
        self.assertIs(self._item(again, aid)["what_holds_it"]["read"], True)

    # ── 5 ────────────────────────────────────────────────────────────────
    def test_5_a_failed_read_hides_no_contest_and_no_contest_needs_no_read(self):
        """Failures: a failed read that fails the list; a read made when no
        contest is open."""
        self._on_call(OPS)
        mine = self._report("w814-five")
        aid = self._contested(mine)
        whole = [a["appeal_id"] for a in self._read().json()["appeals"]]
        with mock.patch.object(cs, "_read", side_effect=psycopg.
                               OperationalError("fictional: no read")):
            r = self._read()
        self.assertEqual([a["appeal_id"] for a in r.json()["appeals"]],
                         whole)
        self.assertIn(aid, whole)
        for item in r.json()["appeals"]:
            self.assertEqual(item["what_holds_it"], {
                "read": False, "unread_because": "read_failed",
                "untracked": None, "sessions": [],
                "words": [_say("read_failed")], "mark": NOT_SEATED})
        with mock.patch.object(cs, "_read", wraps=cs._read) as counted:
            self._read()
            self.assertEqual(counted.call_count, 1,
                             "fixture: the counting patch counts")
            os.environ["SPINE_TENANT_ID"] = base.SOLO
            r = self._read(base.LONE)
            self.assertEqual(r.json()["appeals"], [],
                             "fixture: the other campus has no contest")
            self.assertEqual(counted.call_count, 1,
                             "the sessions were read with no contest open")

    # ── 6 ────────────────────────────────────────────────────────────────
    def test_6_the_words_are_the_drafts_and_only_on_a_fictional_campus(self):
        """Failures: a sentence edited or composed; a sentence that calls a
        session safe, names a campus or says ending it loses nothing; DRAFT
        words rendered on a campus that is not fictional."""
        self.assertEqual(list(cs.WORDS.items()), list(DRAFTS.items()))
        for key, sentence in cs.WORDS.items():
            low = sentence.lower()
            for word in ("safe", "campus", "loses nothing"):
                self.assertNotIn(word, low, key)
            self.assertEqual("product" in low, key == "login_same", key)
        self._on_call(OPS)
        mine = self._report("w814-six")
        with contextlib.ExitStack() as stack:
            far = self._began(stack)
            aid = self._contested(mine)
            # FIXTURE: her campus read as not fictional for one read, then
            # restored (as `test_sms_stop_all` does)
            self._q("UPDATE spine.tenants SET synthetic = false WHERE "
                    "tenant_id = %s RETURNING tenant_id", T1)
            try:
                held = self._holds(aid)
            finally:
                self._q("UPDATE spine.tenants SET synthetic = true WHERE "
                        "tenant_id = %s RETURNING tenant_id", T1)
            s = self._session(held, far.info.backend_pid)
        self.assertEqual((held["read"], held["words"], held["mark"]),
                         (True, [], None))
        self.assertEqual((s["by_the_wait"], s["written"], s["activity"],
                          s["login"], s["words"]),
                         (True, "nothing_yet", "idle", "same", []))
        self.assertIsNotNone(s["transaction_started_at"])


if __name__ == "__main__":
    unittest.main()
