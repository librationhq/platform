"""A notice whose worker died goes out on another worker's beat, each person texted once.

A worker claims an approved notice, and only later, in one transaction, marks it executed and writes a row per person;
the provider is called after that. A worker that died in between left the notice `claimed`, and nobody was told. The
ways the return of such a claim can go wrong are the witnesses here: it never comes back; it is taken from a worker
that still lives; a person is texted twice; a warning of weeks ago goes out; a warning goes out after its own
all-clear; the cost grows with the notices sent before.

Every beat is `worker.beat` or its dispatch organ, on the shipped role (`spine_app`, row-level security on). A worker's
death is its connection cut at the server between the claim and the mint. Time passes by moving the lease back, or on
the test database's own clock; nothing sleeps. Fictional data only.
"""
import os
import pathlib
import sys
import threading
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402
from psycopg.types.json import Jsonb  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify import lifecycle  # noqa: E402
from packages.spine.notify import send as send_mod  # noqa: E402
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


def told(wire):
    """The residents' phones it called, in order. The on-call's is left out: a page for a notice that stays behind is
    another change's, and right."""
    return [phone for phone in wire.sent if phone != wc.EP_ONCALL]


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
        """Every claim's lease ran out `seconds` ago. Set anew before each look, so that a slow machine adds only the
        time between two statements."""
        self.conn.execute(
            "UPDATE spine.outbox SET claimed_at = clock_timestamp() - make_interval(secs => %s), "
            "lease_expires_at = clock_timestamp() - make_interval(secs => %s) WHERE state = 'claimed'",
            (LEASE + seconds, seconds))

    def older(self, notice, minutes):
        self.conn.execute("UPDATE spine.outbox SET created_at = now() - make_interval(mins => %s) "
                          "WHERE payload_ref->>'notice_id' = %s", (minutes, notice))

    def run_beat(self, conn, wire, name, **kw):
        return worker.beat(conn, tenant_id=T1, adapter=wire, now=wc.NOW, claimant=name, **kw)

    def console(self, path, **body):
        wc.sign_in(self.client)
        r = self.client.post("/api/console" + path, json=body)
        self.assertEqual(r.status_code, 200, r.text)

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

    def test_each_loss_doubles_the_wait_up_to_FIVE_minutes_and_the_claim_comes_back_EVERY_time(self):
        """So a notice that ends every worker ends one every few minutes, not one every minute and a half; and it is
        never given up."""
        outbox, _ = self.armed("hal")

        def wait():
            claim_for_send(self.conn, tenant_id=T1, outbox_id=outbox, claimant="gone", lease_seconds=LEASE)
            for waited in range(0, 2 * LONGEST, 15):
                self.lease_over_for(waited)
                if worker.return_expired_claims(self.conn, tenant_id=T1) == ([outbox], 0):
                    return waited
            self.fail("the claim never came back")
        self.assertEqual([wait() for _ in range(9)], [30, 60, 120, 240, 300, 300, 300, 300, 300])

    def test_one_lost_AGAIN_AND_AGAIN_is_left_once_its_APPROVAL_is_a_day_old_and_the_log_COUNTS_it(self):
        """Its words are of the day it was approved for. First red, with the day counted from the last loss: it came
        back every time, and ended a worker each time, for ever."""
        outbox, _ = self.armed("hal")
        self.addCleanup(db_util.reset_clock)
        came_back = []
        for _ in range(25):
            claim_for_send(self.conn, tenant_id=T1, outbox_id=outbox, claimant="gone", lease_seconds=LEASE)
            db_util.step_clock(3600, self.conn)
            came_back.append(worker.return_expired_claims(self.conn, tenant_id=T1))
            if came_back[-1] != ([outbox], 0):
                break
        self.assertEqual(came_back, [([outbox], 0)] * 23 + [([], 1)])
        successor, wire = self.worker_connection(), ww.Scripted()
        for _ in range(2):
            out = self.run_beat(successor, wire, "successor")
            self.assertEqual([out["dispatch"].get(key) for key in ("returned_claims", "lost_claims_left")], [None, 1])
            with self.assertLogs(worker.log, "INFO") as logs:
                worker._log_beat(out)
            self.assertEqual(sum('"lost_claims_left": 1' in line for line in logs.output), 1, logs.output)
        self.assertEqual(told(wire), [])

    def test_one_lost_a_SECOND_time_twenty_three_hours_after_its_approval_still_comes_back(self):
        notice, phones = self.notice("ida")
        self.addCleanup(db_util.reset_clock)
        wire = ww.Scripted()
        self.die_on(notice, wire)
        db_util.step_clock(LEASE + GRACE + 1, self.conn)
        self.assertEqual(worker.return_expired_claims(self.conn, tenant_id=T1), ([self.item(notice)[0]], 0))
        db_util.step_clock(23 * 3600, self.conn)
        self.die_on(notice, wire)
        db_util.step_clock(LEASE + 2 * GRACE + 1, self.conn)
        self.run_beat(self.worker_connection(), wire, "successor")
        self.assertEqual(told(wire), phones)

    # ── what counts as a return: only a claim that was lost, or refused after it was made ──
    def frozen(self):
        self.console("/send-posture/freeze", reason="a fictional stop")

    def lifted(self):
        self.console("/send-posture/freeze/lift", reason="go on", freeze_episode=self.conn.execute(
            "SELECT episode_id::text FROM spine.send_freeze_episodes ORDER BY episode_seq DESC LIMIT 1").fetchone()[0])

    def limit(self, people):
        self.conn.execute("UPDATE spine.send_policy SET value = %s, version = version + 1 "
                          "WHERE policy_key = 'blast_radius_cap'", (Jsonb({"cap": people, "window_seconds": 86400}),))

    def held(self, notice, wire, returns=0):
        """Five passes in 25 hours, none of which sends it or counts as a return."""
        before = len(told(wire))
        for _ in range(5):
            db_util.step_clock(5 * 3600, self.conn)
            self.run_beat(self.worker_connection(), wire, "w")
            self.assertEqual(self.item(notice)[1:], ("pending", None, returns))
        self.assertEqual(len(told(wire)), before)

    def lost_once(self, notice, wire):
        """What the next worker's pass says and sends, after one worker died on it."""
        self.die_on(notice, wire)
        before = len(told(wire))
        db_util.step_clock(LEASE + 2 * GRACE + 1, self.conn)
        out = self.run_beat(self.worker_connection(), wire, "successor")["dispatch"]
        return out.get("lost_claims_left"), sorted(told(wire)[before:])

    def test_one_that_a_FREEZE_held_for_more_than_a_day_and_that_is_lost_only_then_comes_back(self):
        """First red, with the day counted from the approval alone: it was never sent, while the ones that had waited
        as long beside it went out."""
        notice, phones = self.notice("ida")
        self.addCleanup(db_util.reset_clock)
        wire = ww.Scripted()
        self.frozen()
        self.held(notice, wire)
        self.lifted()
        self.assertEqual(self.lost_once(notice, wire), (None, phones))

    def test_one_that_waited_through_an_OUTAGE_of_sixty_hours_and_is_lost_only_then_comes_back(self):
        notice, phones = self.notice("ida")
        self.addCleanup(db_util.reset_clock)
        db_util.step_clock(60 * 3600, self.conn)
        self.assertEqual(self.lost_once(notice, ww.Scripted()), (None, phones))

    def test_one_that_waited_for_a_SECOND_SIGNATURE_for_more_than_a_day_comes_back_too(self):
        notice, phones = self.notice("ida", "joe")
        self.addCleanup(db_util.reset_clock)
        wire = ww.Scripted()
        self.limit(1)
        self.held(notice, wire)
        self.limit(50)
        self.assertEqual(self.lost_once(notice, wire), (None, phones))

    def test_one_that_the_DAYS_LIMIT_holds_does_not_count_as_returned(self):
        """Each notice is under the limit alone; the people of the first one leave no room for the second. Such a one is
        not freed by the day passing, only by a second approval, so what is shown here is the count."""
        wire = ww.Scripted()
        self.addCleanup(db_util.reset_clock)
        self.limit(3)
        first, _ = self.notice("ada", "bea")
        self.run_beat(self.worker_connection(), wire, "w")
        self.assertEqual((self.item(first)[1], len(told(wire))), ("executed", 2))
        notice, _ = self.notice("ida", "joe")
        self.assertIn("rolling-window", str(self.run_beat(self.worker_connection(), wire, "w")["dispatch"]["refused"]))
        self.held(notice, wire)

    def test_a_freeze_BETWEEN_the_claim_and_the_sending_counts_ONCE_and_costs_the_try_after_a_day(self):
        """A limit, named: the count does not tell this refusal from a loss, so its first loss is taken for the second."""
        notice, _ = self.notice("ida")
        self.addCleanup(db_util.reset_clock)
        wire, real = ww.Scripted(), send_mod.prepare_proceed_to_wire

        def freeze_first(c, **kw):
            self.frozen()
            return real(c, **kw)
        with mock.patch.object(send_mod, "prepare_proceed_to_wire", freeze_first):
            self.run_beat(self.worker_connection(), wire, "w")
        self.assertEqual(self.item(notice)[1:], ("pending", None, 1))
        self.held(notice, wire, returns=1)
        self.lifted()
        self.assertEqual(self.lost_once(notice, wire), (1, []))

    def test_a_warning_whose_ALL_CLEAR_has_gone_out_meanwhile_is_left_and_COUNTED(self):
        """The worker dies with "shelter now" claimed. "It is over" is approved and goes out while the wait of the lost
        one still runs. What stands last on a phone is what its owner acts on.

        First red, with every lost claim put back: the warning arrived last."""
        warning, phones = self.notice("ada", "bea")
        wire = ww.Scripted()
        self.die_on(warning, wire)
        over, _ = self.approved({self.letters(n): {"endpoint": p} for n, p in zip(("cal", "dov"), phones)})
        conn = self.worker_connection()
        for _ in range(2):          # the second looks when the all-clear is out and the lost one's lease still runs
            self.assertNotIn("lost_claims_left", self.run_beat(conn, wire, "next")["dispatch"], "its worker may still live")
        self.assertEqual((self.item(over)[1], sorted(told(wire))), ("executed", phones))
        for _ in range(3):
            self.lease_over_for(LONGEST + 1)
            out = self.run_beat(conn, wire, "next")["dispatch"]
            self.assertEqual([out.get(key) for key in ("returned_claims", "lost_claims_left")], [None, 1])
        self.assertEqual((self.item(warning)[1], sorted(told(wire))), ("claimed", phones))

    def test_a_later_notice_that_still_WAITS_does_not_hold_it_back_and_goes_after_it(self):
        warning, phones = self.notice("ada")
        wire = ww.Scripted()
        self.die_on(warning, wire)
        over, _ = self.approved({self.letters("cal"): {"endpoint": phones[0]}})
        self.lease_over_for(GRACE + 1)
        with mock.patch.object(wire, "send", side_effect=wire.send) as sent:
            self.run_beat(self.worker_connection(), wire, "next")
        rows = dict(self.conn.execute("SELECT delivery_id::text, notice_id::text FROM spine.delivery_projections"))
        self.assertEqual([rows[c.kwargs["client_ref"]] for c in sent.call_args_list], [warning, over])

    def test_an_EARLIER_notice_that_goes_out_meanwhile_does_not_hold_it_back(self):
        """Only a later word can have taken it back. First red, with the order of approval not asked: the lost one's
        people were never told."""
        earlier, first = self.notice("eli")
        lost, second = self.notice("fay")
        wire = ww.Scripted()
        worker._arm_approved(self.conn, tenant_id=T1)
        self.older(earlier, -1)                     # it waits behind the lost one, though it was approved before it
        self.die_on(lost, wire)
        self.run_beat(self.worker_connection(), wire, "next")
        self.assertEqual((self.item(lost)[1], told(wire)), ("claimed", first))
        self.lease_over_for(GRACE + 1)
        self.run_beat(self.worker_connection(), wire, "next")
        self.assertEqual(told(wire), first + second)

    def test_a_later_notice_that_told_NOBODY_does_not_hold_it_back_and_one_that_is_DUE_does(self):
        """Its rows were withheld, have failed, or wait for their hour. One that is due goes out before the lost one."""
        lost, phones = self.notice("ada")
        self.die_on(lost, ww.Scripted())
        over, _ = self.approved({self.letters("cal"): {"endpoint": phones[0]}})
        conn = self.worker_connection()
        self.run_beat(conn, ww.Scripted(), "next")
        self.lease_over_for(GRACE + 1)
        # The table's own guard allows no such move; this campus ends with the test.
        self.conn.execute("ALTER TABLE spine.delivery_projections DISABLE TRIGGER delivery_moves_are_lawful")
        for state, hour, comes in (("endpoint_suppressed", None, True), ("failed", None, True), ("queued", "1 hour", True),
                                   ("queued", None, False), ("queued", "-1 second", False), ("dispatched", None, False)):
            with self.subTest(state=state, hour=hour):
                self.conn.execute("UPDATE spine.delivery_projections SET state = %s, deferred_until = now() + %s::interval "
                                  "WHERE notice_id = %s", (state, hour, over))
                with conn.transaction(force_rollback=True):
                    self.assertEqual(worker.return_expired_claims(conn, tenant_id=T1),
                                     ([self.item(lost)[0]], 0) if comes else ([], 1))

    def a_lost_correction(self, wire):
        lost, phones = self.notice("ada")
        self.die_on(lost, wire)
        self.conn.execute("SET session_replication_role = replica")
        self.conn.execute("UPDATE spine.notices SET harm_correction = true WHERE notice_id = %s", (lost,))
        self.conn.execute("RESET session_replication_role")
        return lost, phones

    def test_a_lost_CORRECTION_comes_back_when_nothing_newer_was_said(self):
        lost, _ = self.a_lost_correction(ww.Scripted())
        self.lease_over_for(GRACE + 1)
        self.assertEqual(worker.return_expired_claims(self.worker_connection(), tenant_id=T1), ([self.item(lost)[0]], 0))

    def test_a_lost_CORRECTION_that_a_newer_text_has_overtaken_is_left_for_a_person(self):
        """It says "we told you something wrong" and not what. After a newer instruction it would read as if that one
        were wrong."""
        wire = ww.Scripted()
        lost, phones = self.a_lost_correction(wire)
        self.approved({self.letters("cal"): {"endpoint": phones[0]}})
        conn = self.worker_connection()
        self.run_beat(conn, wire, "next")
        self.assertEqual(told(wire), phones)
        self.lease_over_for(GRACE + 1)
        self.assertEqual(worker.return_expired_claims(conn, tenant_id=T1), ([], 1))
        self.assertEqual(self.item(lost)[1], "claimed")

    def test_a_notice_WITHDRAWN_after_its_worker_died_is_not_texted_and_its_recall_ENDS_however_late(self):
        """First red, for the day-old one: it stayed claimed, counted on every pass, and no act ended it."""
        self.addCleanup(db_util.reset_clock)
        for lost_for in (GRACE + 1, 2 * 86400):
            with self.subTest(lost_for=lost_for):
                notice, _ = self.notice("tom")
                wire = ww.Scripted()
                self.die_on(notice, wire)
                r = self.client.post(f"/api/console/notices/{notice}/withdraw", json={"reason": "it was never sent"})
                self.assertEqual(r.status_code, 200, r.text)
                db_util.step_clock(LEASE + lost_for, self.conn)
                out = self.run_beat(self.worker_connection(), wire, "survivor")["dispatch"]
                lifecycle.complete_recalls(self.conn, tenant_id=T1)
                self.assertEqual((self.item(notice)[1], told(wire), out.get("lost_claims_left")), ("dead_letter", [], None))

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
            self.assertEqual(worker.return_expired_claims(conn, tenant_id=T1), ([outbox], 0))
            counts.append(len(_Counting.seen))
            after = dict(self.conn.execute(rows).fetchall())
            self.assertEqual({k for k in after if after[k] != before[k]}, {outbox})
            _Counting.seen = []
            self.assertEqual(worker.return_expired_claims(conn, tenant_id=T1), ([], 0))
            self.assertEqual(dict(self.conn.execute(rows).fetchall()), after, "an idle beat wrote a row")
        self.assertEqual(counts[0], counts[1])

    def test_only_a_notices_claim_comes_back(self):
        """The rail carries other side effects, whose leases are not this worker's."""
        outbox, _ = self.armed("max")
        claim_for_send(self.conn, tenant_id=T1, outbox_id=outbox, claimant="gone", lease_seconds=LEASE)
        push = self.conn.execute(
            "INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref, state, claimant, claimed_at, "
            "lease_expires_at, claimed_epoch) VALUES (%s, 'workorder.push', '{}', 'claimed', 'someone', now(), now(), "
            "'{}') RETURNING outbox_id::text", (T1,)).fetchone()[0]
        self.lease_over_for(LONGEST + 1)
        self.assertEqual(worker.return_expired_claims(self.worker_connection(), tenant_id=T1), ([outbox], 0))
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
