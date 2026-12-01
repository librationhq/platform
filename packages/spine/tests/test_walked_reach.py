"""G-J3-e: a named human's walked last inch stays walked (PR-18/PR-19).

Failure modes written before the cure: repeated beats recreate the same task
and high-need page; a closure between derivation and writing is overlooked;
concurrent first sweeps duplicate the opening; a caller-owned snapshot defeats
fresh closure reads. Public witness: report, approve, resolve and queue routes,
real worker beats, stored task/page history, and the ordinary published verifier
ending. Model/transport/TSA are the existing living-loop fakes; pages are the
existing seam rows, never real messages. Timing witnesses use fixture delivery
rows and explicit thread events; they are not public journey evidence. No E*
admission or SIGNAL/S2 claim is made by this file.
"""
import concurrent.futures
import os
import threading
import time
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

import psycopg

from packages.spine import worker
from packages.spine.notify import restore_reach
from packages.spine.notify.compose import record_approval
from packages.spine.notify.draft import assess_and_draft
from packages.spine.tests import db_util
from packages.spine.tests import test_journey_3_recipient_guided as guidance
from packages.spine.tests import test_living_loop as loop
from packages.spine.tests import test_restore_reach as reach_fixture

T1, WREN, NADIA = loop.T1, loop.WREN, loop.NADIA


class WalkedReach(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Register before acquisition, including a partly failed shared setup.
        env = mock.patch.dict(os.environ)
        cls.addClassCleanup(env.stop)
        env.start()
        cls.addClassCleanup(db_util.stop_db)
        cls.addClassCleanup(lambda: getattr(cls, "conn", None)
                            and cls.conn.close())
        cls.addClassCleanup(lambda: getattr(cls, "client", None)
                            and cls.client.close())
        db_util.start_db()
        loop.prepare_living_campus(cls)
        with cls.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.oncall_contacts (tenant_id, "
                        "contact_ref) VALUES (%s,%s)", (T1, loop.SEAT))

    _understanding = loop.LivingLoop._understanding
    _report = loop.LivingLoop._report
    _notice_of = loop.LivingLoop._notice_of
    _sign_in = loop.LivingLoop._sign_in
    _authority = loop.LivingLoop._authority
    _skeptic = loop.LivingLoop._skeptic
    _rows = loop.LivingLoop._rows
    _row = reach_fixture.RestoreReach._row

    def _beat(self, *, wire=None, sign=None, send_clock=None):
        out = worker.beat(self.conn, tenant_id=T1, adapter=wire,
                          understanding=self._understanding(), sign=sign,
                          window_at=lambda now: "business_hours", now=loop.NOW,
                          send_clock=send_clock)
        self.assertEqual(out["errors"], {}, out)
        return out

    def _queue(self, notice):
        result = self.client.get("/api/console/escalations")
        self.assertEqual(result.status_code, 200, result.text)
        return [r for r in result.json()["escalations"]
                if r["notice_id"] == notice]

    def _resolve(self, task):
        result = self.client.post(
            f"/api/console/escalations/{task}/resolve",
            json={"reason": "walked to the resident and explained the outage"})
        self.assertEqual(result.status_code, 200, result.text)

    def _outstanding_page_subjects(self, listed="pages"):
        result = self.client.get("/api/console/dispatch")
        self.assertEqual(result.status_code, 200, result.text)
        return {p["page_id"]: (p["subject_kind"], p["subject_id"])
                for p in result.json()[listed]}

    def _retired(self, page_id):
        """(issue #1066, DD-011) the page row's retirement: act and seat."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT retired_act, retired_by, acked_at FROM "
                        "spine.pages WHERE tenant_id=%s AND page_id=%s",
                        (T1, page_id))
            return cur.fetchone()

    def _history(self, notice, person=WREN):
        with self.conn.cursor() as cur:
            cur.execute("SELECT task_id::text, reason, high_need, resolved_by, "
                        "resolved_reason, resolved_at, opened_at FROM "
                        "spine.restore_reach_tasks WHERE tenant_id=%s "
                        "AND notice_id=%s AND member_ref=%s ORDER BY task_id",
                        (T1, notice, person))
            tasks = cur.fetchall()
            cur.execute("SELECT p.page_id::text, p.subject_id::text, p.channel "
                        "FROM spine.pages p JOIN spine.restore_reach_tasks r "
                        "ON r.tenant_id=p.tenant_id AND r.task_id=p.subject_id "
                        "WHERE r.tenant_id=%s AND r.notice_id=%s AND "
                        "r.member_ref=%s AND p.subject_kind="
                        "'restore_reach_high_need' ORDER BY p.page_id",
                        (T1, notice, person))
            pages = cur.fetchall()
            cur.execute("SELECT literal, payload FROM spine.events "
                        "WHERE tenant_id=%s AND literal IN "
                        "('restore_reach.opened','restore_reach.resolved') "
                        "UNION ALL SELECT literal, payload FROM "
                        "spine.event_staging WHERE tenant_id=%s AND NOT folded AND literal IN "
                        "('restore_reach.opened','restore_reach.resolved')",
                        (T1, T1))
            events = sorted((lit, p["task_id"]) for lit, p in cur.fetchall()
                            if p["notice_id"] == notice
                            and p["member_ref"] == person)
        return tasks, pages, events

    def _approved(self, text, sign):
        card = self._report(text)
        self._beat(sign=sign)
        notice, state = self._notice_of(card)
        self.assertEqual(state, "draft")
        self._sign_in()
        result = self.client.post(f"/api/console/notices/{notice}/approve",
                                  json={"reason": "residents need the guidance"})
        self.assertEqual(result.status_code, 200, result.text)
        return card, notice

    def test_a_PUBLIC_resolve_survives_beats_without_a_new_task_or_page(self):
        sign, _, ca_path = self._authority()
        card, notice = self._approved("Loop Hall east stair has no power.", sign)
        sent = self._beat(wire=loop.FakeWire(refuse={loop.EP[WREN]}), sign=sign)
        self.assertEqual(sent["page"]["high_need_pages"], 1, sent)
        queue = self._queue(notice)
        self.assertEqual({r["member_ref"] for r in queue}, {WREN, NADIA})
        [task] = [r["task_id"] for r in queue if r["member_ref"] == WREN]
        subject = ("restore_reach_high_need", task)
        [page_id] = [page for page, target in self._outstanding_page_subjects().items()
                     if target == subject]
        self._resolve(task)
        # (issue #1066, DD-011: reversed) the resolve retires the page in the
        # resolver's name; it waits for nobody. Never delivered (this campus
        # sets no roster), it is not on the `retired` list either.
        self.assertNotIn(page_id, self._outstanding_page_subjects(),
                         "the resolved follow-up's page still waits on dispatch")
        self.assertNotIn(page_id, self._outstanding_page_subjects("retired"))
        self.assertEqual(self._retired(page_id),
                         ("restore_reach.resolved", loop.SEAT, None))
        before = self._history(notice)
        self.assertEqual(len(before[0]), 1)
        self.assertEqual(before[0][0][2:4], (True, loop.SEAT))
        self.assertEqual(len(before[1]), 1)
        self.assertEqual(before[2], [("restore_reach.opened", task),
                                     ("restore_reach.resolved", task)])
        for _ in range(3):
            beat = self._beat(sign=sign)
            self.assertEqual(beat["last_inch"]["opened"], 0, beat)
            self.assertEqual(beat["page"]["high_need_pages"], 0, beat)
            self.assertEqual({r["member_ref"] for r in self._queue(notice)},
                             {NADIA}, "a walked person reappeared on the queue")
            self.assertEqual(self._history(notice), before,
                             "the original task, events or page changed")
            self.assertNotIn(page_id, self._outstanding_page_subjects(),
                             "a later beat put the retired page back")
            self.assertEqual(self._retired(page_id),
                             ("restore_reach.resolved", loop.SEAT, None))
        # (issue #1066, DD-020: reversed) the page's own addressee is refused:
        # a retired page answers nobody, and nothing is staged.
        acknowledged = self.client.post(f"/api/console/pages/{page_id}/acknowledge", json={})
        self.assertEqual((acknowledged.status_code, acknowledged.json()["detail"]),
                         (409, "This page was retired because a named human closed "
                          "the item beneath it. Nothing was written."), acknowledged.text)
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE "
                        "tenant_id=%s AND literal='page.acknowledged' AND "
                        "payload->>'page_id'=%s", (T1, page_id))
            self.assertEqual(cur.fetchone()[0], 0)
        self.assertNotIn(page_id, self._outstanding_page_subjects(),
                         "the retired page is back on dispatch")
        self.assertEqual(self._rows(notice)[WREN][0], "failed",
                         "a human claim must not invent a transport receipt")
        self.assertIn(WREN, {r["member_ref"] for r in
                            restore_reach.derive_unreached(
                                self.conn, tenant_id=T1, notice_id=notice)},
                      "the transport diagnostic was silently redefined")
        # Another notice owes the same resident its own last inch and page.
        new_card, new_notice = self._approved(
            "Loop Hall west corridor exit light has failed.", sign)
        again = self._beat(wire=loop.FakeWire(refuse={loop.EP[WREN]}), sign=sign)
        self.assertEqual(again["page"]["high_need_pages"], 1, again)
        self.assertIn(WREN, {r["member_ref"] for r in self._queue(new_notice)})
        self.assertEqual(self._history(notice), before)
        self.assertEqual(len(self._history(new_notice)[1]), 1)
        # The unchanged, ordinary journey ending; no verifier fault injection.
        self._skeptic(card, ca_path)
        self._skeptic(new_card, ca_path)

    def _fixture_notice(self):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
        drafted = assess_and_draft(self.conn, tenant_id=T1, card_id=card,
                                   entities=[loop.HALL], owner_ref=loop.DESK,
                                   now=loop.NOW)
        notice = drafted["notice_id"]
        record_approval(self.conn, tenant_id=T1, notice_id=notice,
                        approver_ref=loop.SEAT, reason="fixture outage")
        self._row(notice, WREN, "sms", "failed")
        return notice

    def _connection(self, **kwargs):
        owned = []
        self.addCleanup(lambda: [c.close() for c in owned])
        conn = psycopg.connect(db_util.DSN, autocommit=True, **kwargs)
        owned.append(conn)
        conn.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
        conn.execute("SET statement_timeout='10s'")
        conn.execute("SET lock_timeout='8s'")
        return conn

    def test_b_a_resolve_after_derivation_is_seen_at_write_time(self):
        self._sign_in()
        for previously_open in (False, True):
            with self.subTest(previously_open=previously_open):
                notice = self._fixture_notice()
                if previously_open:
                    restore_reach.open_restore_reach_tasks(
                        self.conn, tenant_id=T1, notice_id=notice)
                derived, resume = threading.Event(), threading.Event()
                conn = self._connection()
                # Exercise non-default connection isolation too. The task
                # transaction must establish its own fresh-read contract.
                conn.isolation_level = psycopg.IsolationLevel.REPEATABLE_READ
                real = restore_reach.derive_unreached

                def paused(connection, **kwargs):
                    answer = real(connection, **kwargs)
                    if connection is conn:
                        derived.set()
                        if not resume.wait(10):
                            raise AssertionError("derivation was not released")
                    return answer

                with concurrent.futures.ThreadPoolExecutor(1) as pool:
                    with mock.patch.object(restore_reach, "derive_unreached", paused):
                        future = pool.submit(restore_reach.open_restore_reach_tasks,
                                             conn, tenant_id=T1, notice_id=notice)
                        try:
                            self.assertTrue(derived.wait(10), "no derivation")
                            if not previously_open:
                                restore_reach.open_restore_reach_tasks(
                                    self.conn, tenant_id=T1, notice_id=notice)
                            [task] = [r["task_id"] for r in self._queue(notice)]
                            self._resolve(task)
                        finally:
                            resume.set()
                        future.result(timeout=15)
                self.assertEqual(self._queue(notice), [],
                                 "stale derivation recreated the resolved task")
                self.assertEqual(len(self._history(notice)[0]), 1)

    def test_c_concurrent_first_sweeps_open_only_once(self):
        notice = self._fixture_notice()
        connections = [self._connection(), self._connection()]
        barrier = threading.Barrier(2)
        real = restore_reach.derive_unreached

        def together(connection, **kwargs):
            answer = real(connection, **kwargs)
            barrier.wait(timeout=10)
            return answer

        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            with mock.patch.object(restore_reach, "derive_unreached", together):
                futures = [pool.submit(restore_reach.open_restore_reach_tasks,
                                       c, tenant_id=T1, notice_id=notice)
                           for c in connections]
                results = [f.result(timeout=15) for f in futures]
        self.assertEqual(sum(r["opened"] for rows in results for r in rows), 1)
        self.assertEqual(len(self._history(notice)[0]), 1)
        self.assertEqual(len(self._history(notice)[2]), 1)

    def test_d_caller_owned_transactions_are_refused_before_any_write(self):
        notice = self._fixture_notice()
        conn = self._connection()
        with conn.transaction():
            with self.assertRaisesRegex(ValueError, "AUTOCOMMIT.*idle|idle.*AUTOCOMMIT"):
                restore_reach.open_restore_reach_tasks(
                    conn, tenant_id=T1, notice_id=notice)
        self.assertEqual(self._history(notice)[0], [])

    def test_e_a_first_insert_and_human_resolve_cannot_pass_a_waiting_sweep(self):
        self._insert_resolve_race(previously_open=False)

    def test_f_a_human_resolve_serializes_with_an_existing_tasks_sweep(self):
        self._insert_resolve_race(previously_open=True)

    def _insert_resolve_race(self, *, previously_open):
        """Pause immediately before INSERT: with no stable parent lock,
        another writer can open and a human close before this writer inserts.
        The observation is PostgreSQL's blocker list or the other operation's
        completion, never a sleep. This is a timing control, not a UI journey.
        """
        notice = self._fixture_notice()
        if previously_open:
            restore_reach.open_restore_reach_tasks(
                self.conn, tenant_id=T1, notice_id=notice)
        inserting, resume = threading.Event(), threading.Event()

        class PauseInsert(psycopg.Cursor):
            def execute(cursor, query, params=None, **kwargs):
                if isinstance(query, str) and query.startswith(
                        "INSERT INTO spine.restore_reach_tasks"):
                    inserting.set()
                    if not resume.wait(12):
                        raise AssertionError("insert was not released")
                return super().execute(query, params, **kwargs)

        first = self._connection(cursor_factory=PauseInsert)
        second = self._connection()

        def open_and_resolve():
            if not previously_open:
                restore_reach.open_restore_reach_tasks(
                    second, tenant_id=T1, notice_id=notice)
            with second.cursor() as cur:
                cur.execute("SELECT task_id FROM spine.restore_reach_tasks "
                            "WHERE tenant_id=%s AND notice_id=%s AND "
                            "member_ref=%s AND resolved_at IS NULL",
                            (T1, notice, WREN))
                task = str(cur.fetchone()[0])
            restore_reach.resolve_restore_reach_task(
                second, tenant_id=T1, task_id=task, resolver_ref=loop.SEAT,
                reason="walked to the resident during the sweep")

        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            a = pool.submit(restore_reach.open_restore_reach_tasks,
                            first, tenant_id=T1, notice_id=notice)
            try:
                self.assertTrue(inserting.wait(10), "no insert boundary")
                b = pool.submit(open_and_resolve)
                deadline = time.monotonic() + 10
                blocked = False
                while not b.done() and time.monotonic() < deadline:
                    with self.conn.cursor() as cur:
                        cur.execute("SELECT pg_blocking_pids(%s)",
                                    (second.info.backend_pid,))
                        blocked = first.info.backend_pid in cur.fetchone()[0]
                    if blocked:
                        break
                self.assertTrue(blocked or b.done(), "no measured ordering")
                if b.done():
                    b.result(timeout=1)
            finally:
                resume.set()
            a.result(timeout=15)
            b.result(timeout=15)
        tasks, _, events = self._history(notice)
        self.assertEqual(len(tasks), 1, "a first-insert race recreated the task")
        self.assertIsNotNone(tasks[0][5])
        self.assertEqual([e[0] for e in events],
                         ["restore_reach.opened", "restore_reach.resolved"])

    def test_g_a_newly_owed_person_on_the_same_notice_still_gets_a_task(self):
        """Fixture-level person grain: a notice-wide closure predicate would
        suppress this later failure. The failure row is seated deliberately;
        this is not a claim to a second public transport callback journey.
        """
        notice = self._fixture_notice()
        restore_reach.open_restore_reach_tasks(
            self.conn, tenant_id=T1, notice_id=notice)
        self._sign_in()
        [task] = [r["task_id"] for r in self._queue(notice)]
        self._resolve(task)
        before = self._history(notice)
        self._row(notice, NADIA, "sms", "failed")
        opened = restore_reach.open_restore_reach_tasks(
            self.conn, tenant_id=T1, notice_id=notice)
        self.assertEqual({r["member_ref"] for r in opened if r["opened"]},
                         {NADIA}, "closure crossed the person boundary")
        self.assertEqual({r["member_ref"] for r in self._queue(notice)},
                         {NADIA})
        self.assertEqual(self._history(notice), before)
        self.assertEqual(len(self._history(notice, NADIA)[0]), 1)

    def test_ambiguous_resend_puts_the_resident_on_the_console_in_the_same_beat(self):
        _, notice = self._approved("Loop Hall west stair lighting has failed.", sign=None)
        wire = guidance.Phones(lose={loop.EP[loop.TAM]})
        start = datetime.now(timezone.utc)
        deadline = start + timedelta(minutes=15)

        self._beat(wire=wire, send_clock=start)
        self._beat(wire=wire, send_clock=deadline - timedelta(microseconds=1))
        self.assertNotIn(loop.TAM, [r["member_ref"] for r in self._queue(notice)])

        self._beat(wire=wire, send_clock=deadline)
        tasks = [r for r in self._queue(notice) if r["member_ref"] == loop.TAM]
        self.assertEqual([r["reason"] for r in tasks], ["outcome_unknown"])


if __name__ == "__main__":
    unittest.main()
