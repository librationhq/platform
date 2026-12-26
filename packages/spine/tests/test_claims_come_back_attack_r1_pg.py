"""The first reviewer's failing cases against "a dead worker's claimed notice returns to the queue", taken in as they were
written: each was red on the change as it was first handed in. Their "PROBE" and "says" speak of that state.

Every beat is `worker.beat` or its dispatch organ on the shipped role `spine_app` with row-level security on. A death is
a connection cut at the server at a named statement; time passes by moving a row's own times or the test database's
clock. Nothing depends on the machine's speed. Fictional data only.
"""
import json
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify import dispatch as dispatch_mod  # noqa: E402
from packages.spine.notify import send as send_mod  # noqa: E402
from packages.spine.notify import serious_event as se  # noqa: E402
from packages.spine.notify.dispatch import claim_for_send  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_wired_worker as ww  # noqa: E402
from packages.spine.tests import wired_campus as wc  # noqa: E402

T1 = wc.T1
LEASE, LONGEST = 60, 300


class _Base(ww._Wired):
    def setUp(self):
        db_util.start_db()
        self.conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(self.conn.close)
        self.ontology = wc.open_release(self.conn)
        wc.set_roster(self.client)
        # A campus clock on which it is noon now: a routine notice needs one, and quiet hours are not the matter here.
        offset = 12 - datetime.now(timezone.utc).hour
        self.conn.execute("UPDATE spine.tenants SET timezone = %s WHERE tenant_id = %s",
                          (f"Etc/GMT{-offset:+d}" if offset else "UTC", T1))

    def worker_connection(self, **kw):
        conn = psycopg.connect(make_conninfo(db_util.DSN, options="-c role=spine_app"), autocommit=True, **kw)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
        return conn

    def notice(self, *names, **kw):
        notice, phones = self.approved({self.letters(n): {} for n in names}, **kw)
        return notice, sorted(phones.values())

    def item(self, notice):
        return self.conn.execute(
            "SELECT outbox_id::text, state, claimant, attempt_count, payload_ref->'claims_lost' FROM spine.outbox "
            "WHERE tenant_id = %s AND payload_ref->>'notice_id' = %s", (T1, notice)).fetchone()

    def arm(self):
        worker._arm_approved(self.conn, tenant_id=T1)

    def lease_over_for(self, seconds):
        self.conn.execute(
            "UPDATE spine.outbox SET claimed_at = clock_timestamp() - make_interval(secs => %s), "
            "lease_expires_at = clock_timestamp() - make_interval(secs => %s) WHERE state = 'claimed'",
            (LEASE + seconds, seconds))

    def run_beat(self, conn, wire, name="w", **kw):
        return worker.beat(conn, tenant_id=T1, adapter=wire, now=wc.NOW, claimant=name, **kw)

    def lost(self, outbox, workers):
        self.conn.execute("UPDATE spine.outbox SET payload_ref = payload_ref || jsonb_build_object('claims_lost', "
                          "%s::int) WHERE outbox_id = %s", (workers, outbox))

    def older(self, notice, minutes):
        self.conn.execute("UPDATE spine.outbox SET created_at = now() - make_interval(mins => %s) "
                          "WHERE payload_ref->>'notice_id' = %s", (minutes, notice))

    def cap(self, n):
        self.conn.execute("UPDATE spine.send_policy SET value = %s WHERE policy_key = 'blast_radius_cap'",
                          (json.dumps({"cap": n, "window_seconds": 86400}),))

    def serious_event(self):
        se.activate_serious_event_mode(self.conn, tenant_id=T1, actor_ref=wc.SEAT, reason="a fictional storm",
                                       now=datetime.now(timezone.utc) - timedelta(minutes=1), ttl_minutes=240)


class ATriedNoticeLosesItsTurn(_Base):
    """The change says: "Each try puts it one minute behind the notices of its own rank ... Until now an old notice that
    was refused on every pass stayed first in its rank for ever. The same in serious-event mode." """

    def test_a_REAL_refusal_by_the_fence_moves_a_notice_behind_a_younger_one(self):
        """The notice is refused by the real fence on six real beats: its audience is over the cap (#655 today; the same
        for a freeze, a revoked signature or a newer assessment). Two minutes older, six tries: it must be behind."""
        old, _ = self.notice("abe", "bob", "cyn")
        self.cap(2)
        self.arm()
        self.older(old, 2)
        wire = ww.Scripted()
        conn = self.worker_connection()
        for k in range(6):
            out = self.run_beat(conn, wire)
            self.assertEqual([r["outbox_id"] for r in out["dispatch"]["refused"]], [self.item(old)[0]], out["dispatch"])
        why = out["dispatch"]["refused"][0]
        young, _ = self.notice("dan")
        self.arm()
        order = [row[0] for row in worker._pending_items(self.conn, tenant_id=T1)]
        self.assertEqual(order, [self.item(young)[0], self.item(old)[0]],
                         f"after six refusals ({why}) the item reads {self.item(old)}: it never lost its turn")

    def test_two_REFUSED_notices_do_not_hold_both_ordinary_places_of_a_serious_event(self):
        """End to end. A serious event is on; it gives ordinary notices two places a pass. Two ordinary notices that the
        fence refuses on every pass are two minutes older than a third. Ten passes: the third's person must be told."""
        first, _ = self.notice("eli", "fay", "gil", urgency="elevated")
        second, _ = self.notice("hal", "ivy", "jo", urgency="elevated")
        third, phones = self.notice("kit", urgency="elevated")
        self.cap(2)
        self.serious_event()
        self.arm()
        self.older(first, 2)
        self.older(second, 2)
        wire, conn = ww.Scripted(), self.worker_connection()
        outs = [self.run_beat(conn, wire)["dispatch"] for _ in range(10)]
        self.assertEqual(outs[-1].get("serious_event_mode", {}).get("deferred_ordinary") is not None, True, outs[-1])
        self.assertEqual([p for p in wire.sent if p in phones], phones,
                         f"ten passes and nobody told; the refused ones read {self.item(first)}, {self.item(second)}; "
                         f"the last pass: {outs[-1]}")

    def test_PROBE_refused_in_the_mint_and_older_than_30_minutes_holds_both_places_for_good(self):
        """The same with refusals that ARE counted, and two notices one hour older: 40 passes."""
        first, _ = self.notice("lee", urgency="elevated")
        second, _ = self.notice("moe", urgency="elevated")
        third, phones = self.notice("ned", urgency="elevated")
        self.serious_event()
        self.arm()
        self.older(first, 60)
        self.older(second, 60)
        bad = {self.item(first)[0], self.item(second)[0]}
        real = send_mod.prepare_proceed_to_wire

        def refuse(c, **kw):
            if kw["outbox_id"] in bad:
                raise ValueError("a fictional fault of this notice alone, after its claim")
            return real(c, **kw)
        wire, conn = ww.Scripted(), self.worker_connection()
        with mock.patch.object(send_mod, "prepare_proceed_to_wire", refuse):
            for _ in range(40):
                worker._dispatch(conn, tenant_id=T1, adapter=wire, claimant="w")
        self.assertEqual([p for p in wire.sent if p in phones], phones,
                         f"40 passes; the refused ones read {self.item(first)}, {self.item(second)}")


class ANoticeThatEndsItsWorker(_Base):
    def test_a_notice_that_ends_its_worker_BEFORE_the_claim_is_written_holds_up_nobody_else(self):
        """The claim's own checks (the epoch, the cap over the campus's history) run before the claim is written. The
        same death one statement earlier: is it counted, and is the younger notice sent?"""
        deadly, its_people = self.notice("oz")
        other, phones = self.notice("pam")
        self.arm()
        self.older(deadly, 5)
        wire, deaths, real = ww.Scripted(), 0, dispatch_mod.current_epoch

        def cut(c, **kw):
            if kw["notice_id"] == deadly:
                self.conn.execute("SELECT pg_terminate_backend(%s, 5000)", (c.info.backend_pid,))
            return real(c, **kw)
        with mock.patch.object(dispatch_mod, "current_epoch", cut):
            for k in range(12):
                try:
                    self.run_beat(self.worker_connection(), wire, f"w{k}")
                except psycopg.OperationalError:
                    deaths += 1
                self.lease_over_for(LONGEST + 1)
        self.assertEqual(([p for p in wire.sent if p in phones], deaths <= 5), (phones, True),
                         f"{deaths} workers of 12 ended; the deadly item reads {self.item(deadly)}")

    def test_PROBE_a_worker_that_ends_LATER_in_every_beat_still_tries_a_held_back_urgent_notice(self):
        """An urgent notice has lost three claims. From now on every worker ends in an organ after the dispatch organ
        (the proof export of a year-old campus is the heaviest). Eight beats: is it ever tried, does the log name it?"""
        urgent, its_people = self.notice("quy")
        self.arm()
        self.lost(self.item(urgent)[0], 3)
        other, phones = self.notice("rex")
        wire = ww.Scripted()

        def dies(conn, **_kw):
            self.conn.execute("SELECT pg_terminate_backend(%s, 5000)", (conn.info.backend_pid,))
            conn.execute("SELECT 1")
        with mock.patch.object(worker, "_retention_clock", dies), self.assertLogs(worker.log, "WARNING") as logs:
            worker.log.warning("a line, so that assertLogs has one")
            for k in range(8):
                with self.assertRaises(psycopg.OperationalError):
                    self.run_beat(self.worker_connection(), wire, f"w{k}")
        named = [r.getMessage() for r in logs.records if self.item(urgent)[0] in r.getMessage()]
        self.assertEqual(([p for p in wire.sent if p in its_people], bool(named)), (its_people, True),
                         f"the other urgent one was told: {[p for p in wire.sent if p in phones] == phones}; the urgent item "
                         f"reads {self.item(urgent)}; log lines that name it: {named}")


class AClaimFromAheadOfTheClock(_Base):
    def test_PROBE_a_claim_made_while_the_database_clock_was_AHEAD_comes_back_when_the_clock_is_set_right(self):
        """The clock stood one day ahead when the worker claimed; the worker died; the clock was corrected."""
        notice, phones = self.notice("xia")
        self.arm()
        app = self.worker_connection()
        db_util.step_clock(86400, self.conn, app)
        self.addCleanup(db_util.reset_clock)
        claim_for_send(app, tenant_id=T1, outbox_id=self.item(notice)[0], claimant="gone", lease_seconds=LEASE)
        db_util.step_clock(-86400, self.conn, app)
        db_util.step_clock(LEASE + LONGEST + 1, self.conn, app)     # and more than every wait has passed since
        wire = ww.Scripted()
        out = worker._dispatch(app, tenant_id=T1, adapter=wire, claimant="successor")
        left = self.conn.execute("SELECT lease_expires_at - clock_timestamp(), claimed_at > clock_timestamp() "
                                 "FROM spine.outbox WHERE outbox_id = %s", (self.item(notice)[0],)).fetchone()
        self.assertEqual([p for p in wire.sent if p in phones], phones, f"it waits for {left}; {out}")


if __name__ == "__main__":
    unittest.main()
