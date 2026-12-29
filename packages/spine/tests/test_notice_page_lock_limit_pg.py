"""The page behind a notice's link opens while another session holds a row its count needs.

The page counts each look before it answers (`api/app.py::_record_fetch`):
it locks the delivery's row, and a first look also stages an event, which
needs the campus's row. Each wait for a lock there ends after 250 ms; she gets
the page with its words and its 911 line, and that one look is not counted.

**NO TEST HERE READS THIS COMPUTER'S SPEED.** A test holds the row itself, by
a lock of its own, and lets go when the page is there, or when the database
says that the page has stood behind that lock for `TOO_LONG`.

Fictional data only: the living loop's campus and residents.
"""
import time
import unittest
from concurrent import futures

import psycopg

from packages.spine.api import app as api
from packages.spine.tests import db_util
from packages.spine.tests import test_living_loop as loop
from packages.spine.tests import test_notice_page_content as npc

T1 = db_util.TENANT
EMERGENCY = "If this is an emergency, call 911."
#: seconds a page may stand behind the held row, by the database's own clock:
#: sixty times the limit, and a quarter of a limit of one minute.
TOO_LONG = 15
#: the count's statements by their first word, as they were before the limit.
LATER_LOOK = ["BEGIN", "SELECT", "SELECT", "WITH", "COMMIT"]
FIRST_LOOK = [*LATER_LOOK[:-1], "INSERT", "COMMIT"]


class NoticePageLockLimit(npc._Witness, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        loop.prepare_living_campus(cls)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        self.sign, _, _ = self._authority()
        self.card, _, self.words, _, rows = self._sent("a held row")
        # Wren's row was never accepted, so a look at it counts at once.
        self.token, self.delivery, _ = rows[npc.WREN]

    def _recorded(self):
        """The count on her row, and how many first looks the record holds."""
        return self.conn.execute(
            "SELECT d.fetch_count, (SELECT count(*) FROM spine.event_staging s"
            " WHERE s.tenant_id = d.tenant_id"
            " AND s.literal = 'delivery.page_fetched'"
            " AND s.payload->>'delivery_id' = d.delivery_id::text) "
            "FROM spine.delivery_projections d "
            "WHERE d.tenant_id = %s AND d.delivery_id = %s",
            (T1, self.delivery)).fetchone()

    def _opens_while_held(self, lock, key):
        """Her page while another session holds what `lock` locks."""
        with futures.ThreadPoolExecutor(1) as pool, \
                psycopg.connect(db_util.DSN) as holder, \
                self.assertLogs(npc.APP_LOG, "ERROR") as logged:
            holder.execute(lock, key)
            look = pool.submit(self._page, self.token)
            stood, give_up = 0, time.monotonic() + 300
            while not futures.wait([look], 0.1).done and stood < TOO_LONG:
                self.assertLess(time.monotonic(), give_up,
                                "the page neither came nor stood at the lock")
                stood = holder.execute(
                    "SELECT coalesce(max(extract(epoch FROM "
                    "clock_timestamp() - waitstart)), 0) FROM pg_locks "
                    "WHERE NOT granted AND pg_backend_pid() = "
                    "ANY(pg_blocking_pids(pid))").fetchone()[0]
            self.assertTrue(look.done(), "her page waited for whoever holds "
                                         "the row")
            _, page = look.result()
            self.assertEqual(page.quote[1], self.words)
            self.assertIn(EMERGENCY, page.said)
            self.assertTrue(any("was not added" in s for s in page.said))
            self.assertEqual(self._recorded(), (0, 0))
        self.assertIs(logged.records[0].exc_info[0],
                      psycopg.errors.LockNotAvailable)
        _, page = self._page(self.token)        # the row is free again
        self.assertTrue(any("was counted" in s for s in page.said))
        self.assertEqual(self._recorded(), (1, 1))

    def test_a_held_delivery_row_costs_the_count_and_never_the_page(self):
        self._opens_while_held(
            "SELECT 1 FROM spine.delivery_projections "
            "WHERE tenant_id = %s AND delivery_id = %s FOR UPDATE",
            (T1, self.delivery))

    def test_a_held_campus_row_costs_a_first_look_and_never_the_page(self):
        self._opens_while_held(
            "SELECT 1 FROM spine.tenants WHERE tenant_id = %s FOR UPDATE",
            (T1,))

    def _spine_app(self):
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        conn.execute("SET ROLE spine_app")
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        return conn

    def test_the_limit_ends_with_the_transaction(self):
        conn = self._spine_app()
        conn.execute("SET lock_timeout = '7s'")
        self.assertTrue(
            api._record_fetch(conn, T1, self.delivery, self.card))
        self.assertEqual(conn.execute("SHOW lock_timeout").fetchone(), ("7s",))

    def test_the_limit_costs_no_statement_of_its_own(self):
        """The server says what it was asked: this connection logs every
        statement and gets its own log lines back as notices."""
        conn, asked = self._spine_app(), []
        conn.execute("RESET ROLE")
        conn.execute("SET log_statement = 'all'")
        conn.execute("SET client_min_messages = 'log'")
        conn.execute("SET ROLE spine_app")
        conn.add_notice_handler(lambda line: asked.append(
            line.message_primary.split(": ", 1)[-1].split()[0]))
        for look in (FIRST_LOOK, LATER_LOOK):
            asked.clear()
            self.assertTrue(
                api._record_fetch(conn, T1, self.delivery, self.card))
            self.assertEqual(asked, look)


if __name__ == "__main__":
    unittest.main()
