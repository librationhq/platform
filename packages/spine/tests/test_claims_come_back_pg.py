"""A notice whose worker died goes out on another worker's beat, each person texted once.

A worker claims an approved notice, and only later, in one transaction, marks it executed and writes a row per person;
the provider is called after that. A worker that died in between left the notice `claimed`, and nobody was told. The
ways the return of such a claim can go wrong are the witnesses here: it never comes back; it is taken from a worker
that still lives; a person is texted twice; the notice that costs a worker each time holds the others back, or is itself
given up; a dropped connection is taken for a dead worker; a notice refused on every beat holds the others back, or loses its place for
good; the cost grows with the notices sent before.

Every beat is `worker.beat` or its dispatch organ, on the shipped role (`spine_app`, row-level security on). A worker's
death is its connection cut at the server between the claim and the mint, or in the checks before the claim. Time passes
by moving the lease and the last try back, or on the test database's own clock; nothing sleeps. Fictional data only.
"""
import os
import pathlib
import sys
import threading
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402
from psycopg.types.json import Jsonb  # noqa: E402

from packages.spine import page_delivery, worker  # noqa: E402
from packages.spine.notify import dispatch as dispatch_mod  # noqa: E402
from packages.spine.notify import lifecycle  # noqa: E402
from packages.spine.notify import send as send_mod  # noqa: E402
from packages.spine.notify import serious_event as se  # noqa: E402
from packages.spine.notify.budget import SEND_BUDGET_SECONDS, SendBudget  # noqa: E402
from packages.spine.notify.dispatch import (  # noqa: E402
    EpochStale, claim_for_send, prepare_proceed_to_wire)
from packages.spine.tests import db_util  # noqa: E402
# A module, not its class: a TestCase imported here would be run here too.
from packages.spine.tests import test_wired_worker as ww  # noqa: E402
from packages.spine.tests import wired_campus as wc  # noqa: E402

T1 = wc.T1
LEASE = 60        # `run_send`'s
GRACE = 30        # PS-5's
LONGEST = 300     # the longest wait after a lease


class _Counting(psycopg.Cursor):
    """Every statement this connection runs, for the guard on growth."""

    seen: list = []

    def execute(self, query, params=None, **kw):
        type(self).seen.append(" ".join(str(query).split()))
        return super().execute(query, params, **kw)


class ClaimsComeBack(ww._Wired):
    def setUp(self):
        db_util.start_db()      # a fresh campus: no test meets another's notices
        self.conn = psycopg.connect(db_util.DSN, autocommit=True)   # the superuser: fixture and reading
        self.addCleanup(self.conn.close)
        self.ontology = wc.open_release(self.conn)
        wc.set_roster(self.client)

    # ── helpers ──────────────────────────────────────────────────────
    def worker_connection(self, **kw):
        conn = psycopg.connect(make_conninfo(db_util.DSN, options="-c role=spine_app"), autocommit=True, **kw)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
        return conn

    def notice(self, *names, **kw):
        notice, phones = self.approved({self.letters(n): {} for n in names}, **kw)
        return notice, sorted(phones.values())

    def armed_item(self, notice):
        """Its rail item, as `_arm_approved` leaves it."""
        worker._arm_approved(self.conn, tenant_id=T1)
        return self.item(notice)[0]

    def armed(self, *names, **kw):
        notice, phones = self.notice(*names, **kw)
        return self.armed_item(notice), phones

    def item(self, notice):
        return self.conn.execute(
            "SELECT outbox_id::text, state, claimant, attempt_count FROM spine.outbox "
            "WHERE tenant_id = %s AND payload_ref->>'notice_id' = %s", (T1, notice)).fetchone()

    def lease_over_for(self, seconds):
        """Every claim's lease ran out `seconds` ago, and its try began with it. Set anew before each look, so that a
        slow machine adds only the time between two statements."""
        self.conn.execute(
            "UPDATE spine.outbox SET claimed_at = clock_timestamp() - make_interval(secs => %s), "
            "lease_expires_at = clock_timestamp() - make_interval(secs => %s) WHERE state = 'claimed'",
            (LEASE + seconds, seconds))
        self.tried_before(LEASE + seconds)

    def tried_before(self, seconds):
        """Every last try began `seconds` ago."""
        self.conn.execute(
            "UPDATE spine.outbox SET payload_ref = payload_ref || jsonb_build_object('tried_at', clock_timestamp() - "
            "make_interval(secs => %s)) WHERE state IN ('pending', 'claimed') AND payload_ref ? 'tried_at'", (seconds,))

    def older(self, notice, minutes):
        self.conn.execute("UPDATE spine.outbox SET created_at = now() - make_interval(mins => %s) "
                          "WHERE payload_ref->>'notice_id' = %s", (minutes, notice))

    def cap(self, people):
        """The most people one signature reaches: a notice to more is refused before it is claimed."""
        self.conn.execute("UPDATE spine.send_policy SET value = %s WHERE policy_key = 'blast_radius_cap'",
                          (Jsonb({"cap": people, "window_seconds": 86400}),))

    def noon(self):
        """It is noon on this campus: quiet hours are not the matter."""
        offset = 12 - datetime.now(timezone.utc).hour
        self.conn.execute("UPDATE spine.tenants SET timezone = %s WHERE tenant_id = %s",
                          (f"Etc/GMT{-offset:+d}" if offset else "UTC", T1))

    def own(self, notice, key):
        return self.conn.execute("SELECT payload_ref->%s FROM spine.outbox WHERE payload_ref->>'notice_id' = %s",
                                 (key, notice)).fetchone()[0]

    def die_in_the_checks_of(self, notice, wire, beats, name=None):
        """So many beats, each cut off in the checks of `notice`, before the claim is written: of a new worker each time,
        or all of the one living worker `name`. Returns how many were cut off."""
        ended, real = 0, dispatch_mod.current_epoch

        def cut(c, **kw):
            if kw["notice_id"] == notice:
                self.conn.execute("SELECT pg_terminate_backend(%s, 5000)", (c.info.backend_pid,))
            return real(c, **kw)
        with mock.patch.object(dispatch_mod, "current_epoch", cut):
            for _ in range(beats):
                try:
                    self.run_beat(self.worker_connection(), wire, name or f"w{uuid.uuid4()}")
                except psycopg.OperationalError:
                    ended += 1
        return ended

    def run_beat(self, conn, wire, name, **kw):
        return worker.beat(conn, tenant_id=T1, adapter=wire, now=wc.NOW, claimant=name, **kw)

    def die_on(self, notice, wire):
        """One beat of a new worker, whose connection is cut after it claimed `notice` and before it minted a row."""
        conn, name = self.worker_connection(), f"w{uuid.uuid4()}"
        real = send_mod.prepare_proceed_to_wire

        def cut(c, **kw):
            if kw["outbox_id"] == self.item(notice)[0]:
                self.conn.execute("SELECT pg_terminate_backend(%s, 5000)", (c.info.backend_pid,))
            return real(c, **kw)
        with mock.patch.object(send_mod, "prepare_proceed_to_wire", cut), \
                self.assertRaises(psycopg.OperationalError):
            self.run_beat(conn, wire, name)
        self.assertEqual(self.item(notice)[1:3], ("claimed", name))

    def lost(self, outbox, workers):
        """The item as it stands after so many workers died of it."""
        self.conn.execute("UPDATE spine.outbox SET payload_ref = payload_ref || jsonb_build_object('claims_lost', "
                          "%s::int) WHERE outbox_id = %s", (workers, outbox))

    def mark(self):
        return self.conn.execute("SELECT last_beat_at FROM spine.tenants WHERE tenant_id = %s", (T1,)).fetchone()[0]

    def serious_event(self):
        se.activate_serious_event_mode(self.conn, tenant_id=T1, actor_ref=wc.SEAT, reason="a fictional storm",
                                       now=datetime.now(timezone.utc) - timedelta(minutes=1), ttl_minutes=60)

    def scheduled(self):
        """The rail's order as the dispatch organ meets it, with the mode's own order where it applies."""
        batch = worker.prioritize_pending_dispatches(self.conn, tenant_id=T1, now=datetime.now(timezone.utc))
        if batch.mode_applied:
            return [it.outbox_id for it in batch.scheduled]
        return [row[0] for row in worker._pending_items(self.conn, tenant_id=T1)]

    # ── it comes back, and nobody is texted twice ────────────────────
    def test_a_worker_that_DIES_after_its_claim_leaves_a_notice_the_next_worker_sends_ONCE(self):
        """First red: `[] != ['+1415555...', '+1415555...']`, the notice still `claimed` by the dead worker."""
        notice, phones = self.notice("ada", "bea")
        wire = ww.Scripted()
        self.die_on(notice, wire)
        self.assertEqual([p for p in wire.sent if p in phones], [])
        self.lease_over_for(GRACE + 1)
        successor = self.worker_connection()
        out = self.run_beat(successor, wire, "successor")
        self.assertEqual(sorted(p for p in wire.sent if p in phones), phones, out)
        self.assertEqual(out["dispatch"]["returned_claims"], [self.item(notice)[0]])
        self.assertEqual(self.item(notice)[1], "executed")
        self.assertNotIn("returned_claims", self.run_beat(successor, wire, "successor")["dispatch"])
        self.assertEqual(sorted(p for p in wire.sent if p in phones), phones, "somebody was texted twice")

    def test_a_worker_that_is_only_SLOW_keeps_its_claim_until_the_grace_is_over_and_then_cannot_send(self):
        """First red: the last beat sends nothing, the item still `claimed` by the slow worker."""
        notice, phones = self.notice("cal")
        slow, other, wire = self.worker_connection(), self.worker_connection(), ww.Scripted()
        worker._arm_approved(self.conn, tenant_id=T1)
        outbox = self.item(notice)[0]
        claim_for_send(slow, tenant_id=T1, outbox_id=outbox, claimant="slow", lease_seconds=LEASE)
        for when, seconds in (("inside its lease", -LEASE), ("inside the grace", 0)):
            with self.subTest(when):
                self.lease_over_for(seconds)
                out = worker._dispatch(other, tenant_id=T1, adapter=wire, claimant="other")
                self.assertNotIn("returned_claims", out)
                self.assertEqual(self.item(notice)[1:], ("claimed", "slow", 0))
        self.lease_over_for(GRACE)
        worker._dispatch(other, tenant_id=T1, adapter=wire, claimant="other")
        self.assertEqual([p for p in wire.sent if p in phones], phones)
        with self.assertRaises(EpochStale):
            prepare_proceed_to_wire(slow, tenant_id=T1, outbox_id=outbox, claimant="slow")
        self.assertEqual(self.item(notice)[1], "executed", "the late worker undid a send")

    def test_a_worker_INSIDE_its_mint_past_its_lease_is_neither_robbed_nor_waited_for(self):
        """The mint's transaction holds the item's row. A second worker's beat, two minutes past the lease, passes
        by without waiting (its lock limit would raise), and the first one's texts go out once."""
        notice, phones = self.notice("dov", "eve")
        db_util.step_clock(0)                       # installed now: later steps lock no table
        self.addCleanup(db_util.reset_clock)
        minting, other, wire = self.worker_connection(), self.worker_connection(), ww.Scripted()
        other.execute("SET lock_timeout = '5s'")
        worker._arm_approved(self.conn, tenant_id=T1)
        outbox, inside, go_on = self.item(notice)[0], threading.Event(), threading.Event()
        real, failed = send_mod.lock_notice_parent, []

        def held(cur, **kw):                        # after the fence, before the rows, in the one transaction
            inside.set()
            go_on.wait(120)
            return real(cur, **kw)

        def mint():
            try:
                send_mod.run_send(minting, tenant_id=T1, outbox_id=outbox, claimant="minting", adapter=wire)
            except BaseException as exc:  # noqa: BLE001 - told by the assertion below
                failed.append(exc)
        with mock.patch.object(send_mod, "lock_notice_parent", held):
            thread = threading.Thread(target=mint)
            thread.start()
            try:
                self.assertTrue(inside.wait(120), failed)
                db_util.step_clock(LEASE + GRACE + 30, other)
                out = worker._dispatch(other, tenant_id=T1, adapter=wire, claimant="other")
            finally:
                go_on.set()
                thread.join(120)
        self.assertEqual(failed, [])
        self.assertNotIn("returned_claims", out)
        worker._dispatch(other, tenant_id=T1, adapter=wire, claimant="other")
        self.assertEqual(sorted(p for p in wire.sent if p in phones), phones)

    # ── the notice that costs a worker each time ─────────────────────
    def test_a_notice_that_has_cost_THREE_workers_is_tried_after_everybody_else(self):
        """The fourth worker dies of it too, but only after the other notice, the pages and the beat's mark; and a
        fifth that does not die of it sends it. The same while a serious event is on, whose own order puts the oldest
        first.

        First red: the claim never comes back, so the second worker does not even meet it."""
        for mode in (False, True):
            with self.subTest(serious_event=mode):
                if mode:
                    self.setUp()
                    self.serious_event()
                deadly, its_people = self.notice("flo")
                wire = ww.Scripted()
                for _ in range(3):
                    self.die_on(deadly, wire)
                    self.lease_over_for(LONGEST + 1)
                other, others_people = self.notice("gus")
                wc.breach_page(self.conn)
                before = wc.db_now(self.conn)
                self.die_on(deadly, wire)
                self.assertEqual([p for p in wire.sent if p in others_people], others_people)
                self.assertIn(wc.EP_ONCALL, wire.sent)
                self.assertGreater(self.mark(), before)
                self.assertEqual([p for p in wire.sent if p in its_people], [])
                self.lease_over_for(LONGEST + 1)
                out = self.run_beat(self.worker_connection(), wire, "survivor")
                self.assertEqual([p for p in wire.sent if p in its_people], its_people, out)
                self.assertEqual(out["dispatch"]["held_back"], {self.item(deadly)[0]: 4})
                self.assertIn(deadly, [d["notice_id"] for d in out["dispatch"]["dispatched"]])
                self.assertEqual(out["errors"], {})

    def test_a_beat_whose_BUDGET_is_spent_still_begins_it_and_the_next_beat_texts_its_people(self):
        """Else a campus that is always busy would never reach it. No wire is opened on the spent budget: another
        worker's sweep could take the call for a stuck one (`notify/budget.py`)."""
        outbox, phones = self.armed("nan")
        self.lost(outbox, 3)
        conn, wire = self.worker_connection(), ww.Scripted()
        out = self.run_beat(conn, wire, "w", send_budget=SendBudget(0))
        self.assertEqual([p for p in wire.sent if p in phones], [])
        self.assertEqual([d["over_budget"] for d in out["dispatch"]["dispatched"]], [1], out)
        self.run_beat(conn, wire, "w")
        self.assertEqual([p for p in wire.sent if p in phones], phones)

    def test_its_calls_end_before_another_workers_sweep_could_take_them_for_stuck(self):
        """The last act keeps the dispatch organ's own instant AND its own budget. The first notice's text takes 20 of
        the 30 seconds, so the last act has 10: it opens one wire, whose call takes 20 more, and leaves its other two
        people for the next beat. A second worker looks at the end of each call and finds nothing to call stuck; it
        would send that text again. On a fresh budget a third call would begin, and end 60 s after its stamp."""
        _, first = self.notice("oda")
        outbox, phones = self.armed("pia", "quy", "ron")
        self.lost(outbox, 3)
        other, clock, instant = self.worker_connection(), ww.VirtualClock(), datetime.now(timezone.utc)
        opened, swept, start = [], [], clock()

        def slow(_endpoint):
            opened.append(clock() - start)
            clock.t += 20
            swept.append(send_mod.mark_ambiguous(
                other, tenant_id=T1, older_than_seconds=send_mod.SEND_UNKNOWN_SECONDS,
                send_clock=instant + timedelta(seconds=clock() - start + 1)))
        conn, wire = self.worker_connection(), ww.Scripted(during=slow)
        out = self.run_beat(conn, wire, "w", send_clock=instant,
                            send_budget=SendBudget(SEND_BUDGET_SECONDS, clock=clock))
        self.assertEqual((wire.sent[0], len(wire.sent)), (first[0], 2), out)
        self.assertEqual((opened, swept), ([0, 20], [0, 0]))
        self.assertEqual([d["over_budget"] for d in out["dispatch"]["dispatched"] if "over_budget" in d], [2], out)
        wire.during = None
        self.run_beat(conn, wire, "w")
        self.assertEqual(sorted(wire.sent), sorted(first + phones), "somebody was texted twice, or not at all")

    def test_a_STOP_asked_during_the_last_act_begins_no_other_notice(self):
        """The next worker finds it `pending`. Begun after the stop, it could be cut in the middle and count as one
        more worker lost."""
        (first, phones), (second, _) = self.armed("vic"), self.armed("wyn")
        for outbox in (first, second):
            self.lost(outbox, 3)
        asked = []
        wire = ww.Scripted(during=lambda _endpoint: asked.append(True))
        with mock.patch.object(worker, "_stop_requested", lambda: bool(asked)):
            out = self.run_beat(self.worker_connection(), wire, "w")
        self.assertEqual(wire.sent, phones, out)
        self.assertEqual(self.conn.execute("SELECT state, claimant FROM spine.outbox WHERE outbox_id = %s",
                                           (second,)).fetchone(), ("pending", None))

    def test_each_loss_doubles_the_wait_up_to_FIVE_minutes_and_the_claim_comes_back_EVERY_time(self):
        """So a notice that ends every worker ends one every few minutes, not one every minute and a half; and it is
        never given up."""
        outbox, _ = self.armed("hal")

        def wait():
            dispatch_mod.begin_try(self.conn, tenant_id=T1, outbox_id=outbox, claimant=f"w{uuid.uuid4()}")
            claim_for_send(self.conn, tenant_id=T1, outbox_id=outbox, claimant="gone", lease_seconds=LEASE)
            for waited in range(0, 2 * LONGEST, 15):
                self.lease_over_for(waited)
                if worker.return_expired_claims(self.conn, tenant_id=T1):
                    return waited
            self.fail("the claim never came back")
        self.assertEqual([wait() for _ in range(9)], [30, 60, 120, 240, 300, 300, 300, 300, 300])

    def test_a_notice_that_has_cost_FORTY_workers_is_still_tried_and_its_people_are_told(self):
        """An approved notice is never given up. The log names it and names no way out that does not exist: the console
        refuses to sign an approved notice again. A withdrawal still ends it.

        First red: after five it was not tried any more, and only a new signature was to bring it back."""
        for claimed in (False, True):
            with self.subTest(ends="after the claim" if claimed else "in the checks"):
                notice, phones = self.notice("sal")
                outbox, wire = self.armed_item(notice), ww.Scripted()
                self.lost(outbox, 39)
                if claimed:
                    self.die_on(notice, wire)
                else:
                    self.assertEqual(self.die_in_the_checks_of(notice, wire, 1), 1)
                self.lease_over_for(LONGEST + 1)
                self.tried_before(LONGEST + 1)
                with self.assertLogs(worker.log, "WARNING") as logs:
                    out = self.run_beat(self.worker_connection(), wire, "survivor")["dispatch"]
                self.assertEqual(out["held_back"], {outbox: 40}, out)
                self.assertEqual([p for p in wire.sent if p in phones], phones)
                self.assertEqual([r.getMessage() for r in logs.records if outbox in r.getMessage()],
                                 [f"beat: outbox item {outbox} has ended 40 workers and is tried last"])
        notice, _ = self.notice("tom")
        outbox, wire = self.armed_item(notice), ww.Scripted()
        self.lost(outbox, 39)
        self.die_on(notice, wire)
        r = self.client.post(f"/api/console/notices/{notice}/withdraw", json={"reason": "it was never sent"})
        self.assertEqual(r.status_code, 200, r.text)
        self.lease_over_for(LONGEST + 1)
        self.run_beat(self.worker_connection(), wire, "survivor")
        lifecycle.complete_recalls(self.conn, tenant_id=T1)
        self.assertEqual((self.item(notice)[1], wire.sent), ("dead_letter", []))

    def test_a_notice_that_ends_its_worker_IN_THE_CHECKS_before_its_claim_holds_up_nobody_else(self):
        """The checks read the campus's history, so a worker can end there too, and nothing was written yet. The
        younger notice of the same rank goes out on the second worker; the third death is followed by a wait, and from
        then on it is the last act, once in a wait, for as long as it ends its worker; and then it goes out.

        First red: 12 of 12 workers ended and the younger notice never went out."""
        deadly, its_people = self.notice("oz")
        _, phones = self.notice("pam")
        worker._arm_approved(self.conn, tenant_id=T1)
        self.older(deadly, 5)
        wire = ww.Scripted()
        self.assertEqual(self.die_in_the_checks_of(deadly, wire, 2), 2)
        self.assertEqual([p for p in wire.sent if p in phones], phones)
        self.assertEqual(self.die_in_the_checks_of(deadly, wire, 3), 1, "no wait after the third")
        for _ in range(4):
            self.tried_before(LONGEST + 1)
            _, others = self.notice("quinn")
            before = self.mark()
            self.assertEqual(self.die_in_the_checks_of(deadly, wire, 3), 1, "more than one worker in one wait")
            self.assertEqual([p for p in wire.sent if p in others], others)
            self.assertNotEqual(self.mark(), before)
        self.assertEqual(self.item(deadly)[1:], ("pending", None, 6), "the harm-risk page counts three tries and more")
        self.assertEqual([p for p in wire.sent if p in its_people], [])
        self.tried_before(LONGEST + 1)
        out = self.run_beat(self.worker_connection(), wire, "survivor")["dispatch"]
        self.assertEqual((out["held_back"], [p for p in wire.sent if p in its_people]),
                         ({self.item(deadly)[0]: 7}, its_people))

    # ── a dropped connection is no lost worker ───────────────────────
    def test_after_ANY_number_of_dropped_connections_the_first_sound_pass_tells_its_people(self):
        """One living worker, a sound urgent notice. The database drops the connection in the notice's checks; the worker
        reconnects. However often, that counts as one worker lost and not more, so there is no wait: no time passes here.

        First red: from the third drop on it waited 2 to 5 minutes, and after five it was never tried again."""
        for drops in (1, 2, 3, 5, 8):
            with self.subTest(drops=drops):
                notice, phones = self.notice("ada", "bea")
                wire = ww.Scripted()
                self.assertEqual(self.die_in_the_checks_of(notice, wire, drops, "one living worker"), drops)
                self.assertEqual(self.own(notice, "claims_lost"), 1)
                self.run_beat(self.worker_connection(), wire, "one living worker")
                self.assertEqual(sorted(p for p in wire.sent if p in phones), phones)

    def test_after_an_ODD_number_of_drops_it_keeps_its_rank_and_after_an_even_one_it_waits_for_the_last_act(self):
        """What the detour costs. The rest of each pass takes 31 of the 30 seconds for sending. After one or three drops the
        same living worker tries the notice in its rank, and its people are told before that rest. After two or four it is
        the last act: its rows are written, and its people are told one pass later."""
        real = worker._retention_clock
        for drops, passes in ((1, 1), (2, 2), (3, 1), (4, 2)):
            with self.subTest(drops=drops):
                notice, phones = self.notice("ada")
                clock, wire, told_in = ww.VirtualClock(), ww.Scripted(), 0

                def long(conn, **kw):
                    clock.t += SEND_BUDGET_SECONDS + 1
                    return real(conn, **kw)
                self.assertEqual(self.die_in_the_checks_of(notice, wire, drops, "one living worker"), drops)
                with mock.patch.object(worker, "_retention_clock", long):
                    while not wire.sent and told_in < 5:
                        told_in += 1
                        self.run_beat(self.worker_connection(), wire, "one living worker",
                                      send_budget=SendBudget(SEND_BUDGET_SECONDS, clock=clock))
                self.assertEqual((wire.sent, told_in), (phones, passes))

    def test_a_notice_that_ITSELF_ends_the_connection_lets_every_second_pass_through(self):
        """The database ends the session for this notice's sake, every time, and the worker lives. It is urgent, so it
        stands before the routine ones, the pages, the later steps and the mark. By turns it is tried in its rank and as
        the last act: nobody waits longer than one pass more, however long this goes on. Then it is cured, and goes out."""
        self.noon()
        deadly, its_people = self.notice("flo", urgency="urgent")
        wire, through, everybody = ww.Scripted(), [], []
        for _ in range(8):
            everybody += self.notice("gus", urgency="routine")[1]
            before = self.mark()
            self.assertEqual(self.die_in_the_checks_of(deadly, wire, 1, "one living worker"), 1)
            through.append((all(p in wire.sent for p in everybody), self.mark() != before))
        self.assertEqual(through, [(k in (3, 5, 7),) * 2 for k in range(1, 9)])
        self.assertEqual([p for p in wire.sent if p in its_people], [])
        self.run_beat(self.worker_connection(), wire, "one living worker")
        self.assertEqual(sorted(wire.sent), sorted(its_people + everybody), "somebody was not told, or twice")

    def test_ANOTHER_worker_tries_in_its_rank_what_cost_this_one_its_connection(self):
        """Two drops of the first worker say nothing about the second one's connection: no detour for it."""
        notice, phones = self.notice("ada")
        wire = ww.Scripted()
        self.assertEqual(self.die_in_the_checks_of(notice, wire, 2, "one living worker"), 2)
        out = self.run_beat(self.worker_connection(), wire, "another")["dispatch"]
        self.assertNotIn("held_back", out)
        self.assertEqual(wire.sent, phones)

    # ── two workers at once, and one that dispatches twice ───────────
    def test_two_workers_that_overlap_END_ONE_of_them_on_a_deadly_notice_and_not_both(self):
        """The first has set the notice aside and is in its later steps when the second begins its pass. The first still
        runs, so nothing was passed over: the second leaves it for its own last act too, dies there, and the first finds
        it tried a moment ago and leaves it alone.

        First red: the second tried it in its rank, both ended, and the count went from 3 to 5."""
        deadly, _ = self.notice("vic")
        outbox, wire = self.armed_item(deadly), ww.Scripted()
        self.lost(outbox, 3)
        first, real, ended = self.worker_connection(), worker._retention_clock, []

        def meanwhile(conn, **kw):
            if conn is first:
                ended.append(self.die_in_the_checks_of(deadly, wire, 1))
            return real(conn, **kw)
        with mock.patch.object(worker, "_retention_clock", meanwhile), self.assertLogs(worker.log, "WARNING") as logs:
            out = self.run_beat(first, wire, "first")
        self.assertEqual((ended, out["errors"], self.own(deadly, "claims_lost")), ([1], {}, 4))
        self.assertEqual([line.split(" is tried ")[1] for line in logs.output if outbox in line], ["last", "last"])

    def test_a_SECOND_dispatch_pass_in_the_same_beat_does_not_take_its_own_mark_for_passed_over(self):
        """A worker that runs its dispatch step twice in one beat meets what it set aside itself a moment ago. It is
        still to be the last act, whether the second step is given the first one's dict or one of its own."""
        deadly, its_people = self.notice("vic")
        outbox, wire, conn = self.armed_item(deadly), ww.Scripted(), self.worker_connection()
        self.lost(outbox, 3)
        same = {}
        for given in (same, same, {}):
            worker._dispatch(conn, tenant_id=T1, adapter=wire, claimant="w", held_back=given)
            self.assertEqual((given, wire.sent, self.own(deadly, "claims_lost")), ({outbox: 3}, [], 3))
        worker._dispatch_held_back(conn, same, tenant_id=T1, adapter=wire, email_adapter=None, claimant="w",
                                   send_clock=datetime.now(timezone.utc), budget=None)
        self.assertEqual(wire.sent, its_people)

    def test_a_beat_that_is_GONE_is_not_taken_for_a_later_session_of_the_same_NUMBER(self):
        """The server gives a session's number out again. A later session that carries it, with another start, is not
        the beat that set the notice aside, so the notice was passed over and is tried in its rank. The first look is one
        that may read the starts, as the shipped worker may, who logs in as `spine_app`; the second one may not."""
        outbox, _ = self.armed("vic")
        for conn in (self.conn, self.worker_connection()):
            passed_over = lambda: [item[5] for item in worker._pending_items(conn, tenant_id=T1)]
            dispatch_mod.set_aside(conn, tenant_id=T1, outbox_ids=[outbox])
            self.assertEqual(passed_over(), [False], "its beat still runs")
            self.conn.execute("UPDATE spine.outbox SET payload_ref = payload_ref || jsonb_build_object('set_aside', "
                              "%s || ' 1.5') WHERE outbox_id = %s", (str(conn.info.backend_pid), outbox))
            self.assertEqual(passed_over(), [True])

    def ends_in(self, step, at_call=1):
        """Every worker's connection is cut when its beat calls `step`, `module.function`, for the nth time."""
        module, _, name = step.rpartition(".")
        module = page_delivery if module else worker
        real, calls = getattr(module, name), []

        def dies(conn, *args, **kw):
            calls.append(conn)
            if sum(c is conn for c in calls) < at_call:
                return real(conn, *args, **kw)
            self.conn.execute("SELECT pg_terminate_backend(%s, 5000)", (conn.info.backend_pid,))
            conn.execute("SELECT 1")
        return mock.patch.object(module, name, dies)

    def test_a_held_back_URGENT_notice_goes_out_WHICHEVER_later_step_ends_every_worker(self):
        """The last act is never reached, so the next beat tries it in its rank. Each beat names it before that. One
        campus, one more notice for each step of the beat that comes after the dispatch, and for the mark.

        First red, with one step: eight beats, not tried, and no line in the log named it."""
        seam = {"window_at": lambda _now: "a fictional window"}
        signed = {"sign": lambda *_a, **_kw: None, "trusted_ca_pem": b"fictional"}
        steps = {"last_inch": ("_sweep", {}), "retention": ("_retention_clock", {}), "chain": ("_seal", {}),
                 "terminal": ("_terminal", signed), "ratified": ("_route_ratified", seam),
                 "workorder": ("_draft_work_orders", {}), "stale": ("sweep_stale", {}),
                 "appeal_clock": ("_appeal_clock", {}), "record_request_clock": ("_record_request_clock", {}),
                 "page": ("_page_lane", {}), "member_code": ("_member_code", {})}
        wire = ww.Scripted()
        ran = list(self.run_beat(self.worker_connection(), wire, "whole"))
        self.assertEqual(ran[ran.index("dispatch") + 1:], list(steps), "a step this test does not end a worker in")
        steps |= {"the second page delivery": ("page_delivery.beat", {}), "the mark": ("_mark_beat", {})}
        for step, (function, seams) in steps.items():
            with self.subTest(step):
                notice, phones = self.notice("quy")
                outbox, said = self.armed_item(notice), []
                self.lost(outbox, 3)
                with self.ends_in(function, 2 if "second" in step else 1), \
                        mock.patch.object(worker, "_require_trusted_ca_pem", lambda pem, **_kw: pem), \
                        mock.patch.object(worker, "_seal", worker._seal if step == "chain" else lambda *_a, **_kw: {}):
                    for name in ("first", "second"):
                        self.assertEqual([p for p in wire.sent if p in phones], [], "tried before everybody else")
                        with self.assertLogs(worker.log, "WARNING") as logs, \
                                self.assertRaises(psycopg.OperationalError):
                            self.run_beat(self.worker_connection(), wire, name, **seams)
                        said += [r.getMessage() for r in logs.records if outbox in r.getMessage()]
                self.assertEqual([p for p in wire.sent if p in phones], phones)
                self.assertEqual([line.split(" is tried ")[1] for line in said],
                                 ["last", "in its rank, because the beat before never came to it"])

    def test_a_PASSED_OVER_notice_is_begun_even_on_a_spent_budget(self):
        """Else a campus that is always busy, and whose beats end early, would never reach it."""
        outbox, phones = self.armed("quy")
        self.lost(outbox, 3)
        wire = ww.Scripted()
        with self.ends_in("_retention_clock"), self.assertRaises(psycopg.OperationalError):
            self.run_beat(self.worker_connection(), wire, "w")
        out = self.run_beat(self.worker_connection(), wire, "w", send_budget=SendBudget(0))["dispatch"]
        self.assertNotIn("held_back", out)
        self.assertEqual([d["over_budget"] for d in out["dispatched"]], [1], out)
        self.run_beat(self.worker_connection(), wire, "w")
        self.assertEqual([p for p in wire.sent if p in phones], phones)

    # ── a tried notice loses its turn, not its place ─────────────────
    def test_a_notice_the_fence_REFUSES_goes_behind_a_younger_one_and_has_its_turn_again(self):
        """Its audience is over the cap, so nothing is ever claimed. In the rail's own order and in a serious event's.
        Refused is not deadly, not even when two workers refuse it at the same time: once the cause is gone it goes out
        in its own rank.

        First red: six refusals, nothing written down, and the refused notice still first."""
        for mode in (False, True):
            with self.subTest(serious_event=mode):
                if mode:
                    self.setUp()
                    self.serious_event()
                old, its_people = self.notice("abe", "bob", "cyn")
                self.cap(2)
                worker._arm_approved(self.conn, tenant_id=T1)
                self.older(old, 90)
                conn, wire = self.worker_connection(), ww.Scripted()
                for _ in range(4):
                    out = self.run_beat(conn, wire, "w")["dispatch"]
                    self.assertEqual([r["outbox_id"] for r in out["refused"]], [self.item(old)[0]], out)
                    self.assertNotIn("held_back", out, "refused again and again by one worker, which lost nothing")
                self.assertEqual(self.item(old)[3], 0, "the harm-risk page counts these: a refusal must not raise it")
                real, other, inside = send_mod.claim_for_send, self.worker_connection(), []

                def both(c, **kw):
                    if c is conn and not inside:
                        inside.append(True)
                        worker._dispatch(other, tenant_id=T1, adapter=wire, claimant="other")
                    return real(c, **kw)
                with mock.patch.object(send_mod, "claim_for_send", both):
                    self.run_beat(conn, wire, "w")
                self.assertEqual((inside, self.own(old, "claims_lost")), ([True], None))
                young, _ = self.notice("dan")
                worker._arm_approved(self.conn, tenant_id=T1)
                self.assertEqual(self.scheduled(), [self.item(young)[0], self.item(old)[0]])
                self.tried_before(40 * 60)
                self.assertEqual(self.scheduled(), [self.item(old)[0], self.item(young)[0]], "never its turn again")
                self.cap(150)
                out = self.run_beat(conn, wire, "w")["dispatch"]
                self.assertNotIn("held_back", out)
                self.assertEqual(sorted(p for p in wire.sent if p in its_people), its_people, out)

    def test_a_REFUSED_urgent_notice_stays_before_a_waiting_routine_one(self):
        """The turn never crosses a rank; and the refused one does not keep the other from its people. (The on-call is
        texted too: an urgent notice to more people than the cap allows is a page of its own, as before.)"""
        for mode in (False, True):
            with self.subTest(serious_event=mode):
                self.setUp()
                self.noon()
                if mode:
                    self.serious_event()
                urgent, _ = self.notice("abe", "bob", "cyn", urgency="urgent")
                self.cap(2)
                worker._arm_approved(self.conn, tenant_id=T1)
                conn, wire = self.worker_connection(), ww.Scripted()
                for _ in range(3):
                    self.assertEqual(len(self.run_beat(conn, wire, "w")["dispatch"]["refused"]), 1)
                routine, phones = self.notice("dan", urgency="routine")
                worker._arm_approved(self.conn, tenant_id=T1)
                self.older(routine, 90)
                self.assertEqual(self.scheduled(), [self.item(urgent)[0], self.item(routine)[0]])
                self.run_beat(conn, wire, "w")
                self.assertEqual([p for p in wire.sent if p != wc.EP_ONCALL], phones)

    def test_a_notice_written_down_while_the_clock_stood_AHEAD_waits_behind_no_refused_one(self):
        """Two refused notices could take both ordinary places of a serious event for as long as the clock was wrong,
        because the third one's time lies a day ahead."""
        self.noon()
        refused = [self.notice(*names, urgency="elevated")[0] for names in (("eli", "fay", "gil"), ("hal", "ivy", "jo"))]
        third, phones = self.notice("kit", urgency="elevated")
        self.cap(2)
        self.serious_event()
        worker._arm_approved(self.conn, tenant_id=T1)
        for notice in refused:
            self.older(notice, 60)
        self.older(third, -24 * 60)
        wire, conn = ww.Scripted(), self.worker_connection()
        self.assertEqual(len(self.run_beat(conn, wire, "w")["dispatch"]["refused"]), 2)
        out = self.run_beat(conn, wire, "w")
        self.assertEqual([p for p in wire.sent if p in phones], phones, out)

    def test_two_notices_that_ENDED_THEIR_WORKERS_a_moment_ago_hold_no_place_of_a_serious_event(self):
        """While they wait for their next try, the mode's own order leaves them out as the other one does."""
        self.noon()
        outboxes = [self.armed(name, urgency="elevated")[0] for name in ("lux", "mia")]
        for outbox in outboxes:
            self.lost(outbox, 4)
            dispatch_mod.begin_try(self.conn, tenant_id=T1, outbox_id=outbox, claimant="gone")
        self.tried_before(LONGEST - 60)
        _, phones = self.notice("ned", urgency="elevated")
        self.serious_event()
        wire = ww.Scripted()
        out = self.run_beat(self.worker_connection(), wire, "w")["dispatch"]
        self.assertEqual((wire.sent, out["serious_event_mode"]["deferred_ordinary"], out.get("held_back")),
                         (phones, 0, None), out)
        self.assertEqual(self.conn.execute("SELECT DISTINCT state, payload_ref->'claims_lost' FROM spine.outbox "
                                           "WHERE outbox_id::text = ANY(%s)", (outboxes,)).fetchall(),
                         [("pending", 5)])

    def test_a_claim_or_a_try_from_a_clock_that_stood_AHEAD_does_not_hold_for_as_long_as_the_clock_was_wrong(self):
        """The database's clock stood a day ahead when the worker claimed and died, and was then set right.

        First red: the claim had 23 h 55 min still to wait."""
        notice, phones = self.notice("xia")
        outbox = self.armed_item(notice)
        app = self.worker_connection()
        db_util.step_clock(86400, self.conn, app)
        self.addCleanup(db_util.reset_clock)
        dispatch_mod.begin_try(app, tenant_id=T1, outbox_id=outbox, claimant="gone")
        claim_for_send(app, tenant_id=T1, outbox_id=outbox, claimant="gone", lease_seconds=LEASE)
        self.lost(outbox, 3)            # with three lost, its last try would make it rest as well
        db_util.step_clock(-86400, self.conn, app)
        wire = ww.Scripted()
        out = worker._dispatch(app, tenant_id=T1, adapter=wire, claimant="successor")
        self.assertEqual(out.get("returned_claims"), [outbox])
        self.assertEqual([p for p in wire.sent if p in phones], phones)

    # ── what it costs ────────────────────────────────────────────────
    def test_the_return_touches_ONE_row_and_runs_as_many_statements_after_1000_notices_as_after_10(self):
        outbox, _ = self.armed("lea")
        conn = self.worker_connection(cursor_factory=_Counting)
        rows = ("SELECT outbox_id::text, xmin::text FROM spine.outbox")
        counts = []
        for size in (10, 1000):
            with self.conn.cursor() as cur:
                have = cur.execute("SELECT count(*) FROM spine.outbox").fetchone()[0] - 1
                cur.executemany(
                    "INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref, state) "
                    "VALUES (%s, 'notice.dispatch', %s, 'executed')",
                    [(T1, Jsonb({"notice_id": str(uuid.uuid4())})) for _ in range(size - have)])
            claim_for_send(self.conn, tenant_id=T1, outbox_id=outbox, claimant="gone", lease_seconds=LEASE)
            self.lease_over_for(LONGEST + 1)
            before = dict(self.conn.execute(rows).fetchall())
            _Counting.seen = []
            self.assertEqual(worker.return_expired_claims(conn, tenant_id=T1), [outbox])
            counts.append(len(_Counting.seen))
            after = dict(self.conn.execute(rows).fetchall())
            self.assertEqual({k for k in after if after[k] != before[k]}, {outbox})
            _Counting.seen = []
            self.assertEqual(worker.return_expired_claims(conn, tenant_id=T1), [])
            self.assertEqual(dict(self.conn.execute(rows).fetchall()), after, "an idle beat wrote a row")
        self.assertEqual(counts[0], counts[1])

    def test_only_a_notices_claim_comes_back_and_one_odd_row_stops_nobody(self):
        """The rail carries other side effects, whose leases are not this worker's; and a count that is no number
        is read as none."""
        outbox, _ = self.armed("max")
        claim_for_send(self.conn, tenant_id=T1, outbox_id=outbox, claimant="gone", lease_seconds=LEASE)
        self.conn.execute(
            "UPDATE spine.outbox SET payload_ref = payload_ref || '{\"claims_lost\": \"many\"}' WHERE outbox_id = %s",
            (outbox,))
        push = self.conn.execute(
            "INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref, state, claimant, claimed_at, "
            "lease_expires_at, claimed_epoch) VALUES (%s, 'workorder.push', '{}', 'claimed', 'someone', now(), now(), "
            "'{}') RETURNING outbox_id::text", (T1,)).fetchone()[0]
        self.lease_over_for(LONGEST + 1)
        self.assertEqual(worker.return_expired_claims(self.worker_connection(), tenant_id=T1), [outbox])
        self.assertEqual(self.conn.execute("SELECT state FROM spine.outbox WHERE outbox_id = %s", (push,)).fetchone(),
                         ("claimed",))


class EachWorkerHasItsOwnName(unittest.TestCase):
    def test_two_processes_of_the_SAME_number_have_two_names(self):
        """In a container every worker is process number 1, so the number alone named two workers alike, and one
        could release the other's live claim.

        First red: `KeyError: 'claimant'`: the process entry gave no name, and the beat fell back to the number."""
        names = []
        with mock.patch.dict(os.environ, {"SPINE_DATABASE_URL": "postgresql://fictional.invalid/none",
                                          "SPINE_TENANT_ID": T1}), \
                mock.patch.object(worker.os, "getpid", return_value=1), \
                mock.patch.object(worker, "assemble_wires", return_value=(None, "wires: off")), \
                mock.patch.object(worker, "_install_signal_handlers"), \
                mock.patch.object(worker, "assemble_signer", return_value=(None, "no signer")), \
                mock.patch.object(worker, "_connect"), \
                mock.patch.object(worker, "assemble_window", return_value=(None, "no window")), \
                mock.patch.object(worker, "assemble_understanding", return_value=None), \
                mock.patch.object(worker, "run_forever", side_effect=lambda *_a, **kw: names.append(kw["claimant"])):
            for _ in range(2):
                self.assertEqual(worker.main(["--once"]), 0)
        self.assertEqual(len(set(names)), 2, names)
        self.assertTrue(all(n.startswith("spine.worker:1:") and len(n) <= 128 for n in names), names)


if __name__ == "__main__":
    unittest.main()
