"""The last reviewer's cases against "a dead worker's claimed notice returns to the queue" (#3945), as they were written:
each was red there. Their words on "the last act" and "this change" speak of that version.

Every pass is `worker.beat` on the shipped role `spine_app`, row-level security on, on the test database's own clock (one pass
every 30 s); nothing sleeps. A dropped connection is one cut at the server while the worker lives on under its name; a dead worker
is the same with a new name. Fictional data only.
"""
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402
from psycopg.types.json import Jsonb  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify import dispatch as dispatch_mod  # noqa: E402
from packages.spine.notify import send as send_mod  # noqa: E402
from packages.spine.notify.budget import SEND_BUDGET_SECONDS, SendBudget  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_wired_worker as ww  # noqa: E402
from packages.spine.tests import wired_campus as wc  # noqa: E402

T1 = wc.T1
LIVING = "one living worker"


class _Base(ww._Wired):
    def setUp(self):
        db_util.start_db()
        self.conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(self.conn.close)
        self.addCleanup(db_util.reset_clock)
        self.ontology = wc.open_release(self.conn)
        wc.set_roster(self.client)
        db_util.step_clock(0, self.conn)
        offset = 12 - datetime.now(timezone.utc).hour       # it is noon on this campus
        self.conn.execute("UPDATE spine.tenants SET timezone = %s WHERE tenant_id = %s",
                          (f"Etc/GMT{-offset:+d}" if offset else "UTC", T1))
        self.wire = ww.Scripted()

    def notice(self, *names, **kw):
        notice, phones = self.approved({self.letters(n): {} for n in names}, **kw)
        return notice, sorted(phones.values())

    def item(self, notice):
        return self.conn.execute(
            "SELECT state, attempt_count, payload_ref - 'notice_id' FROM spine.outbox WHERE payload_ref->>'notice_id' = %s",
            (notice,)).fetchone()

    def told(self, phones):
        return sorted(p for p in self.wire.sent if p in phones)

    def one_pass(self, name=LIVING):
        """One pass on a session of its own, then 30 s go by. True when the pass lost its session."""
        conn = psycopg.connect(make_conninfo(db_util.DSN, options="-c role=spine_app"), autocommit=True)
        try:
            conn.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            self.out = worker.beat(conn, tenant_id=T1, adapter=self.wire, now=wc.NOW, claimant=name,
                                   send_clock=self.conn.execute("SELECT now()").fetchone()[0],
                                   send_budget=SendBudget(SEND_BUDGET_SECONDS, clock=ww.VirtualClock()))
            return False
        except psycopg.OperationalError:
            return True
        finally:
            conn.close()
            db_util.step_clock(30, self.conn)

    def cuts(self, *notices, claimed=False):
        """While this holds the server ends the session that tries one of these notices, in its checks or after its claim."""
        module, name = (send_mod, "prepare_proceed_to_wire") if claimed else (dispatch_mod, "current_epoch")
        real = getattr(module, name)

        def cut(c, **kw):
            notice = kw.get("notice_id") or self.conn.execute(
                "SELECT payload_ref->>'notice_id' FROM spine.outbox WHERE outbox_id = %s", (kw["outbox_id"],)).fetchone()[0]
            if notice in notices:
                self.conn.execute("SELECT pg_terminate_backend(%s, 5000)", (c.info.backend_pid,))
            return real(c, **kw)
        return mock.patch.object(module, name, cut)


class TheCapGoesToTheLowerRank(_Base):
    """BLOCKING. One signature reaches a bounded number of different people in 24 hours (150; 3 here, so that five people are
    enough). A critical notice and a routine one wait; each is under the cap, both together are over it. In its rank the critical
    one is first and takes its people. Set aside for the last act it is behind the routine one, whose people use the cap up; then
    it is refused and marked HELD for good: a second signature that no console act gives, or a fresh notice."""

    def cap_of_three(self):
        self.conn.execute("UPDATE spine.send_policy SET value = %s, version = version + 1 WHERE policy_key = 'blast_radius_cap'",
                          (Jsonb({"cap": 3, "window_seconds": 86400}),))

    def the_critical_one_is_told(self, bad_passes, name):
        self.cap_of_three()
        critical, its_people = self.notice("ada", "bea", urgency="critical")
        routine, others = self.notice("cal", "dov", urgency="routine")
        with self.cuts(critical):
            self.assertEqual([self.one_pass(name()) for _ in range(bad_passes)], [True] * bad_passes)
        self.assertEqual(self.told(its_people + others), [], "nobody is told while it lasts, here and on main")
        for _ in range(20):             # everything is sound again, for ten minutes
            self.assertFalse(self.one_pass())
        self.assertEqual(
            self.told(its_people), its_people,
            f"ten minutes of sound passes, and nobody of the CRITICAL notice is told; of the routine one {len(self.told(others))} "
            f"of {len(others)} are; the critical item reads {self.item(critical)}; the last pass refused "
            f"{self.out['dispatch']['refused']}; texts to the on-call: {self.wire.sent.count(wc.EP_ONCALL)}")

    def test_TWO_dropped_connections_do_not_let_a_ROUTINE_notice_take_the_place_of_a_CRITICAL_one_under_the_cap(self):
        """The database drops the living worker's connection twice in one minute. Nobody ends, nobody is over the cap alone."""
        self.the_critical_one_is_told(2, lambda: LIVING)

    def test_THREE_lost_workers_do_not_let_a_ROUTINE_notice_take_the_place_of_a_CRITICAL_one_under_the_cap(self):
        """The same after three workers ended in its checks for a cause that then passes."""
        self.the_critical_one_is_told(3, lambda: f"w{uuid.uuid4()}")


class AClaimOfLongAgo(_Base):
    def test_a_claim_that_was_lost_WEEKS_ago_is_not_texted_on_the_first_pass_after_the_landing(self):
        """Condition: a campus that ran main and lost a claim there. Its row has none of this change's notes and no expiry. Twenty days
        later the first pass of the new worker texts the urgent words of that day."""
        notice, its_people = self.notice("hal")
        with self.cuts(notice, claimed=True):
            self.assertTrue(self.one_pass("a worker of main"))
        self.conn.execute("UPDATE spine.outbox SET attempt_count = 0, payload_ref = payload_ref - 'claims_lost' - 'tried_by' - 'tried_at' - 'twice'")
        db_util.step_clock(20 * 86400, self.conn)
        self.one_pass("a new worker")
        self.assertEqual(self.told(its_people), [])


if __name__ == "__main__":
    unittest.main()
