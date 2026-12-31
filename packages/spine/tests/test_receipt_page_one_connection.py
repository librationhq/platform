"""A receipt page takes one connection, and its access record comes after it.

Whoever opens her receipt waits until the record of that look is written. The
record opened a second connection for it. It now takes the page's own, after
the answer was read and the page made, in a transaction of its own.

The two `WhatALook...Costs` classes were red before the change. The other tests
are GUARDS: they hold why the record stood apart, and name the shortcut that
turns them red. What a look must hold, whatever happens to its
record: the same page; a record for a page that was served and none for one
that was not; never two.

Everything runs as `spine_app` on `test_overflow_mark_and_scrub`'s fixture.
Fictional data only (`example.edu`).
"""
import os
import threading
import time
import unittest
import uuid
from unittest import mock

import psycopg
from psycopg.conninfo import make_conninfo

from packages.spine import access
from packages.spine.api import app as api
from packages.spine.api import receipt_door
from packages.spine.tests import test_breaker_kept_connection as kept
from packages.spine.tests import test_overflow_mark_and_scrub as overflow

T = overflow.T
ROUTE = "GET /r/{receipt}"


class _Page(overflow._Fixture):
    """One landed report and its receipt; it holds no test."""

    def setUp(self):
        super().setUp()
        code, body = self._report(
            f"The fictional lamp {uuid.uuid4().hex[:8]} is out.",
            "her@example.edu")
        self.assertEqual((code, body["disposition"]), (200, "admitted"))
        self.report, self.link = body["report_id"], f"/r/{body['receipt']}"

    def _look(self, link=None):
        return self.client.get(link or self.link)

    def _records(self, report=None):
        return [r for (r,) in self._own(
            "SELECT payload FROM spine.event_staging WHERE literal = "
            "'access.member_view' AND payload->'subjects'->'report' ? %s "
            "ORDER BY staging_seq", report or self.report)]

    def _every_record(self):
        return self._own("SELECT count(*) FROM spine.event_staging WHERE "
                         "literal LIKE 'access.%%'")[0][0]

    def _opened(self):
        """Every connection the product opens from here on."""
        opened, connect = [], psycopg.connect

        def connecting(*a, **kw):
            conn = connect(*a, **kw)
            opened.append(conn)
            return conn
        self.enterContext(mock.patch.object(psycopg, "connect", connecting))
        return opened

    def _just_before(self, statement, act):
        """Call `act(conn)` before the first `statement` a page sends."""
        execute, done = psycopg.Cursor.execute, []

        def executing(cur, query, params=None, **kw):
            if statement in str(query) and not done \
                    and cur.connection is not self.owner:
                done.append(True)
                act(cur.connection)
            return execute(cur, query, params, **kw)
        self.enterContext(
            mock.patch.object(psycopg.Cursor, "execute", executing))
        return done

    def _end(self, conn):
        self.assertEqual(self._own("SELECT pg_terminate_backend(%s, 5000)",
                                   conn.info.backend_pid), [(True,)])


class WhatALookCosts(_Page):

    def test_one_connection_and_one_question_for_the_key(self):
        opened, sent = self._opened(), []
        execute = psycopg.Cursor.execute

        def executing(cur, query, params=None, **kw):
            sent.append(str(query))
            return execute(cur, query, params, **kw)
        with mock.patch.object(psycopg.Cursor, "execute", executing):
            page = self._look()
        self.assertEqual(page.status_code, 200)
        self.assertEqual(len(opened), 1, "a second connection was opened")
        self.assertTrue(opened[0].closed)
        self.assertEqual(sum("clock_timestamp() - make_interval" in q
                             or "SELECT md5(" in q for q in sent), 1)
        [record] = self._records()
        self.assertEqual((record["route"], record["subjects"], record["seat"]),
                         (ROUTE, {"report": [self.report]}, None))


class WhatALookAtAnAppealCosts(_Page):
    """Its own class, so its own database: `_Fixture.setUp` empties the
    cards, and an appeal is never deleted."""

    def test_an_appeals_own_receipt_takes_one_connection_too(self):
        r = self.client.post("/api/reports", json={
            "reporter_ref": "her@example.edu",
            "content_text": "You never told us about the fictional lift.",
            "appeal": {"where": "the fictional hall two", "when": "today"}})
        self.assertEqual(r.status_code, 200, r.text)
        before, opened = self._every_record(), self._opened()
        self.assertEqual(self._look(f"/r/{r.json()['receipt']}").status_code,
                         200)
        self.assertEqual((len(opened), self._every_record()),
                         (1, before + 1))


class ThePageIsServedWhateverHappensToItsRecord(_Page):

    def test_the_connection_ends_after_her_answer_was_read(self):
        """The page is made; the server ends its connection before the record
        begins. The record opens one of its own, as every record did. Red
        when the page's connection is the only one it may take."""
        whole, opened = self._look().content, self._opened()
        stage = access.seal_page

        def ended(route, **kw):
            self._end(kw["conn"])
            return stage(route, **kw)
        with mock.patch.object(access, "seal_page", ended), \
                self.assertNoLogs(access.__name__, "WARNING"):
            page = self._look()
        self.assertEqual((page.status_code, page.content), (200, whole))
        self.assertEqual((len(self._records()), len(opened)), (2, 2))

    def test_the_line_falls_silent_after_her_answer_was_read(self):
        """The page is made; its connection stays open and never answers
        again, while a new one is served. She has her page, and the record is
        written once, on a connection of its own. Red when the lent connection
        may take as long as it likes to begin the record."""
        whole = self._look().content
        line = kept.Forwarder()
        self.addCleanup(line.cut)
        dsn = make_conninfo(os.environ["SPINE_DATABASE_URL"], host="127.0.0.1",
                            port=line.port, sslmode="disable",
                            gssencmode="disable")
        stage, pages, opened = access.seal_page, [], self._opened()

        def silent(route, **kw):
            line.silence()
            return stage(route, **kw)
        with mock.patch.object(access, "seal_page", silent), \
                mock.patch.dict(os.environ, {"SPINE_DATABASE_URL": dsn}), \
                self.assertNoLogs(access.__name__, "WARNING"):
            looks = threading.Thread(
                target=lambda: pages.append(self._look()), daemon=True)
            looks.start()
            looks.join(kept.SOON)
            held = looks.is_alive()
            line.cut()
            looks.join(kept.SOON)
        self.assertFalse(held, "her finished page was held on a silent line")
        self.assertTrue(line.swallowed.is_set(), "nothing fell silent")
        self.assertEqual((pages[0].status_code, pages[0].content),
                         (200, whole))
        self.assertEqual((len(self._records()), len(opened)), (2, 2))

    def test_a_database_that_is_merely_slow_writes_one_record(self):
        """GUARD. First every answer comes later than the lent connection is
        waited for: the record goes to a connection of its own, once. Then the
        record has begun and one of its steps takes longer than that, as the
        wait for the link's lock can: it is written all the same. Red when the
        limit covers more than the beginning."""
        whole, opened = self._look().content, self._opened()
        with mock.patch.object(access, "LENT_ANSWER_SECONDS", 0):
            page = self._look()
        self.assertEqual((page.status_code, page.content), (200, whole))
        self.assertEqual((len(self._records()), len(opened)), (2, 2))
        self._just_before("INSERT INTO spine.event_staging", lambda _: time.sleep(
            access.LENT_ANSWER_SECONDS + 0.5))
        self.assertEqual(self._look().content, whole)
        self.assertEqual((len(self._records()), len(opened)), (3, 3))

    def test_the_connection_ends_inside_the_record(self):
        """At its first statement and at its last. The page is served, the
        lost record is logged, and nothing tries again: a second record would
        wait for the lock of the first while she waits. Red when a record
        that has begun is tried on another connection."""
        whole = self._look().content
        for statement in ("SELECT spine.current_tenant()",
                          "pg_advisory_xact_lock",
                          "INSERT INTO spine.event_staging"):
            with self.subTest(statement=statement):
                stage, begun, ended = access._stage_page, [], []

                def inside(cur, *a, **kw):
                    begun.append(cur.connection)
                    ended.append(self._just_before(statement, self._end))
                    return stage(cur, *a, **kw)
                with mock.patch.object(access, "_stage_page", inside), \
                        self.assertLogs(access.__name__, "WARNING") as logged:
                    page = self._look()
                self.assertEqual(ended, [[True]])
                self.assertEqual((page.status_code, page.content),
                                 (200, whole))
                self.assertEqual((len(begun), len(self._records())), (1, 1))
                self.assertEqual(len(logged.output), 1, logged.output)
                self.assertNotIn(self.report, logged.output[0])

    def test_the_record_is_refused(self):
        """The role may not write it. The same page, one log line, and a
        record again once the right is back."""
        whole = self._look().content
        self._own("REVOKE INSERT ON spine.event_staging FROM spine_app")
        try:
            with self.assertLogs(access.__name__, "WARNING") as logged:
                page = self._look()
        finally:
            self._own("GRANT INSERT ON spine.event_staging TO spine_app")
        self.assertEqual((page.status_code, page.content), (200, whole))
        self.assertEqual((len(logged.output), len(self._records())), (1, 1))
        self._look()
        self.assertEqual(len(self._records()), 2)


class NoPageNoRecord(_Page):

    def test_a_page_that_was_not_served_leaves_none(self):
        """A wrong key, a signed link over no report, a page that cannot be
        made, and a read the server cuts off. Red when the record is staged
        before the page is there."""
        before = self._every_record()
        self.assertEqual(self._look("/r/" + "A" * 43).status_code, 404)
        self.assertEqual(self._look("/r/" + receipt_door.token(
            T, str(uuid.uuid4()))).status_code, 404)
        with mock.patch.object(receipt_door, "render",
                               side_effect=RuntimeError("the fixture's")):
            self.assertEqual(self._look().status_code, 500)
        self._just_before("FROM spine.reports r", self._end)
        self.assertEqual(self._look().status_code, 503)
        self.assertEqual(self._every_record(), before)

    def test_the_record_is_written_after_the_read_is_over(self):
        """In a transaction of its own that may write and sees what others
        have committed: the read's was REPEATABLE READ, READ ONLY. Red when
        the record joins the page's transaction."""
        stage, seen = access._stage_page, []

        def staging(cur, *a, **kw):
            seen.append(cur.execute(
                "SELECT current_setting('transaction_isolation'), "
                "current_setting('transaction_read_only')").fetchone())
            return stage(cur, *a, **kw)
        with mock.patch.object(access, "_stage_page", staging):
            self.assertEqual(self._look().status_code, 200)
        self.assertEqual(seen, [("read committed", "off")])
        self.assertEqual(len(self._records()), 1)


class WhatMayBeLent(_Page):

    def _seal_on(self, conn):
        access.seal_page(ROUTE, tenant_id=T,
                         subjects={"report": [self.report]}, conn=conn)

    def test_a_callers_open_transaction_does_not_take_the_record_with_it(self):
        """The record stands when the caller's transaction is rolled back,
        and a closed connection costs nothing. Red when any lent connection
        is taken as it comes."""
        opened = self._opened()
        with self.app.transaction(force_rollback=True):
            self._seal_on(self.app)
        self.assertEqual((len(opened), len(self._records())), (1, 1))
        closed = self._app_conn(T)
        closed.close()
        self._seal_on(closed)
        self.assertEqual(len(self._records()), 2)

    def test_a_connection_of_another_campus_writes_nothing(self):
        """The campus is still proved on the connection the record is
        written on, and the row security behind it would refuse the row."""
        with self.assertLogs(access.__name__, "WARNING"):
            self._seal_on(self._app_conn(overflow.T2))
        self.assertEqual(self._every_record(), self._own(
            "SELECT count(*) FROM spine.event_staging WHERE literal LIKE "
            "'access.%%' AND tenant_id = %s", T)[0][0])
        self.assertEqual(self._records(), [])


class ALinkIsRecordedTenTimesAnHour(_Page):

    def test_two_looks_at_once_and_one_record_left(self):
        """Nine looks are recorded. Two more come at once: the second waits
        for the link's lock until the first is written, so one of them is the
        tenth and the other finds ten. Red when the count is read outside
        that lock: it would not wait, count nine and write the eleventh."""
        whole = self._look().content
        for _ in range(8):
            self._look()
        stage, told = access._stage_page, []
        staged, go = threading.Event(), threading.Event()

        def staging(*a, **kw):
            stage(*a, **kw)
            if not staged.is_set():
                staged.set()
                go.wait(60)
        first, second = (threading.Thread(
            target=lambda: told.append(self._look())) for _ in range(2))
        with mock.patch.object(access, "_stage_page", staging):
            first.start()
            self.assertTrue(staged.wait(60))
            second.start()
            while second.is_alive() and not self._own(
                    "SELECT 1 FROM pg_locks WHERE locktype = 'advisory' AND "
                    "NOT granted AND database = (SELECT oid FROM pg_database "
                    "WHERE datname = current_database())"):
                time.sleep(0.02)
            go.set()
            first.join(60)
            second.join(60)
        told.append(self._look())
        self.assertEqual([(p.status_code, p.content) for p in told],
                         [(200, whole)] * 3)
        self.assertEqual(len(self._records()), access.PUBLIC_DOOR_SEAL_CAP)


if __name__ == "__main__":
    unittest.main()
