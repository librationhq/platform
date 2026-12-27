"""The second reviewer's failing cases against "a dead worker's claimed notice returns to the queue", taken in as they were
written: each was red on the second version, which gave a notice up after five lost workers and counted a dropped database
connection as one. Their words on "the text" and "the head" speak of that version.

Every pass is `worker.beat` on the shipped role `spine_app`, row-level security on. A lost connection is one cut at the
server; time passes by moving a row's own times or the budget's own clock. Nothing depends on the machine's speed.
Fictional data only.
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
from packages.spine.notify import serious_event as se  # noqa: E402
from packages.spine.notify.budget import SEND_BUDGET_SECONDS, SendBudget  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_wired_worker as ww  # noqa: E402
from packages.spine.tests import wired_campus as wc  # noqa: E402

T1 = wc.T1
LONGEST = 300


def say(*what):
    print(*what, file=sys.stderr, flush=True)


class _Base(ww._Wired):
    def setUp(self):
        db_util.start_db()
        self.conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(self.conn.close)
        self.ontology = wc.open_release(self.conn)
        wc.set_roster(self.client)
        offset = 12 - datetime.now(timezone.utc).hour       # it is noon on this campus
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
            "SELECT outbox_id::text, state, claimant, attempt_count, payload_ref - 'notice_id' FROM spine.outbox "
            "WHERE tenant_id = %s AND payload_ref->>'notice_id' = %s", (T1, notice)).fetchone()

    def arm(self):
        worker._arm_approved(self.conn, tenant_id=T1)

    def time_passes(self, seconds):
        """Every lease, every last try and every item is so much older. (On main there is no last try.)"""
        self.conn.execute(
            "UPDATE spine.outbox SET claimed_at = claimed_at - make_interval(secs => %s), "
            "lease_expires_at = lease_expires_at - make_interval(secs => %s) WHERE state = 'claimed'",
            (seconds, seconds))
        self.conn.execute(
            "UPDATE spine.outbox SET payload_ref = payload_ref || jsonb_build_object('tried_at', "
            "(payload_ref->>'tried_at')::timestamptz - make_interval(secs => %s)) "
            "WHERE state IN ('pending', 'claimed') AND payload_ref ? 'tried_at'", (seconds,))
        self.conn.execute(
            "UPDATE spine.outbox SET payload_ref = payload_ref || jsonb_build_object('thaw_at', "
            "((payload_ref->>'thaw_at')::timestamptz - make_interval(secs => %s))::text) WHERE payload_ref ? 'thaw_at'", (seconds,))
        self.conn.execute("UPDATE spine.outbox SET created_at = created_at - make_interval(secs => %s)", (seconds,))

    def older(self, notice, minutes):
        self.conn.execute("UPDATE spine.outbox SET created_at = now() - make_interval(mins => %s) "
                          "WHERE payload_ref->>'notice_id' = %s", (minutes, notice))

    def cap(self, n):
        self.conn.execute("UPDATE spine.send_policy SET value = %s WHERE policy_key = 'blast_radius_cap'",
                          (json.dumps({"cap": n, "window_seconds": 86400}),))

    def serious_event(self):
        se.activate_serious_event_mode(self.conn, tenant_id=T1, actor_ref=wc.SEAT, reason="a fictional storm",
                                       now=datetime.now(timezone.utc) - timedelta(minutes=1), ttl_minutes=240)

    def run_beat(self, conn, wire, name="w", **kw):
        return worker.beat(conn, tenant_id=T1, adapter=wire, now=wc.NOW, claimant=name, **kw)

    def cut_off(self, conn):
        self.conn.execute("SELECT pg_terminate_backend(%s, 5000)", (conn.info.backend_pid,))

    def lose_the_connection_in_the_checks_of(self, notice, wire, passes, between=LONGEST + 1):
        """The database drops the worker's connection while the checks of `notice` run, before the claim is written; the
        worker's process lives and reconnects, as `run_forever` does. Returns how many passes ended so."""
        lost, real = 0, dispatch_mod.current_epoch

        def cut(c, **kw):
            if kw["notice_id"] == notice:
                self.cut_off(c)
            return real(c, **kw)
        with mock.patch.object(dispatch_mod, "current_epoch", cut):
            for _ in range(passes):
                try:
                    self.run_beat(self.worker_connection(), wire, "the same living process")
                except psycopg.OperationalError:
                    lost += 1
                self.time_passes(between)
        return lost

    def told(self, wire, phones):
        return [p for p in wire.sent if p in phones]


class FiveDroppedConnections(_Base):
    """The notice is sound. The database is not, for some minutes: it drops the worker's connection five times. No worker
    process ends."""

    def test_after_FIVE_dropped_connections_and_a_sound_database_again_an_urgent_notice_still_goes_out(self):
        notice, phones = self.notice("ada", "bea")
        wire = ww.Scripted()
        lost = self.lose_the_connection_in_the_checks_of(notice, wire, 5)
        self.assertEqual(lost, 5)
        with self.assertLogs(worker.log, "WARNING") as logs:
            worker.log.warning("a line, so that assertLogs has one")
            for _ in range(10):         # the database is sound again: ten passes, a day and more
                self.time_passes(3 * 3600)
                out = self.run_beat(self.worker_connection(), wire, "the same living process")
        pages = self.conn.execute("SELECT count(*) FROM spine.pages").fetchone()[0]
        self.assertEqual(self.told(wire, phones), phones,
                         f"ten sound passes over 30 hours and nobody told; the item reads {self.item(notice)[1:]}; the "
                         f"notice is {wc.notice_state(self.conn, notice)}; the last pass says dispatch={out['dispatch']} "
                         f"errors={out['errors']}; pages written: {pages}; log lines of these ten passes: "
                         f"{[r.getMessage() for r in logs.records[1:]]}")

    def test_a_database_that_drops_connections_for_a_while_does_not_silence_EVERY_waiting_notice(self):
        """Three sound urgent notices wait. For some minutes the database drops the connection in the checks of whichever
        notice is tried first. Then it is sound again, and a day passes."""
        everybody = [self.notice(name)[1] for name in ("eli", "fay", "gil")]
        self.arm()
        wire, real, lost = ww.Scripted(), dispatch_mod.current_epoch, 0

        def cut(c, **kw):
            self.cut_off(c)
            return real(c, **kw)
        with mock.patch.object(dispatch_mod, "current_epoch", cut):
            for _ in range(20):
                try:
                    self.run_beat(self.worker_connection(), wire, "the same living process")
                except psycopg.OperationalError:
                    lost += 1
                self.time_passes(LONGEST + 1)
        for _ in range(5):
            self.time_passes(5 * 3600)
            out = self.run_beat(self.worker_connection(), wire, "the same living process")
        said = [self.told(wire, phones) == phones for phones in everybody]
        self.assertEqual(said, [True] * 3, f"{lost} of 20 passes lost their connection; told, notice by notice: {said}; "
                                           f"the last pass: {out['dispatch']}")

    def test_three_dropped_connections_in_one_minute_do_not_put_an_urgent_notice_behind_the_whole_pass(self):
        """After three the notice is the LAST act: behind the retention, the fold, the proof export and the pages. Here that
        rest of the pass takes 31 seconds of the budget's own clock (on a campus with a year of history it takes minutes):
        the send budget is spent, no wire is opened, and its people wait for one more pass. On main the first sound pass
        texts them."""
        notice, phones = self.notice("eve")
        clock, wire = ww.VirtualClock(), ww.Scripted()
        self.lose_the_connection_in_the_checks_of(notice, wire, 3, between=30)
        self.time_passes(LONGEST + 1)
        real = worker._retention_clock

        def long(conn, **kw):
            clock.t += SEND_BUDGET_SECONDS + 1
            return real(conn, **kw)
        with mock.patch.object(worker, "_retention_clock", long):
            out = self.run_beat(self.worker_connection(), wire, send_budget=SendBudget(SEND_BUDGET_SECONDS, clock=clock))
        self.assertEqual(self.told(wire, phones), phones, f"the first sound pass: {out['dispatch']}")


class TwoWorkers(_Base):
    def test_a_SECOND_worker_does_not_take_a_notice_set_aside_a_moment_ago_for_one_that_was_passed_over(self):
        """Two workers overlap, as at every deploy. A notice that has ended three workers is set aside by the first, whose pass
        goes on with the later steps. The second one begins its pass meanwhile; a younger urgent notice was approved in
        between. The text says: tried "as the last act of the pass: after everybody else's texts"."""
        deadly, _ = self.notice("vic")
        self.arm()
        outbox = self.item(deadly)[0]
        self.conn.execute("UPDATE spine.outbox SET payload_ref = payload_ref || '{\"claims_lost\": 3}' WHERE outbox_id = %s", (outbox,))
        self.older(deadly, 10)
        first, second, wire, phones, ends = self.worker_connection(), self.worker_connection(), ww.Scripted(), [], []
        real, checks = worker._retention_clock, dispatch_mod.current_epoch

        def meanwhile(conn, **kw):
            if conn is first and not phones:
                phones.extend(self.notice("wes")[1])
                try:
                    self.run_beat(second, wire, "second")
                except psycopg.OperationalError:
                    ends.append(("second", list(wire.sent)))
            return real(conn, **kw)

        def cut(c, **kw):
            if kw["notice_id"] == deadly:
                self.cut_off(c)
            return checks(c, **kw)
        with mock.patch.object(worker, "_retention_clock", meanwhile), mock.patch.object(dispatch_mod, "current_epoch", cut):
            try:
                self.run_beat(first, wire, "first")
            except psycopg.OperationalError:
                ends.append(("first", list(wire.sent)))
        say("OVERLAP ends", ends, "| younger notice's person", phones, "| the item", self.item(deadly)[1:])
        self.assertEqual(self.told(wire, phones), phones, f"both workers ended ({[e[0] for e in ends]}) and the younger urgent "
                         f"notice's person is not told; the item reads {self.item(deadly)[1:]}")


if __name__ == "__main__":
    unittest.main()
