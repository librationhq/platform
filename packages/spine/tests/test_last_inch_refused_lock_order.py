"""AN ANSWER TO A REFUSAL'S FOLLOW-UP AMONG THE CARD'S LOCKS, AND THE SALTS
TABLE'S OWN WALLS (issue 844, round four).

Main's pull request 1148 (issue 1095) gave `escalation.resolve_stale_task`
two locks after the task row: an advisory lock on the campus and the card,
then a locking read of the card taken only when no other open clock is
visible. This change adds two writers that lock the same card: an answer of
the kind `last_inch_refused` reopens what rode it (`restore_reach.
reopen_riders`, which locks the card every time, BEFORE the advisory lock),
and the sweep tells a refused notice (`restore_reach._tell_refusal`: the card,
then the notice, then perhaps a new follow-up and its axis). This module
witnesses how they compose, and the salts table's walls.

Ways it can fail, each named before the code and each witnessed below:
  (R1) a sibling clock answered while the sweep holds the card with a
       refusal's follow-up not yet committed lowers the flag over it: that is
       main's own table (`test_stale_flag_follows_open_clocks`, the row for
       `restore_reach._open_follow_up`); here, the opposite order: the
       sibling's answer holds the card and the sweep waits, then opens it;
  (R2) the refusal's clock and a sibling answered at the same moment leave
       the flag raised over no open clock (no rider), or lower it over the
       follow-up the answer reopened (a rider), in either order;
  (R3) the answer to a refusal's follow-up deadlocks against, or is lost
       beside, a production caller of `escalation.open_task`, in either
       order: ONE table over main's own `_openers()`, read from the tree, so a
       new caller fails it until its row is decided;
  (R4) the reopen's card lock taken AFTER the advisory lock: a reporter's
       later No holding the card, a seat answering the card's
       `ride_back_negatives` clock and a seat answering the refusal's
       follow-up then wait on each other in a cycle;
  (R5) a caller under REPEATABLE READ answers a refusal's follow-up while the
       sweep seals a rider on it: its snapshot predates the rider, so the
       rider is answered unseen and the card closes over it; and a caller
       whose REPEATABLE READ snapshot is already taken writes its answer
       anyway;
  (R6) the salts table: this campus's runtime role reads or writes another
       campus's salts (and the test cannot tell, because the other campus has
       none), a TRUNCATE, an UPDATE or a DELETE in replica mode, a salt that
       is not 32 bytes.

Public entries: the console's `POST /api/console/stale/{id}/resolve`, `GET
/api/console/stale`, `GET /api/console/cards/{id}/holds` and `POST
/api/console/cards/{id}/not-campus`; the worker's beat with its clocks handed
in; the reporter's `POST /n/{token}/no`. (R5) calls `escalation.
resolve_stale_task` itself, because no route opens a REPEATABLE READ
transaction (the console's connection is autocommit); (R6) is the table's
own wall, driven as the product's runtime role and as the owner. Races are
held as main's module holds them: an act parked on an Event at a named
statement, `pg_blocking_pids` read between waits on the other act's own
thread, deadlocks read from `pg_stat_database` after the backends exited.
Every name, number and address is fictional.
"""
import contextlib
import threading
import unittest
from unittest import mock

import psycopg
from psycopg import IsolationLevel

from packages.spine import escalation, ride_back, worker
from packages.spine.notify import living_audience, restore_reach
from packages.spine.tests import db_util
from packages.spine.tests import test_living_audience as la
from packages.spine.tests import test_living_loop as loop
from packages.spine.tests import test_stale_flag_follows_open_clocks as sf
from packages.spine.tests.test_last_inch_refused import (
    ESCALATION_409, LITERAL, OTHER, T)
from packages.spine.tests.test_last_inch_refused_by_who import (
    LIVE, NEED, UNREADABLE, _ByWho)

CAMPUS, NOW, SEATS, REASON = sf.CAMPUS, sf.NOW, sf.SEATS, sf.REASON
REFUSED = restore_reach.REFUSED_KIND
CLEARING = sf.CLEARING
PLACES = tuple(f"space-r4-{c}" for c in "abcd")
#: The answer's whole 200.
OK = {"resolved": True}
#: The salts table's guard and its row security, whole (0153).
KEPT = ("a refused notice's salt is written once and kept: changing or "
        "removing it would unbind the commitments its seals carry (issue 844)")
ROW_SECURITY = ('new row violates row-level security policy for table '
                '"last_inch_refusal_salts"')

#: Main's helpers for the races, borrowed by name (never its tests).
_BORROWED = (
    "_card_in", "_clock_in", "_rival_now", "_card", "_clock", "_aged",
    "_ride_back_card", "_refused_in", "_seat", "TestClient", "app",
    "_answer", "_race_beat", "_no", "_open_kinds", "_flag", "_rule",
    "_answered", "_lane", "_holds_tasks", "_not_campus", "_deadlocks",
    "_blocked_or_done", "_wait_gone", "_thread", "_joined", "_opener_patch")


class RefusedAmongTheLocks(la._Campus, unittest.TestCase):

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
                     f"Round Four Hall {place[-1].upper()}"))
            for seat in SEATS[1:]:
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, "
                    "display_name, password_hash) VALUES (%s,%s,%s,"
                    "crypt(%s,gen_salt('bf')))", (CAMPUS, seat, seat,
                                                  sf.PW))
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,'r4-rival','Round Four Rival',true)",
                (sf.RIVAL,))
        for place in PLACES:
            for r in "abcd":
                la._member(cls.conn, f"r4-{place[-1]}-{r}", place)
        # ANOTHER CAMPUS's card with clocks open, and THIS campus's
        # bystander with a clock of its own: both untouched by every race.
        cls.rival_card = cls._card_in(sf.RIVAL, "received")
        for kind in ("notice_draft", "ride_back_negatives", REFUSED):
            cls._clock_in(sf.RIVAL, cls.rival_card, kind)
        cls.rival_was = cls._rival_now()
        cls.bystander = cls._card_in(CAMPUS, "active")
        cls.bystander_task = cls._clock_in(CAMPUS, cls.bystander,
                                           "assignment_ack")

    def tearDown(self):
        self.assertEqual(self._open_kinds(self.bystander), ["assignment_ack"])
        self.assertTrue(self._flag(self.bystander))
        self.assertEqual(self._rival_now(), self.rival_was)

    # ── builders and reads of this module ────────────────────────────────
    def _told(self, card):
        """A card's refusal told: the beat opens its follow-up. Returns the
        refused notice and the follow-up."""
        notice = self._refused_in(card)
        self.assertEqual(self._race_beat(), {})
        (task,) = self._refused_tasks(card, open_only=True)
        return notice, task

    def _refused_tasks(self, card, open_only=False):
        return [t for (t,) in self.conn.execute(
            "SELECT task_id::text FROM spine.escalation_tasks WHERE "
            "tenant_id = %s AND card_id = %s AND kind = %s"
            + (" AND resolved_at IS NULL" if open_only else "")
            + " ORDER BY opened_at, task_id", (CAMPUS, card, REFUSED))]

    def _seals_on(self, task):
        """`[(notice, code, opening)]` sealed against `task`, in order."""
        return [tuple(r) for r in self.conn.execute(
            "SELECT payload->>'notice_id', payload->>'code', "
            "(payload->>'opening')::boolean FROM spine.event_staging "
            "WHERE tenant_id = %s AND literal = %s AND payload->>'kind' = %s "
            "AND payload->>'task_id' = %s ORDER BY staging_seq",
            (CAMPUS, LITERAL, REFUSED, task))]

    def _seen_beat(self, seen):
        """`_race_beat`, its backend recorded before it runs."""
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        try:
            conn.execute("SELECT set_config('app.tenant_id',%s,false)",
                         (CAMPUS,))
            seen["pid"] = conn.info.backend_pid
            seen["entered"].set()
            return worker.beat(conn, tenant_id=CAMPUS, adapter=None,
                               understanding=None, sign=None,
                               window_at=lambda now: "business_hours",
                               now=NOW, send_clock=sf.SEND_AT)["errors"]
        finally:
            conn.close()

    def _seal_park(self, card, park):
        """The sweep's `_seal` parked after it writes on `card` (first
        arrival only), holding the card."""
        real = restore_reach._seal

        def wrapped(cur, **kw):
            out = real(cur, **kw)
            if str(kw.get("card_id")) == card:
                park.park(cur.connection)
            return out
        return mock.patch.object(restore_reach, "_seal", wrapped)

    _places_used = 0

    def _living_told(self):
        """`test_living_audience.py`'s `_own_notice` on a hall of its own
        (main's `_living_card`), with a refusal told on the card BEFORE the
        newcomer arrives: the follow-up is open, and the next beat parks."""
        place = PLACES[type(self)._places_used]
        type(self)._places_used += 1
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (CAMPUS,))
            card = str(cur.fetchone()[0])
        drafted = sf.draft.assess_and_draft(
            self.conn, tenant_id=CAMPUS, card_id=card, entities=[place],
            owner_ref=loop.DESK, now=NOW)
        notice = str(drafted["notice_id"])
        sf.record_approval(self.conn, tenant_id=CAMPUS, notice_id=notice,
                           approver_ref=loop.SEAT,
                           reason="the outage affects this hall")
        out = self._beat(wire=loop.FakeWire())
        self.assertEqual(out["errors"], {}, out)
        self._told(card)
        la._member(self.conn, f"r4-{place[-1]}-newcomer", place)
        return card

    # ── (R1) the opposite order: the sibling's answer holds the card ─────
    def test_a_the_SWEEP_waits_on_a_SIBLINGS_answer_then_opens_its_follow_up(
            self):
        """The card's only clock is answered and parks after its clearing
        statement, holding the card; the sweep, about to tell a refused
        notice on it, is seen waiting on that answer. Both land; the
        follow-up opens and the flag ends raised over it."""
        card = self._card("received", report=True)
        notice = self._refused_in(card)
        t1 = self._clock(card, "notice_draft")
        before = self._deadlocks()
        park, seen = sf._Park(), {"entered": threading.Event()}
        answers = sf._Answers({t1: (sf._after(CLEARING), park)})
        with answers.patched():
            try:
                at, aout = self._thread(lambda: self._answer(t1))
                self.assertTrue(park.reached.wait(30))
                bt, bout = self._thread(lambda: self._seen_beat(seen))
                self.assertTrue(seen["entered"].wait(30))
                how = self._blocked_or_done(seen["pid"], park.pid, bt)
            finally:
                park.release.set()
            answered = self._joined(at, aout)
            beat = self._joined(bt, bout)
        self._wait_gone([park.pid, seen["pid"]])
        self.assertEqual(how, "blocked",
                         "the sweep never waited on the answer holding the "
                         "card")
        self.assertEqual(answered, (200, {**OK, "task_id": t1}))
        self.assertEqual(beat, {})
        self.assertEqual(self._deadlocks(), before)
        self.assertEqual(self._answered(t1), (True, SEATS[0], REASON))
        (follow_up,) = self._refused_tasks(card)
        self.assertEqual(self._open_kinds(card), [REFUSED])
        self.assertEqual(self._seals_on(follow_up),
                         [(notice, UNREADABLE, True)])
        self.assertTrue(self._flag(card), "the flag is down over the "
                        "refusal's open follow-up")
        self.assertEqual(self._lane(card), [(follow_up, REFUSED)])
        self._rule(card, "after the sweep waited")

    # ── (R2) the refusal's clock and a sibling, answered at once ────────
    def test_b_the_REFUSALS_clock_and_a_SIBLING_answered_at_once_both_orders(
            self):
        """ONE table: with no rider and with a rider, the refusal's answer
        first and the sibling's first. The first parks after its clearing
        statement; the second is seen waiting on it (the advisory lock).
        With no rider the flag ends false and the card closes by its lawful
        door; with a rider the answer's reopened follow-up keeps it raised
        and the close is refused with the store's whole sentence."""
        for rider in (False, True):
            for first in ("refusal", "sibling"):
                with self.subTest(rider=rider, first=first):
                    card = self._card("received", report=True)
                    x, tr = self._told(card)
                    if rider:
                        y = self._refused_in(card)
                        self.assertEqual(self._race_beat(), {})
                        self.assertEqual(self._seals_on(tr), [
                            (x, UNREADABLE, True), (y, UNREADABLE, False)])
                    tx = self._clock(card, "notice_draft")
                    one, two = (tr, tx) if first == "refusal" else (tx, tr)
                    before = self._deadlocks()
                    park = sf._Park()
                    answers = sf._Answers({one: (sf._after(CLEARING), park)})
                    with answers.patched():
                        try:
                            at, aout = self._thread(lambda: self._answer(one))
                            self.assertTrue(park.reached.wait(30))
                            bt, bout = self._thread(lambda: self._answer(
                                two, SEATS[1]))
                            self.assertTrue(answers.entered(two).wait(30))
                            how = self._blocked_or_done(
                                answers.pid(two), park.pid, bt)
                        finally:
                            park.release.set()
                        replies = [self._joined(at, aout),
                                   self._joined(bt, bout)]
                    self._wait_gone(answers.pids)
                    self.assertEqual(replies, [(200, {**OK, "task_id": one}),
                                               (200, {**OK, "task_id": two})])
                    self.assertEqual(self._deadlocks(), before)
                    self.assertEqual(self._answered(one),
                                     (True, SEATS[0], REASON))
                    self.assertEqual(self._answered(two),
                                     (True, SEATS[1], REASON))
                    if not rider:
                        self.assertEqual(self._open_kinds(card), [])
                        self.assertFalse(
                            self._flag(card), "every clock was answered and "
                            "the flag stayed raised")
                        self.assertEqual(self._holds_tasks(card), [])
                        self.assertEqual(self._lane(card), [])
                        self.assertEqual(self._not_campus(card), (200, {
                            "disposed": "not_campus", "card_id": card}))
                    else:
                        (_tr, reopened) = self._refused_tasks(card)
                        self.assertEqual(self._open_kinds(card), [REFUSED])
                        self.assertEqual(self._seals_on(reopened),
                                         [(y, UNREADABLE, True)])
                        self.assertTrue(self._flag(card), "the flag is down "
                                        "over the reopened follow-up")
                        self.assertEqual(self._lane(card),
                                         [(reopened, REFUSED)])
                        self.assertEqual(self._not_campus(card),
                                         (409, {"detail": ESCALATION_409}))
                    self._rule(card, f"rider={rider} first={first}")
                    self.assertEqual(how, "blocked",
                                     "the second answer did not wait on the "
                                     "first")

    # ── (R3) the refusal's answer against every opener, both orders ──────
    def _rows(self):
        """One row per production caller of `escalation.open_task`: how to
        set up a card whose refusal's follow-up is open beside that caller's
        pending act, the act, how to park it holding the card, how to see
        its backend when it waits, its answer, and the clocks open after."""
        def sweep():
            card = self._card("received", report=True)
            self._told(card)
            self._aged(card)
            return card, None

        def ride():
            card, token = self._ride_back_card()
            self._told(card)
            return card, token

        def told_twice():
            card = self._card("received", report=True)
            self._told(card)
            return card, self._refused_in(card)

        def beat_spy(_ctx, seen):
            return (lambda: self._seen_beat(seen)), contextlib.nullcontext()

        def no_spy(token, seen):
            real = ride_back._lock

            def lock(cur, tenant_id, ask_id):
                if "pid" not in seen:
                    seen["pid"] = cur.connection.info.backend_pid
                    seen["entered"].set()
                return real(cur, tenant_id, ask_id)
            return ((lambda: self._no(token)),
                    mock.patch.object(ride_back, "_lock", lock))

        return {
            ("packages/spine/escalation.py", "_open"): {
                "setup": sweep, "act": lambda _c: self._race_beat(),
                "spy": beat_spy, "says": {},
                "park": lambda card, p: self._opener_patch(
                    escalation, card, park=p),
                "after": ["card_waiting_received"]},
            ("packages/spine/ride_back.py", "answer"): {
                "setup": ride, "act": lambda token: self._no(token),
                "spy": no_spy, "says": (200, True),
                "park": lambda card, p: self._opener_patch(
                    ride_back, card, park=p),
                "after": ["ride_back_negatives"]},
            ("packages/spine/notify/living_audience.py", "_observe"): {
                "setup": lambda: (self._living_told(), None),
                "act": lambda _c: self._race_beat(),
                "spy": beat_spy, "says": {},
                "park": lambda card, p: self._opener_patch(
                    living_audience, card, park=p),
                "after": [la.PARK_KIND]},
            # on a card whose refusal's follow-up is open, the sweep's one
            # writer of it RIDES that follow-up (opener first), or opens a
            # new one once the answer lowered it (answer first)
            ("packages/spine/notify/restore_reach.py", "_open_follow_up"): {
                "setup": told_twice, "act": lambda _c: self._race_beat(),
                "spy": beat_spy, "says": {},
                "park": self._seal_park, "after": [REFUSED]},
        }

    def test_c_the_REFUSALS_answer_against_EVERY_opener_in_BOTH_orders(self):
        rows = self._rows()
        self.assertEqual(
            set(rows), sf._openers(),
            "the production callers of escalation.open_task are not the "
            "rows of this table: decide the new caller's row")
        for key, row in sorted(rows.items()):
            for first in ("opener", "answer"):
                with self.subTest(opener=key, first=first):
                    card, ctx = row["setup"]()
                    (tr,) = self._refused_tasks(card, open_only=True)
                    before = self._deadlocks()
                    park = sf._Park()
                    if first == "opener":
                        answers = sf._Answers()
                        with answers.patched(), row["park"](card, park):
                            try:
                                ot, oout = self._thread(
                                    lambda: row["act"](ctx))
                                self.assertTrue(park.reached.wait(60))
                                at, aout = self._thread(
                                    lambda: self._answer(tr))
                                self.assertTrue(answers.entered(tr).wait(30))
                                how = self._blocked_or_done(
                                    answers.pid(tr), park.pid, at)
                            finally:
                                park.release.set()
                            said = self._joined(ot, oout)
                            answered = self._joined(at, aout)
                        self._wait_gone([park.pid, *answers.pids])
                    else:
                        answers = sf._Answers({tr: (sf._after(CLEARING),
                                                    park)})
                        seen = {"entered": threading.Event()}
                        act, spy = row["spy"](ctx, seen)
                        observed = threading.Event()
                        real_observe = worker.observe_standing_notices

                        def observe(conn, **kw):
                            try:
                                return real_observe(conn, **kw)
                            finally:
                                observed.set()
                        with answers.patched(), spy, mock.patch.object(
                                worker, "observe_standing_notices", observe):
                            try:
                                at, aout = self._thread(
                                    lambda: self._answer(tr))
                                self.assertTrue(park.reached.wait(30))
                                ot, oout = self._thread(act)
                                self.assertTrue(seen["entered"].wait(60))
                                if key[1] == "_observe":
                                    # its own 250 ms lock timeout: it yields
                                    # to the held card; the sweep then waits
                                    self.assertTrue(observed.wait(30))
                                how = self._blocked_or_done(
                                    seen["pid"], park.pid, ot)
                            finally:
                                park.release.set()
                            answered = self._joined(at, aout)
                            said = self._joined(ot, oout)
                        self._wait_gone([park.pid, seen["pid"]])
                    self.assertEqual(how, "blocked", f"{key} {first}: the "
                                     "later act did not wait on the card")
                    self.assertEqual(answered, (200, {**OK, "task_id": tr}))
                    self.assertEqual(said, row["says"])
                    self.assertEqual(self._deadlocks(), before,
                                     "a deadlock was counted")
                    self.assertEqual(self._answered(tr),
                                     (True, SEATS[0], REASON))
                    if key[1] == "_observe" and first == "answer":
                        # it yielded: nothing parked on this beat, and the
                        # next beat parks
                        self.assertEqual(self._open_kinds(card), [])
                        self._rule(card, "the living audience yielded")
                        self.assertEqual(self._race_beat(), {})
                    self.assertEqual(self._open_kinds(card), row["after"])
                    if key[1] == "_open_follow_up":
                        (_tr, new) = self._refused_tasks(card)
                        self.assertEqual(self._seals_on(new),
                                         [(ctx, UNREADABLE, True)])
                    self._rule(card, f"{key} {first}")

    # ── (R4) the reopen's card lock comes BEFORE the advisory lock ───────
    def test_d_a_later_NO_a_SIBLINGS_answer_and_the_REFUSALS_answer_together(
            self):
        """A reporter's later No holds the card (parked before it opens its
        clock). The refusal's answer is seen waiting on it, for the card.
        A seat then answers the card's open `ride_back_negatives` clock: it
        must land without waiting, because the refusal's answer holds no
        advisory lock while it waits for the card. (Took the other way, the
        three wait in a cycle: the No on the sibling's task row, the sibling
        on the advisory lock, the refusal's answer on the card.) All three
        land; no deadlock; the No's new clock is open and the flag raised."""
        card, token = self._ride_back_card()
        _x, tr = self._told(card)
        trb = self._clock(card, "ride_back_negatives")
        before = self._deadlocks()
        park, seen = sf._Park(), {"entered": threading.Event()}
        answers = sf._Answers()
        with answers.patched(), self._opener_patch(
                ride_back, card, park=park, seen=seen, before=True):
            try:
                nt, nout = self._thread(lambda: self._no(token))
                self.assertTrue(park.reached.wait(30))
                rt, rout = self._thread(lambda: self._answer(tr))
                self.assertTrue(answers.entered(tr).wait(30))
                how_refusal = self._blocked_or_done(answers.pid(tr),
                                                    park.pid, rt)
                st, sout = self._thread(lambda: self._answer(trb, SEATS[1]))
                self.assertTrue(answers.entered(trb).wait(30))
                how_sibling = self._blocked_or_done(
                    answers.pid(trb), [park.pid, answers.pid(tr)], st)
            finally:
                park.release.set()
            said = self._joined(nt, nout)
            replies = [self._joined(rt, rout), self._joined(st, sout)]
        self._wait_gone([park.pid, *answers.pids])
        self.assertEqual(self._deadlocks(), before, "a deadlock was counted")
        self.assertEqual(replies, [(200, {**OK, "task_id": tr}),
                                   (200, {**OK, "task_id": trb})])
        self.assertEqual(said, (200, True))
        self.assertEqual(self._answered(tr), (True, SEATS[0], REASON))
        self.assertEqual(self._answered(trb), (True, SEATS[1], REASON))
        self.assertEqual(self._open_kinds(card), ["ride_back_negatives"])
        self.assertTrue(self._flag(card))
        self._rule(card, "after the three")
        self.assertEqual((how_refusal, how_sibling), ("blocked", "done"),
                         "the sibling's answer waited behind the refusal's")

    # ── (R5) a caller under REPEATABLE READ ─────────────────────────────
    def _rr(self):
        conn = psycopg.connect(db_util.DSN)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id',%s,false)",
                     (CAMPUS,))
        conn.commit()
        conn.isolation_level = IsolationLevel.REPEATABLE_READ
        return conn

    def test_e_a_REPEATABLE_READ_caller_while_the_sweep_seals_a_rider(self):
        """The sweep has sealed a second notice as a rider on the open
        follow-up and holds the card (parked after its seal); a caller whose
        connection runs REPEATABLE READ answers the follow-up and is seen
        waiting on the sweep. The answer reads the rider written after its
        transaction began and reopens it, so the close in the same breath is
        refused with the store's whole sentence."""
        card = self._card("received", report=True)
        x, tr = self._told(card)
        y = self._refused_in(card)
        conn = self._rr()
        pid = conn.info.backend_pid
        before = self._deadlocks()
        park = sf._Park()
        with self._seal_park(card, park):
            try:
                st, sout = self._thread(self._race_beat)
                self.assertTrue(park.reached.wait(60))
                at, aout = self._thread(lambda: escalation.resolve_stale_task(
                    conn, tenant_id=CAMPUS, task_id=tr, actor_ref=SEATS[0],
                    reason=REASON))
                how = self._blocked_or_done(pid, park.pid, at)
            finally:
                park.release.set()
            self.assertEqual(self._joined(st, sout), {})
            self.assertIsNone(self._joined(at, aout))
        self.assertEqual(how, "blocked")
        self.assertEqual(self._deadlocks(), before)
        self.assertEqual(self._seals_on(tr), [(x, UNREADABLE, True),
                                              (y, UNREADABLE, False)])
        self.assertEqual(self._not_campus(card),
                         (409, {"detail": ESCALATION_409}),
                         "the card closed over a rider its answer never read")
        (_tr, reopened) = self._refused_tasks(card)
        self.assertEqual(self._seals_on(reopened), [(y, UNREADABLE, True)])
        self.assertEqual(self._open_kinds(card), [REFUSED])
        self._rule(card, "after the REPEATABLE READ answer")

    def test_e_a_REPEATABLE_READ_snapshot_already_taken_is_refused_whole(
            self):
        """A caller inside a REPEATABLE READ transaction that already read
        (its snapshot taken) cannot have its answer moved to READ COMMITTED:
        the answer is refused with PostgreSQL's own sentence, and nothing of
        it is written (the follow-up open, the flag raised, no seal)."""
        card = self._card("received", report=True)
        x, tr = self._told(card)
        conn = self._rr()
        conn.execute("SELECT 1")
        with self.assertRaises(psycopg.errors.ActiveSqlTransaction) as caught:
            escalation.resolve_stale_task(
                conn, tenant_id=CAMPUS, task_id=tr, actor_ref=SEATS[0],
                reason=REASON)
        conn.rollback()
        self.assertEqual(caught.exception.diag.message_primary,
                         "SET TRANSACTION ISOLATION LEVEL must be called "
                         "before any query")
        self.assertEqual(self._answered(tr), (False, None, None))
        self.assertEqual(self._seals_on(tr), [(x, UNREADABLE, True)])
        self.assertEqual(self._open_kinds(card), [REFUSED])
        self.assertTrue(self._flag(card))


for _name in _BORROWED:
    setattr(RefusedAmongTheLocks, _name,
            vars(sf.StaleFlagFollowsOpenClocks)[_name])


# ── (R6) the salts table's walls ──────────────────────────────────────────
class TheSaltsTable(_ByWho):
    """Two campuses, each with salts of its own: this campus's through the
    sweep, the other's by fixture rows as the owner (its people are not
    readable on this campus's hall builders). The runtime role of each sees
    and writes its own campus's rows only; the guard refuses a TRUNCATE, and
    an UPDATE and a DELETE in replica mode too; a salt is 32 bytes."""

    LOGIN = "li844r4_login"

    def _theirs(self, n):
        """`n` notices on another campus's card (an unreadable audience,
        ended by rows), each given a salt by the owner."""
        notices = []
        self._q("SELECT set_config('app.tenant_id',%s,false)", (OTHER,))
        try:
            card = self.card(tenant=OTHER)
            for i in range(n):
                notices.append(self.refused(card, UNREADABLE,
                                            state="dispatch_expired",
                                            tenant=OTHER)[0])
        finally:
            self._q("SELECT set_config('app.tenant_id',%s,false)", (T,))
        return notices

    def _rows_as(self, conn):
        return sorted(tuple(r) for r in conn.execute(
            "SELECT tenant_id::text, notice_id::text FROM "
            "spine.last_inch_refusal_salts").fetchall())

    def _insert(self, conn, tenant, notice, size=32):
        conn.execute("INSERT INTO spine.last_inch_refusal_salts (tenant_id, "
                     "notice_id, salt) VALUES (%s,%s,%s)",
                     (tenant, notice, bytes(range(size))))

    def test_f_each_campus_reads_and_writes_its_own_salts_and_the_guard_holds(
            self):
        self._q("INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,'li844r4-other','Other College "
                "(synthetic)',true)", (OTHER,))
        # this campus: two refused notices with people, told by the sweep
        card = self.card()
        x = self.refused(card, NEED, 1, **LIVE)[0]
        y = self.refused(card, NEED, 2, owner="r-okafor", **LIVE)[0]
        z = self.refused(self.card(), UNREADABLE, state="dispatch_expired")[0]
        app = self._app("li844r4-salts")
        self.beat(app)
        # the other campus: three notices, two with salts of their own
        o1, o2, o3 = self._theirs(3)
        for o in (o1, o2):
            self._insert(self.conn, OTHER, o)
        their_app = self._app("li844r4-theirs", OTHER)
        ours = sorted([(T, x), (T, y)])
        theirs = sorted([(OTHER, o1), (OTHER, o2)])
        self.assertEqual(self._rows_as(self.conn), sorted(ours + theirs))
        kept = self.salts(x, y, o1, o2)
        self.assertEqual(len(kept), 4)
        with self.subTest("each runtime role reads its own campus's rows"):
            self.assertEqual(self._rows_as(app), ours)
            self.assertEqual(self._rows_as(their_app), theirs)
        with self.subTest("a row for another campus is refused, both ways"):
            for conn, tenant, notice in ((app, OTHER, o3),
                                         (their_app, T, z)):
                with self.assertRaises(
                        psycopg.errors.InsufficientPrivilege) as caught:
                    self._insert(conn, tenant, notice)
                self.assertEqual(caught.exception.diag.message_primary,
                                 ROW_SECURITY)
            # the same rows on their own campus are written (and rolled
            # back): the refusal is the campus, not the row
            for conn, tenant, notice in ((their_app, OTHER, o3),
                                         (app, T, z)):
                with conn.transaction():
                    self._insert(conn, tenant, notice)
                    self.assertIn((tenant, notice), self._rows_as(conn))
                    raise psycopg.Rollback()
        with self.subTest("a salt is 32 bytes"):
            for size in (31, 33, 0):
                with self.assertRaises(psycopg.errors.CheckViolation) as c:
                    self._insert(app, T, z, size)
                self.assertEqual(c.exception.diag.constraint_name,
                                 "last_inch_refusal_salt_is_32_bytes")
        with self.subTest("a TRUNCATE is refused"):
            with self.assertRaises(psycopg.errors.CheckViolation) as caught:
                self._q("TRUNCATE spine.last_inch_refusal_salts")
            self.assertEqual(caught.exception.diag.message_primary, KEPT)
        for sql in ("UPDATE spine.last_inch_refusal_salts SET salt = "
                    "decode(repeat('ab', 32), 'hex') WHERE notice_id = %s",
                    "DELETE FROM spine.last_inch_refusal_salts "
                    "WHERE notice_id = %s"):
            for notice in (x, o1):
                with self.subTest("refused in replica mode",
                                  sql=sql.split()[0], notice=notice):
                    with self.assertRaises(
                            psycopg.errors.CheckViolation) as caught:
                        with self.conn.transaction():
                            self._q("SET LOCAL session_replication_role = "
                                    "replica")
                            self.assertEqual(self._q(
                                "SHOW session_replication_role"),
                                [("replica",)])
                            self._q(sql, (notice,))
                    self.assertEqual(caught.exception.diag.message_primary,
                                     KEPT)
        self.assertEqual(self._rows_as(self.conn), sorted(ours + theirs))
        self.assertEqual(self.salts(x, y, o1, o2), kept)



if __name__ == "__main__":
    unittest.main()
