"""A notice whose worker died goes out on another worker's beat, each person texted once.

A worker claims an approved notice, and only later, in one transaction, marks it executed and writes a row per person;
the provider is called after that. A worker that died in between left the notice `claimed`, and nobody was told. The
ways the return of such a claim can go wrong are the witnesses here: it never comes back; it is taken from a worker
that still lives; a person is texted twice; a warning of weeks ago goes out; what comes back, or is refused on every
beat, goes before its equals, or loses its place to a lower rank; the cost grows with the notices sent before.

Every beat is `worker.beat` or its dispatch organ, on the shipped role (`spine_app`, row-level security on). A worker's
death is its connection cut at the server between the claim and the mint. Time passes by moving the lease and the last
try back, or on the test database's own clock; nothing sleeps. Fictional data only.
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

from packages.spine import worker  # noqa: E402
from packages.spine.notify import dispatch as dispatch_mod  # noqa: E402
from packages.spine.notify import lifecycle  # noqa: E402
from packages.spine.notify import send as send_mod  # noqa: E402
from packages.spine.notify import serious_event as se  # noqa: E402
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

    def test_a_claim_lost_more_than_a_DAY_ago_is_left_and_the_log_COUNTS_it_and_one_of_yesterday_goes_out(self):
        """Its words are of the day it was approved for. First red, on the change that returned every claim: a warning
        of three weeks ago went out on the first beat of the new worker."""
        wire, day = ww.Scripted(), 86400
        lost = []
        for name, seconds in (("hal", day + 60), ("ida", day - 60)):
            lost.append(self.notice(name))
            notice = lost[-1][0]
            self.die_on(notice, wire)
            self.conn.execute(
                "UPDATE spine.outbox SET claimed_at = clock_timestamp() - make_interval(secs => %s), "
                "lease_expires_at = clock_timestamp() - make_interval(secs => %s) WHERE outbox_id = %s",
                (LEASE + seconds, seconds, self.item(notice)[0]))
        (weeks, _), (later, phones) = lost
        successor = self.worker_connection()
        for returned in ([self.item(later)[0]], None):
            out = self.run_beat(successor, wire, "successor")
            self.assertEqual((out["dispatch"].get("returned_claims"), out["dispatch"]["lost_claims_too_old"]), (returned, 1))
            with self.assertLogs(worker.log, "INFO") as logs:
                worker._log_beat(out)
            self.assertEqual(sum('"lost_claims_too_old": 1' in line for line in logs.output), 1, logs.output)
        self.assertEqual(wire.sent, phones)
        self.assertEqual(self.item(weeks)[1], "claimed")

    def test_a_notice_WITHDRAWN_after_its_worker_died_is_not_texted(self):
        notice, _ = self.notice("tom")
        wire = ww.Scripted()
        self.die_on(notice, wire)
        r = self.client.post(f"/api/console/notices/{notice}/withdraw", json={"reason": "it was never sent"})
        self.assertEqual(r.status_code, 200, r.text)
        self.lease_over_for(GRACE + 1)
        self.run_beat(self.worker_connection(), wire, "survivor")
        lifecycle.complete_recalls(self.conn, tenant_id=T1)
        self.assertEqual((self.item(notice)[1], wire.sent), ("dead_letter", []))

    # ── its place: last among its equals, never behind a lower rank ──
    def test_what_comes_back_goes_AFTER_its_equals_and_before_a_lower_rank(self):
        """The notice ends every worker that claims it. When it comes back, an equal one approved since is told first,
        on that same beat; the routine one waits for one beat more. In the rail's own order and in a serious event's.

        First red, with the claim put back in its old place: the equal one's person was not told."""
        for mode in (False, True):
            with self.subTest(serious_event=mode):
                self.setUp()
                self.noon()
                if mode:
                    self.serious_event()
                deadly, _ = self.notice("flo", urgency="urgent")
                wire = ww.Scripted()
                self.die_on(deadly, wire)
                _, equal = self.notice("gus", urgency="urgent")
                _, routine = self.notice("ivy", urgency="routine")
                self.lease_over_for(GRACE + 1)
                self.die_on(deadly, wire)
                self.assertEqual(wire.sent, equal)
                self.run_beat(self.worker_connection(), wire, "next")
                self.assertEqual(wire.sent, equal + routine)

    def test_a_connection_DROPPED_in_a_notices_checks_costs_it_no_place(self):
        """Under the day's cap of people, its equal behind it could take what it needs. So nothing is written before
        the checks are over, and the order is the one before."""
        notice, _ = self.notice("ada")
        first = self.armed_item(notice)
        self.older(notice, 5)
        second = self.armed("bea")[0]
        real = dispatch_mod.current_epoch

        def cut(c, **kw):
            self.conn.execute("SELECT pg_terminate_backend(%s, 5000)", (c.info.backend_pid,))
            return real(c, **kw)
        with mock.patch.object(dispatch_mod, "current_epoch", cut), self.assertRaises(psycopg.OperationalError):
            self.run_beat(self.worker_connection(), ww.Scripted(), "w")
        self.assertEqual(self.scheduled(), [first, second])

    def test_a_notice_the_fence_REFUSES_goes_behind_a_younger_one_and_has_its_turn_again(self):
        """Its audience is over the cap, so nothing is ever claimed. In the rail's own order and in a serious event's.

        First red: six refusals, nothing written down, and the refused notice still first."""
        for mode in (False, True):
            with self.subTest(serious_event=mode):
                self.setUp()
                if mode:
                    self.serious_event()
                old, its_people = self.notice("abe", "bob", "cyn")
                self.cap(2)
                worker._arm_approved(self.conn, tenant_id=T1)
                self.older(old, 90)
                conn, wire = self.worker_connection(), ww.Scripted()
                for _ in range(4):
                    out = self.run_beat(conn, wire, "w")["dispatch"]
                    self.assertEqual([r["outbox_id"] for r in out["refused"]], [self.item(old)[0]], out)
                self.assertEqual(self.item(old)[3], 0, "the harm-risk page counts these: a refusal must not raise it")
                young, _ = self.notice("dan")
                worker._arm_approved(self.conn, tenant_id=T1)
                self.assertEqual(self.scheduled(), [self.item(young)[0], self.item(old)[0]])
                self.tried_before(40 * 60)
                self.assertEqual(self.scheduled(), [self.item(old)[0], self.item(young)[0]], "never its turn again")
                self.cap(150)
                out = self.run_beat(conn, wire, "w")["dispatch"]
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

    def test_in_a_serious_event_a_REFUSED_critical_notice_keeps_its_place_before_a_younger_URGENT_one(self):
        """The mode's own order goes by age across the ranks. A turn that crossed them would let the urgent one take the
        day's cap of people first. Two critical ones take turns between them, in the two places they have.

        First red, with the turn in the place of the age: the urgent one came first."""
        self.serious_event()
        self.cap(2)
        notice, _ = self.notice("abe", "bob", "cyn", urgency="critical")
        refused = self.armed_item(notice)
        self.older(notice, 5)
        self.run_beat(self.worker_connection(), ww.Scripted(), "w")
        urgent = self.armed("dan", urgency="urgent")[0]
        self.assertEqual(self.scheduled(), [refused, urgent])
        critical = self.armed("eli", urgency="critical")[0]
        self.assertEqual(self.scheduled(), [critical, urgent, refused])

    def test_in_a_serious_event_a_REFUSED_notice_trades_places_with_none_of_ANOTHER_zone(self):
        """The mode counts its ordinary places for each zone. Traded with a younger equal of the south, the northern
        notice's place would be behind the northern routine one, which could take the last one of the north.

        First red, with the zones left out: the southern one first, the refused one last."""
        self.serious_event()
        north, _ = self.notice("abe", urgency="elevated")
        routine, _ = self.notice("dan", urgency="routine")
        south, _ = self.notice("eli", urgency="elevated")
        worker._arm_approved(self.conn, tenant_id=T1)
        for minutes, notice in ((9, north), (6, routine), (3, south)):
            self.older(notice, minutes)
        dispatch_mod.goes_last(self.conn, tenant_id=T1, outbox_id=self.item(north)[0])
        batch = se.order_pending_outbox_items(
            self.conn, tenant_id=T1, now=datetime.now(timezone.utc), ordinary_max_per_beat=3,
            notice_zones={north: "north", routine: "north", south: "south"})
        self.assertEqual([it.notice_id for it in batch.scheduled], [north, routine, south])

    def test_a_claim_or_a_try_from_a_clock_that_stood_AHEAD_does_not_hold_for_as_long_as_the_clock_was_wrong(self):
        """The database's clock stood a day ahead when a worker claimed one notice and died, and when another was
        refused; it was then set right.

        First red: the claim had 23 h 55 min still to wait."""
        (notice, phones), (tried, _) = self.notice("xia"), self.notice("yun")
        outbox, other = self.armed_item(notice), self.armed_item(tried)
        self.older(tried, 5)
        app = self.worker_connection()
        db_util.step_clock(86400, self.conn, app)
        self.addCleanup(db_util.reset_clock)
        claim_for_send(app, tenant_id=T1, outbox_id=outbox, claimant="gone", lease_seconds=LEASE)
        dispatch_mod.goes_last(app, tenant_id=T1, outbox_id=other)
        db_util.step_clock(-86400, self.conn, app)
        young = self.armed("zoe")[0]
        self.assertEqual(self.scheduled(), [other, young])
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
            self.assertEqual(worker.return_expired_claims(conn, tenant_id=T1), ([outbox], 0))
            counts.append(len(_Counting.seen))
            after = dict(self.conn.execute(rows).fetchall())
            self.assertEqual({k for k in after if after[k] != before[k]}, {outbox})
            _Counting.seen = []
            self.assertEqual(worker.return_expired_claims(conn, tenant_id=T1), ([], 0))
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
