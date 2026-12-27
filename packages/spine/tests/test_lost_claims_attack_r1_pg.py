"""An earlier reviewer's case against the return of a lost claim, its case unchanged: it was red on the change as it was
first handed in.

Every beat is `worker.beat` or its dispatch organ on the shipped role `spine_app` with row-level security on. A death is
a connection cut at the server at a named statement; time passes by moving a row's own times or the test database's
clock. Nothing depends on the machine's speed. Fictional data only.
"""
import pathlib
import sys
import unittest
from datetime import datetime, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import worker  # noqa: E402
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
