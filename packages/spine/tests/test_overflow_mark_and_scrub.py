"""#510 · a drained flood-queue row is MARKED and its words REMOVED, never
deleted (founder ruling 160, 2026-09-30).

The ruling, as selected: "A drained queue row is marked done and the
person's words are removed from it in the same transaction. The runtime
still cannot delete any record, which keeps your migration's own promise.
Cost: every reader of the queue must agree on what "active" means." The
recorded reading adds: "a missing permission is never filed as poison."

EVERY TEST HERE RUNS THE PRODUCT AS `spine_app` (0116: NOLOGIN, no DELETE
on any `spine` table). A test-only login, `overflow_app_probe`, is created
in this class's own database cluster; it is NOSUPERUSER NOBYPASSRLS
NOINHERIT and holds exactly two memberships: `spine_app`, which it becomes
at connection start (`-c role=spine_app`, so `current_user` is `spine_app`
for every statement the product issues), and `spine_console_reader`, which
`console/queue.py::read_queue` assumes for the operator's read exactly as
it does on the owner's socket today (who grants that role to the
application's own login is Q-12's, and not decided here). The API
(`/api/reports`, the operator's sign-in, `/api/console/queue`) and the
standing worker (`worker.drain_tick`) are given that login and nothing
else. The owner's connection is the FIXTURE only: it clears the window
between tests, rolls the window by moving receipts back (the arithmetic
the damper reads, held by construction rather than by a sleep), plants a
row a test needs, and reads the raw table as the strongest possible
reader to prove what the done row still holds.

Fictional campus and identities only (`example.edu`).
"""
import contextlib
import json
import logging
import os
import pathlib
import sys
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine.intake import damper, worker  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T = db_util.TENANT
#: a second fictional campus sharing the table
T2 = "00000000-0000-4000-8000-0000000005a1"
CAP = 3
#: the migration that indexes the WAITING rows (#510 round two); a
#: provisional number, re-keyed at landing with its file and its row
MIGRATION = "0141"
#: done rows beside one waiting row in the plan witness
DONE_ROWS = 5000
PROBE = "overflow_app_probe"
PROBE_PASSWORD = "overflow-probe"
SEAT, SEAT_PASSWORD = "dean-rivera", "meridian-sandbox"  # 0092's sandbox seat

#: EVERY COLUMN `spine.intake_overflow` HAS, and what a done row keeps in
#: it. A column added later fails `test_a_queued_report_arrives_once...`
#: until someone decides whether it is hers and must be scrubbed.
COLUMNS = {
    "overflow_id": "kept: the row's own identity, minted by the database",
    "tenant_id": "kept: the campus, the row's RLS key",
    "payload": "SCRUBBED to {'source_channel': <lawful channel>} or {}",
    "source_channel": "kept: GENERATED from the scrubbed payload; the door "
                      "it came through, the same word spine.reports keeps",
    "contested_report_id": "SCRUBBED to NULL: GENERATED from the payload's "
                           "named report id (#841); NULL once drained and "
                           "scrubbed",
    "priority": "kept: the lane the law sorted it in (ruling 172 keeps it "
                "until removal)",
    "enqueued_at": "kept: when the queue received it (the report's own "
                   "provenance.time carries the same moment)",
    "not_before": "kept: the burst throttle's deferral moment",
    "drained_at": "THE MARK: set once, when the row left the queue",
}


class _Fixture(unittest.TestCase):
    """The class fixture and readers; it holds no test, so it runs none."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.owner.close)
        with cls.owner.cursor() as cur:
            cur.execute("DROP ROLE IF EXISTS " + PROBE)
            cur.execute(
                "CREATE ROLE " + PROBE + " LOGIN PASSWORD '" + PROBE_PASSWORD
                + "' NOSUPERUSER NOBYPASSRLS NOINHERIT NOCREATEDB "
                "NOCREATEROLE NOREPLICATION")
            cur.execute("GRANT spine_app TO " + PROBE)
            cur.execute("GRANT spine_console_reader TO " + PROBE)
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, 'overflow-neighbour', "
                "'Overflow Neighbour College (synthetic)', true)", (T2,))
        cls.addClassCleanup(cls._drop_probe)
        cls.app_dsn = make_conninfo(db_util.DSN, user=PROBE,
                                    password=PROBE_PASSWORD,
                                    options="-c role=spine_app")
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": cls.app_dsn,
            "SPINE_TENANT_ID": T,
            "SPINE_SESSION_SECRET": "test-session-secret"})
        env.start()
        cls.addClassCleanup(env.stop)
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        # A reporter and an operator see a status code, never a traceback.
        cls.client = TestClient(app, raise_server_exceptions=False)
        cls.addClassCleanup(cls.client.close)
        cls.app = cls._app_conn(T)
        cls.addClassCleanup(cls.app.close)

    @classmethod
    def _drop_probe(cls):
        # A role is the CLUSTER's, so it goes, or the next class in this
        # process finds the cluster changed and rebuilds the container.
        # `stop_db` ends every session the probe holds and drops this
        # class's `postgres`; the role is dropped from `template1`.
        db_util.stop_db()
        admin = db_util.DSN.rsplit("/", 1)[0] + "/template1"
        with psycopg.connect(admin, autocommit=True) as conn:
            conn.execute("DROP ROLE IF EXISTS " + PROBE)

    @classmethod
    def _app_conn(cls, tenant):
        conn = psycopg.connect(cls.app_dsn, autocommit=True)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                     (tenant,))
        return conn

    def setUp(self):
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": CAP}))
        self.client.cookies.clear()
        with self.owner.cursor() as cur:
            cur.execute("DELETE FROM intake_meta.content_keys")
            cur.execute("DELETE FROM spine.intake_overflow")
            cur.execute("DELETE FROM spine.staging_quarantine")
            cur.execute("DELETE FROM spine.reports")
            cur.execute("DELETE FROM spine.dek_registry")
            tenants = cur.execute(
                "SELECT DISTINCT tenant_id FROM spine.cards").fetchall()
            for (tenant,) in tenants:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (str(tenant),))
                cur.execute("DELETE FROM spine.cards WHERE tenant_id=%s",
                            (tenant,))
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))

    # ── fixtures and readers ────────────────────────────────────────────
    def _own(self, sql, *params):
        with self.owner.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall() if cur.description else cur.rowcount

    def _report(self, words, ref, **extra):
        r = self.client.post("/api/reports", json={
            "reporter_ref": ref, "content_text": words, **extra})
        return r.status_code, (r.json() if r.status_code == 200 else r.text)

    def _fill_the_window(self, tag):
        for i in range(CAP):
            got = self._report(f"The fictional {tag} hall lamp {i} is out.",
                               f"filler-{tag}-{i}@example.edu")
            self.assertEqual(got[0], 200, got)
            self.assertEqual(got[1]["disposition"], "admitted", got)

    def _queue_one(self, words, ref, **extra):
        got = self._report(words, ref, **extra)
        self.assertEqual(got[0], 200, got)
        self.assertEqual(got[1]["disposition"], "queued",
                         "the window was not full, so nothing queued")
        [(oid,)] = self._own(
            "SELECT overflow_id::text FROM spine.intake_overflow WHERE "
            "payload->>'content_text' = %s", words)
        return oid

    def _roll_the_window(self):
        """The flood is over: every landed report leaves the 60s window.
        The damper reads `received_at > now() - window`; moving receipts
        back is that arithmetic, by construction."""
        self._own("UPDATE spine.reports SET received_at = received_at - "
                  "make_interval(secs => %s)",
                  damper.ADMISSION["window_seconds"] * 5)

    def _sign_in(self):
        r = self.client.post("/api/console/session/login",
                             json={"handle": SEAT, "password": SEAT_PASSWORD})
        self.assertEqual(r.status_code, 200, r.text)

    def _operator_queue(self):
        r = self.client.get("/api/console/queue")
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def _cards_saying(self, page, words):
        return [row for row in page["rows"] if row["content_text"] == words]

    def _row(self, overflow_id):
        [(row,)] = self._own(
            "SELECT row_to_json(o) FROM spine.intake_overflow o "
            "WHERE overflow_id = %s", overflow_id)
        return row

    def _reports_saying(self, words):
        return self._own("SELECT count(*) FROM spine.reports "
                         "WHERE content_text = %s", words)[0][0]

    def _dead_letters(self):
        return self._own("SELECT staging_row, reason FROM "
                         "spine.staging_quarantine ORDER BY created_at")

    def _revoke(self, revoke, grant):
        """Take one right from `spine_app` for this test only (the probe
        login IS `spine_app` at connection start, so the right is the
        role's); the owner gives it back whatever happens."""
        self._own(revoke)
        self.addCleanup(self._own, grant)

    def _hold_against_writers(self, stack, table):
        """The owner, in one open transaction of its own, holds `table`
        against writers (readers pass) until `stack` closes."""
        holder = psycopg.connect(db_util.DSN)
        stack.callback(holder.close)
        stack.callback(holder.rollback)
        holder.execute(f"LOCK TABLE {table} IN EXCLUSIVE MODE")


class OverflowMarkAndScrubTest(_Fixture):
    # ── the witnesses ───────────────────────────────────────────────────
    def test_the_product_really_runs_as_the_restricted_role(self):
        """The precondition every other witness stands on: the worker's
        socket is `spine_app`, unprivileged, RLS-bound, holding no DELETE
        on any table of the record."""
        who = self.app.execute(
            "SELECT current_user, session_user, r.rolsuper, r.rolbypassrls "
            "FROM pg_roles r WHERE r.rolname = current_user").fetchone()
        self.assertEqual(who, ("spine_app", PROBE, False, False))
        deletable = self._own(
            "SELECT c.relname FROM pg_class c JOIN pg_namespace n "
            "ON n.oid = c.relnamespace WHERE n.nspname = 'spine' "
            "AND c.relkind IN ('r', 'p') "
            "AND has_table_privilege('spine_app', c.oid, 'DELETE')")
        self.assertEqual(deletable, [],
                         "the runtime role can delete from the record")

    def test_a_queued_report_arrives_once_and_its_row_keeps_none_of_her_words(
            self):
        """THE RULING'S QUESTION, DRIVEN. A flood queues her web report; the
        flood ends; the standing worker drains as `spine_app`. On main this
        is where the DELETE is refused. Read from the receiving side: the
        operator's queue shows her report ONCE, the backlog is empty, and
        the queue row is still there, marked, holding none of her words,
        her contact, or her own "when"."""
        tag = uuid.uuid4().hex[:10]
        words = (f"The handrail in the fictional {tag} stairwell is loose "
                 "and wobbles when you lean on it.")
        contact = f"ana.{tag}@example.edu"
        when = "2026-07-31T02:14:00+00:00"
        self._sign_in()
        self._fill_the_window(tag)
        oid = self._queue_one(words, contact, occurred_at=when)
        before = self._operator_queue()
        self.assertEqual(self._cards_saying(before, words), [])
        self.assertEqual(before["backlog"]["waiting"], 1)

        self._roll_the_window()
        out = worker.drain_tick(self.app, tenant_id=T)
        self.assertEqual(out["drained"], 1, out)
        self.assertIsNone(out["age_seconds"], out)

        after = self._operator_queue()
        [card] = self._cards_saying(after, words)
        self.assertEqual(card["report_count"], 1)
        self.assertEqual(after["backlog"]["waiting"], 0,
                         "a done row is still counted as waiting")
        self.assertIsNone(after["backlog"]["oldest_enqueued_at"])
        self.assertEqual(self._reports_saying(words), 1)
        self.assertEqual(self._dead_letters(), [])

        # THE DONE ROW, read by the owner (who sees every column).
        row = self._row(oid)
        self.assertEqual(set(row), set(COLUMNS),
                         "spine.intake_overflow gained or lost a column: "
                         "decide whether a done row may keep it")
        self.assertIsNotNone(row["drained_at"], "the row is not marked")
        self.assertEqual(row["payload"], {"source_channel": "member_web"})
        self.assertEqual(row["source_channel"], "member_web")
        self.assertIsNone(row["contested_report_id"])
        self.assertEqual(row["priority"], "normal")
        self.assertIsNone(row["not_before"])
        self.assertEqual(row["tenant_id"], T)
        text = json.dumps(row)
        for hers in (words, tag, contact, "2026-07-31", "direct"):
            self.assertNotIn(hers, text, "the done row still holds it")

        # A RETRY transfers nothing more: the done row is not claimable.
        again = worker.drain_tick(self.app, tenant_id=T)
        self.assertEqual(again["drained"], 0, again)
        self.assertEqual(self._reports_saying(words), 1)
        self.assertEqual(len(self._cards_saying(self._operator_queue(),
                                                words)), 1)

    def test_a_failure_mid_transfer_leaves_the_row_queued_with_its_words(self):
        """THE ONE TRANSACTION, broken on purpose at both seams: after the
        report is written and before the mark, and after the mark and the
        scrub. Either way nothing is half-done: no report, the row queued
        with every word, nothing dead-lettered (a world failure says nothing
        about the row), and the operator sees only the backlog. The same
        row then transfers once when the world recovers."""
        real_report = damper.intake_report
        real_finish = damper._finish_queued_row

        def after_the_report(*a, **kw):
            real_report(*a, **kw)
            raise psycopg.OperationalError("forced: the world failed after "
                                           "the report")

        def after_the_mark(*a, **kw):
            real_finish(*a, **kw)
            raise psycopg.OperationalError("forced: the world failed after "
                                           "the mark")

        self._sign_in()
        for seam, patch in (("intake_report", after_the_report),
                            ("_finish_queued_row", after_the_mark)):
            with self.subTest(seam):
                self.setUp()
                self._sign_in()
                tag = uuid.uuid4().hex[:10]
                words = f"The fictional {tag} lab door will not latch."
                self._fill_the_window(tag)
                oid = self._queue_one(words, f"bo.{tag}@example.edu")
                self._roll_the_window()
                with mock.patch.object(damper, seam, patch):
                    with self.assertRaises(psycopg.OperationalError):
                        damper.drain_overflow(self.app, tenant_id=T,
                                              source_channel="member_web")
                row = self._row(oid)
                self.assertIsNone(row["drained_at"], "a rolled-back mark")
                self.assertEqual(row["payload"]["content_text"], words,
                                 "her words left with the rollback")
                self.assertEqual(row["payload"]["reporter_ref"],
                                 f"bo.{tag}@example.edu")
                self.assertEqual(self._reports_saying(words), 0,
                                 "a report outlived its rolled-back transfer")
                self.assertEqual(self._dead_letters(), [])
                page = self._operator_queue()
                self.assertEqual(self._cards_saying(page, words), [])
                self.assertEqual(page["backlog"]["waiting"], 1)
                drained = damper.drain_overflow(self.app, tenant_id=T,
                                                source_channel="member_web")
                self.assertEqual(len(drained), 1)
                self.assertEqual(self._reports_saying(words), 1)
                self.assertEqual(self._row(oid)["payload"],
                                 {"source_channel": "member_web"})

    def test_two_workers_at_once_transfer_it_once(self):
        """Held by construction, never by speed: worker A's transfer is
        open (its row lock held, its mark uncommitted) while worker B runs.
        B takes nothing; once A commits, B still takes nothing; the report
        exists once. And when A's transaction is lost instead, B transfers
        the row it gets back — once."""
        for a_commits in (True, False):
            with self.subTest(a_commits=a_commits):
                self.setUp()
                self._sign_in()
                tag = uuid.uuid4().hex[:10]
                words = f"The fictional {tag} lift stops between floors."
                self._fill_the_window(tag)
                oid = self._queue_one(words, f"cy.{tag}@example.edu")
                self._roll_the_window()
                a = self._app_conn(T)
                b = self._app_conn(T)
                try:
                    a_took = None
                    try:
                        with a.transaction():
                            a_took = damper.drain_overflow(
                                a, tenant_id=T, source_channel="member_web")
                            self.assertEqual(len(a_took), 1)
                            self.assertEqual(
                                damper.drain_overflow(
                                    b, tenant_id=T,
                                    source_channel="member_web"), [],
                                "B claimed a row A holds")
                            if not a_commits:
                                raise psycopg.OperationalError("A is lost")
                    except psycopg.OperationalError:
                        self.assertFalse(a_commits)
                    b_took = damper.drain_overflow(
                        b, tenant_id=T, source_channel="member_web")
                    self.assertEqual(len(b_took), 0 if a_commits else 1)
                    self.assertEqual(damper.drain_overflow(
                        b, tenant_id=T, source_channel="member_web"), [])
                finally:
                    a.close()
                    b.close()
                self.assertEqual(self._reports_saying(words), 1)
                self.assertEqual(self._row(oid)["payload"],
                                 {"source_channel": "member_web"})
                self.assertEqual(len(self._cards_saying(
                    self._operator_queue(), words)), 1)

    def test_the_next_reporter_is_told_the_truth_once_the_queue_drained(self):
        """While people wait, a new reporter on the channel is QUEUED (told
        so). Once the flood has drained, the done rows are history, not
        load: the next reporter is ADMITTED. More done rows than the cap
        are left behind on purpose, so a reader that counted them would
        keep the door damped and queue her."""
        tag = uuid.uuid4().hex[:10]
        self._sign_in()
        self._fill_the_window(tag)
        queued = [f"The fictional {tag} room {i} has no heat."
                  for i in range(CAP + 1)]
        for i, words in enumerate(queued):
            self._queue_one(words, f"dee{i}.{tag}@example.edu")
        got = self._report(f"The fictional {tag} gate is stuck.",
                           f"eve.{tag}@example.edu")
        self.assertEqual((got[0], got[1]["disposition"]), (200, "queued"))
        for _ in range(4):
            self._roll_the_window()
            worker.drain_tick(self.app, tenant_id=T)
        self.assertEqual(
            self._own("SELECT count(*) FILTER (WHERE drained_at IS NULL), "
                      "count(*) FROM spine.intake_overflow")[0],
            (0, CAP + 2), "fixture: the queue did not drain into done rows")
        self.assertEqual(damper.window_counts(
            self.app, tenant_id=T, source_channel="member_web")[1], 0)
        self._roll_the_window()
        nxt = self._report(f"The fictional {tag} sink is leaking.",
                           f"fay.{tag}@example.edu")
        self.assertEqual(nxt[0], 200, nxt)
        self.assertEqual(nxt[1]["disposition"], "admitted",
                         "done rows still damp the door")
        page = self._operator_queue()
        for words in queued:
            self.assertEqual(len(self._cards_saying(page, words)), 1, words)

    def test_another_campus_rows_are_untouched_and_unreadable(self):
        """Draining this campus moves nothing of another's: its queued row
        keeps every word and stays waiting, and this campus's socket can
        neither read it, mark it, nor drain it."""
        tag = uuid.uuid4().hex[:10]
        theirs = f"The fictional neighbour {tag} quad lights are out."
        [(their_id,)] = self._own(
            "INSERT INTO spine.intake_overflow (tenant_id, payload) VALUES "
            "(%s, %s) RETURNING overflow_id::text", T2, json.dumps({
                "source_channel": "member_web",
                "reporter_ref": f"gus.{tag}@example.edu",
                "verification_tier": "unverified", "content_text": theirs,
                "provenance": {"source": "member_web", "chain": "direct"}}))
        self._sign_in()
        self._fill_the_window(tag)
        mine = f"The fictional {tag} bike rack is bent."
        self._queue_one(mine, f"hal.{tag}@example.edu")
        self._roll_the_window()
        self.assertEqual(worker.drain_tick(self.app, tenant_id=T)["drained"],
                         1)
        self.assertEqual(self._reports_saying(mine), 1)
        row = self._row(their_id)
        self.assertIsNone(row["drained_at"])
        self.assertEqual(row["payload"]["content_text"], theirs)
        with self.app.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.intake_overflow "
                        "WHERE tenant_id = %s", (T2,))
            self.assertEqual(cur.fetchone()[0], 0, "another campus's row "
                                                   "is readable here")
            cur.execute("UPDATE spine.intake_overflow SET drained_at = now()"
                        " WHERE overflow_id = %s", (their_id,))
            self.assertEqual(cur.rowcount, 0)
        self.assertEqual(damper.drain_overflow(
            self.app, tenant_id=T2, source_channel="member_web"), [])
        self.assertEqual(self._row(their_id)["payload"]["content_text"],
                         theirs)

    def test_as_spine_app_a_delete_on_the_queue_is_still_refused(self):
        tag = uuid.uuid4().hex[:10]
        self._fill_the_window(tag)
        words = f"The fictional {tag} hallway clock is wrong."
        oid = self._queue_one(words, f"ida.{tag}@example.edu")
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):
            self.app.execute("DELETE FROM spine.intake_overflow WHERE "
                             "tenant_id = %s AND overflow_id = %s", (T, oid))
        self.assertEqual(self._row(oid)["payload"]["content_text"], words)

    def test_age_and_backlog_skip_done_rows_and_lose_no_waiting_one(self):
        """Two queued reports, the first three hours old and the second one
        hour old, by construction. The first is drained. The oldest-waiting
        signal and the backlog now read the SECOND (not the done row's
        three hours, and not nothing), and the next tick still lands it."""
        tag = uuid.uuid4().hex[:10]
        self._sign_in()
        self._fill_the_window(tag)
        first = f"The fictional {tag} north door is propped open."
        second = f"The fictional {tag} south window blind is torn."
        self.assertEqual({damper.priority_of(first),
                          damper.priority_of(second)}, {"normal"},
                         "fixture: both must share one lane, so the claim "
                         "order between them is the queue's age")
        first_id = self._queue_one(first, f"jo.{tag}@example.edu")
        second_id = self._queue_one(second, f"kai.{tag}@example.edu")
        self._own("UPDATE spine.intake_overflow SET enqueued_at = now() - "
                  "interval '3 hours' WHERE overflow_id = %s", first_id)
        self._own("UPDATE spine.intake_overflow SET enqueued_at = now() - "
                  "interval '1 hour' WHERE overflow_id = %s", second_id)
        [(waiting_since,)] = self._own(
            "SELECT enqueued_at FROM spine.intake_overflow "
            "WHERE overflow_id = %s", second_id)
        self._roll_the_window()
        [took] = damper.drain_overflow(self.app, tenant_id=T,
                                       source_channel="member_web", limit=1)
        self.assertEqual(took["overflow_id"], first_id, "oldest first")
        age = damper.overflow_age_seconds(self.app, tenant_id=T)
        self.assertIsNotNone(age, "a waiting row was lost from the signal")
        self.assertGreaterEqual(age, 3600)
        self.assertLess(age, 2 * 3600, "the done row's age is still read")
        self.assertEqual(damper.window_counts(
            self.app, tenant_id=T, source_channel="member_web")[1], 1)
        backlog = self._operator_queue()["backlog"]
        self.assertEqual(backlog["waiting"], 1)
        from datetime import datetime
        self.assertEqual(datetime.fromisoformat(backlog["oldest_enqueued_at"]),
                         waiting_since)
        out = worker.drain_tick(self.app, tenant_id=T)
        self.assertEqual(out["drained"], 1, out)
        self.assertIsNone(out["age_seconds"])
        self.assertEqual(self._reports_saying(second), 1)

    def test_a_tick_does_not_spin_on_done_rows(self):
        """The standing worker's own "is anything still waiting here?" read
        agrees too. A channel holding one done row and one DEFERRED row
        (the burst throttle's `not_before`, an hour ahead) has nothing
        claimable: the tick asks the drain once and moves on, instead of
        reading the done row as waiting and retrying its whole budget under
        the arrival lock (`worker.MAX_ROWS_PER_CHANNEL` times)."""
        tag = uuid.uuid4().hex[:10]
        self._fill_the_window(tag)
        done = f"The fictional {tag} east bench is cracked."
        self._queue_one(done, f"ola.{tag}@example.edu")
        self._roll_the_window()
        self.assertEqual(len(damper.drain_overflow(
            self.app, tenant_id=T, source_channel="member_web")), 1)
        # Only a done row: no channel has anything waiting at all.
        with mock.patch.object(worker.damper, "drain_overflow",
                               wraps=damper.drain_overflow) as drain:
            out = worker.drain_tick(self.app, tenant_id=T)
        self.assertEqual((out["drained"], drain.call_count), (0, 0),
                         "a channel holding only a done row was drained")
        self._own(
            "INSERT INTO spine.intake_overflow (tenant_id, payload, "
            "not_before) VALUES (%s, %s, now() + interval '1 hour')",
            T, json.dumps({
                "source_channel": "member_web",
                "reporter_ref": f"pia.{tag}@example.edu",
                "verification_tier": "unverified",
                "content_text": f"The fictional {tag} west bench is cracked.",
                "provenance": {"source": "member_web", "chain": "direct"}}))
        with mock.patch.object(worker.damper, "drain_overflow",
                               wraps=damper.drain_overflow) as drain:
            out = worker.drain_tick(self.app, tenant_id=T)
        self.assertEqual(out["drained"], 0, out)
        self.assertEqual(drain.call_count, 1,
                         "the tick read a done row as still waiting and "
                         "spun its budget on a channel with nothing "
                         "claimable")
        self.assertIsNotNone(out["age_seconds"],
                             "the deferred row is waiting and was lost "
                             "from the signal")

    def test_a_missing_permission_is_never_filed_as_poison(self):
        """The ruling's reading, verbatim: "a missing permission is never
        filed as poison." Built by construction: the runtime role loses
        INSERT on the reports table, so the transfer is refused for a
        reason about the ROLE, not the row. It is raised as what it is; the
        row stays queued with its words; nothing is dead-lettered."""
        tag = uuid.uuid4().hex[:10]
        self._fill_the_window(tag)
        words = f"The fictional {tag} fountain is overflowing."
        oid = self._queue_one(words, f"lou.{tag}@example.edu")
        self._roll_the_window()
        self._own("REVOKE INSERT ON spine.reports FROM spine_app")
        try:
            with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                damper.drain_overflow(self.app, tenant_id=T,
                                      source_channel="member_web")
        finally:
            self._own("GRANT INSERT ON spine.reports TO spine_app")
        self.assertEqual(self._dead_letters(), [],
                         "a missing permission was filed as poison")
        row = self._row(oid)
        self.assertIsNone(row["drained_at"])
        self.assertEqual(row["payload"]["content_text"], words)
        self.assertEqual(len(damper.drain_overflow(
            self.app, tenant_id=T, source_channel="member_web")), 1)

    def test_poison_and_an_unchanneled_row_are_dead_lettered_and_scrubbed(
            self):
        """The two other ways a row leaves the queue, as `spine_app`: a row
        the store refuses (poison) and a row naming no lawful channel. Each
        is copied whole to the dead letter (#517 is the later scrub there)
        and its queue row is marked and scrubbed in the same transaction.
        A second sweep files nothing more: a done row is not swept twice."""
        tag = uuid.uuid4().hex[:10]
        poison_words = f"Fictional poison {tag}: the boiler room hums."
        stray_words = f"Fictional stray {tag}: the fax is jammed."
        [(poison_id,)] = self._own(
            "INSERT INTO spine.intake_overflow (tenant_id, payload) VALUES "
            "(%s, %s) RETURNING overflow_id::text", T, json.dumps({
                "source_channel": "member_web",
                "reporter_ref": f"max.{tag}@example.edu",
                "verification_tier": "unverified",
                "content_text": poison_words, "provenance": {}}))
        [(stray_id,)] = self._own(
            "INSERT INTO spine.intake_overflow (tenant_id, payload) VALUES "
            "(%s, %s) RETURNING overflow_id::text", T, json.dumps({
                "source_channel": "member_fax",
                "reporter_ref": f"ned.{tag}@example.edu",
                "content_text": stray_words}))
        self.assertEqual(damper.drain_overflow(
            self.app, tenant_id=T, source_channel="member_web"), [])
        self.assertEqual(damper.sweep_unchanneled(self.app, tenant_id=T), 1)
        self.assertEqual(damper.sweep_unchanneled(self.app, tenant_id=T), 0,
                         "a done row was swept again")
        letters = self._dead_letters()
        self.assertEqual(
            sorted((s["overflow_id"], s["payload"]["content_text"], r)
                   for s, r in letters),
            sorted([(poison_id, poison_words,
                     "undrainable intake_overflow row: ValueError"),
                    (stray_id, stray_words,
                     "queue row names no usable source_channel")]))
        for oid, kept in ((poison_id, {"source_channel": "member_web"}),
                          (stray_id, {})):
            row = self._row(oid)
            self.assertIsNotNone(row["drained_at"])
            self.assertEqual(row["payload"], kept)
            self.assertNotIn(tag, json.dumps(row))
        self.assertIsNone(damper.overflow_age_seconds(self.app, tenant_id=T))
        self.assertEqual(worker.drain_tick(self.app, tenant_id=T)["swept"], 0)

    # ── round two (#510): the guards and readers each get their witness ──
    def _quarantine_page(self):
        r = self.client.get("/api/console/quarantine")
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def test_a_row_one_worker_failed_and_another_landed_is_not_dead_lettered(
            self):
        """THE DEAD-LETTER RACE, held by construction (the checker's c4,
        F2). Worker A's transfer fails for a reason that is not the
        world's (a version-skewed worker that cannot read this payload
        shape); its row transaction rolls back and so RELEASES the claim;
        worker B lands the row; only then does A's dead-letter transaction
        run. A must find the row already done (the finish's once-guard,
        `AND drained_at IS NULL`) and so file nothing (W2 files the dead
        letter only when its own transaction finished the row). Otherwise
        her landed report is also copied whole into the quarantine, shown
        to the operator as undrainable, and re-admittable as a second
        report."""
        tag = uuid.uuid4().hex[:10]
        words = f"The fictional {tag} north door is propped open."
        contact = f"kit.{tag}@example.edu"
        self._sign_in()
        self._fill_the_window(tag)
        oid = self._queue_one(words, contact)
        self._roll_the_window()
        a, b = self._app_conn(T), self._app_conn(T)
        self.addCleanup(a.close)
        self.addCleanup(b.close)
        real_report = damper.intake_report
        real_finish = damper._finish_queued_row
        b_took = []

        def a_cannot_read_it(conn, **kw):
            if conn is a:
                raise KeyError("forced: worker A cannot read this payload")
            return real_report(conn, **kw)

        def b_lands_it_first(cur, **kw):
            # A reaches the finish only in its dead-letter transaction
            # (its transfer raised before W1): B drains right then.
            if cur.connection is a and not b_took:
                b_took.append(damper.drain_overflow(
                    b, tenant_id=T, source_channel="member_web"))
            return real_finish(cur, **kw)

        with mock.patch.object(damper, "intake_report", a_cannot_read_it), \
                mock.patch.object(damper, "_finish_queued_row",
                                  b_lands_it_first):
            a_took = damper.drain_overflow(a, tenant_id=T,
                                           source_channel="member_web")
        self.assertEqual(a_took, [])
        self.assertEqual([len(took) for took in b_took], [1],
                         "fixture: B did not land the row A released")
        self.assertEqual(self._reports_saying(words), 1)
        self.assertEqual(self._dead_letters(), [],
                         "a landed report was also dead-lettered, whole")
        self.assertEqual(self._quarantine_page()["quarantined"], [],
                         "the operator is shown a landed report as "
                         "undrainable")
        self.assertEqual(len(self._cards_saying(self._operator_queue(),
                                                words)), 1)
        row = self._row(oid)
        self.assertIsNotNone(row["drained_at"])
        self.assertEqual(row["payload"], {"source_channel": "member_web"})
        self.assertIsNone(row["contested_report_id"])

    def test_a_tick_takes_no_turn_on_a_channel_holding_only_done_rows(self):
        """`worker._queued_channels` reads `ACTIVE` (F9's M5 had one
        witness). One channel holds only a done row; another holds one
        waiting report. The tick drains the waiting channel and asks
        nothing of the done one: a done row names no channel to drain, so
        the tick takes no arrival lock and spends no claim on it."""
        tag = uuid.uuid4().hex[:10]
        self._fill_the_window(tag)
        self._queue_one(f"The fictional {tag} east bench is cracked.",
                        f"ola.{tag}@example.edu")
        self._roll_the_window()
        self.assertEqual(len(damper.drain_overflow(
            self.app, tenant_id=T, source_channel="member_web")), 1)
        mail = f"Fictional {tag} mail: the north lot gate is broken."
        for i, (ref, words) in enumerate((
                (f"mail-filler-{tag}@example.edu",
                 f"Fictional {tag} mail filler: a bin is full."),
                (f"mail-filler2-{tag}@example.edu",
                 f"Fictional {tag} mail filler: a sign is down."),
                (f"mail-filler3-{tag}@example.edu",
                 f"Fictional {tag} mail filler: a tap drips."),
                (f"jax.{tag}@example.edu", mail))):
            out = damper.submit_report(
                self.app, tenant_id=T, source_channel="campus_email",
                reporter_ref=ref, verification_tier="unverified",
                content_text=words,
                provenance={"source": "campus_email", "chain": "direct"})
            self.assertEqual(out["disposition"],
                             "overflowed" if i == CAP else "admitted", out)
        self._roll_the_window()
        with mock.patch.object(worker.damper, "drain_overflow",
                               wraps=damper.drain_overflow) as drain:
            out = worker.drain_tick(self.app, tenant_id=T)
        self.assertEqual(out["drained"], 1, out)
        self.assertEqual(
            sorted({c.kwargs["source_channel"] for c in drain.call_args_list}),
            ["campus_email"],
            "the tick took a turn on a channel holding only a done row")
        self.assertEqual(self._reports_saying(mail), 1)

    def test_a_tick_that_dead_letters_a_row_does_not_spin_on_it(self):
        """`worker._still_queued` reads `ACTIVE` (F9's M6 had one
        witness). The tick's drain carries a poison row to the dead
        letter and so returns nothing; the tick then asks whether anything
        still waits on that channel. The row it just finished is done, so
        the answer is no and the tick moves on after ONE claim, instead of
        retrying its whole budget (`worker.MAX_ROWS_PER_CHANNEL`) under
        the arrival lock."""
        tag = uuid.uuid4().hex[:10]
        poison = f"Fictional poison {tag}: the boiler room hums."
        self._own(
            "INSERT INTO spine.intake_overflow (tenant_id, payload) VALUES "
            "(%s, %s)", T, json.dumps({
                "source_channel": "member_web",
                "reporter_ref": f"max.{tag}@example.edu",
                "verification_tier": "unverified",
                "content_text": poison, "provenance": {}}))
        with mock.patch.object(worker.damper, "drain_overflow",
                               wraps=damper.drain_overflow) as drain:
            out = worker.drain_tick(self.app, tenant_id=T)
        self.assertEqual(out["drained"], 0, out)
        self.assertEqual(len(self._dead_letters()), 1)
        self.assertEqual(drain.call_count, 1,
                         "the tick read the row it had just dead-lettered "
                         "as still waiting and spun its budget")

    def test_a_second_drainer_finds_nothing_while_the_landing_is_open(self):
        """THE ONE TRANSACTION, from a second drainer's side (F7: one
        subtest caught the split before this). Worker A has written her
        report and is at the mark; at that moment worker B drains the same
        channel. The landing and the mark commit together, so A still
        holds the row: B takes nothing, and the report exists once. Were
        the mark its own later transaction, the row would be free and
        unmarked between the two, and B would land her report again."""
        tag = uuid.uuid4().hex[:10]
        words = f"The fictional {tag} lift stops between floors."
        self._sign_in()
        self._fill_the_window(tag)
        oid = self._queue_one(words, f"cy.{tag}@example.edu")
        self._roll_the_window()
        a, b = self._app_conn(T), self._app_conn(T)
        self.addCleanup(a.close)
        self.addCleanup(b.close)
        real_finish = damper._finish_queued_row
        b_took = []

        def b_drains_at_the_mark(cur, **kw):
            if cur.connection is a and not b_took:
                b_took.append(damper.drain_overflow(
                    b, tenant_id=T, source_channel="member_web"))
            return real_finish(cur, **kw)

        with mock.patch.object(damper, "_finish_queued_row",
                               b_drains_at_the_mark):
            a_took = damper.drain_overflow(a, tenant_id=T,
                                           source_channel="member_web")
        self.assertEqual(len(a_took), 1)
        self.assertEqual(b_took, [[]], "B landed a row A had not finished")
        self.assertEqual(self._reports_saying(words), 1)
        self.assertEqual(len(self._cards_saying(self._operator_queue(),
                                                words)), 1)
        self.assertEqual(self._row(oid)["payload"],
                         {"source_channel": "member_web"})

    def test_a_queued_text_arrives_once_and_its_row_keeps_none_of_it(self):
        """A TEXTED report (`/webhooks/sms/inbound`, `member_sms`) queued by
        a flood of texts and drained by the standing worker as
        `spine_app`: she is told it is queued, it lands once on the
        operator's queue, and the done row keeps only `member_sms`, never
        her words or her number. Numbers are fictional (555-01xx)."""
        tag = uuid.uuid4().hex[:10]
        for i in range(CAP):
            r = self.client.post("/webhooks/sms/inbound", json={
                "from_number": "+1201" + f"555014{i + 2}",
                "body": f"The fictional {tag} bus shelter {i} light is out"})
            self.assertEqual((r.status_code, r.json()["disposition"]),
                             (200, "admitted"), r.text)
        words = f"The fictional {tag} crosswalk signal is stuck on red"
        number = "+12015550146"
        r = self.client.post("/webhooks/sms/inbound", json={
            "from_number": number, "body": words})
        self.assertEqual((r.status_code, r.json()["disposition"]),
                         (200, "queued"), r.text)
        [(oid,)] = self._own("SELECT overflow_id::text FROM "
                             "spine.intake_overflow WHERE payload->>"
                             "'content_text' = %s", words)
        self._sign_in()
        self._roll_the_window()
        self.assertEqual(worker.drain_tick(self.app, tenant_id=T)["drained"],
                         1)
        self.assertEqual(self._own(
            "SELECT source_channel, reporter_ref FROM spine.reports WHERE "
            "content_text = %s", words), [("member_sms", number)])
        self.assertEqual(len(self._cards_saying(self._operator_queue(),
                                                words)), 1)
        row = self._row(oid)
        self.assertIsNotNone(row["drained_at"])
        self.assertEqual(row["payload"], {"source_channel": "member_sms"})
        self.assertEqual(row["source_channel"], "member_sms")
        text = json.dumps(row)
        for hers in (tag, number, number[-7:], "relay"):  # #502: the bare tail too
            self.assertNotIn(hers, text, "the done row still holds it")

    def test_an_arrival_is_not_lost_when_the_drain_beside_it_lacks_a_right(
            self):
        """F4, under the founder's standing delegation of 22 November 2026.
        The report door carries a little of the queue forward on each
        arrival (`submit_report`'s opportunistic drain, door F1). When the
        role lacks a right that drain needs (here UPDATE on the queue,
        which its claim's `FOR UPDATE` requires), that is about the ROLE,
        never her report and never the waiting row (ruling 160's reading:
        "a missing permission is never filed as poison"). Her submission
        goes on to the disposition the same admission rule gives when the
        drain lands nothing: admitted while the window has room for her
        beside the backlog, queued when it does not. The refusal is not
        swallowed: the standing worker's own tick still raises it, and
        one log line names it, carrying nobody's words or contact. The
        waiting row keeps its words and stays waiting.

        THE CONTEST DOOR (`appeal.submit_appeal`) and the receipt page's
        contest run no drain of their own (`_drain_locked` has one caller,
        `submit_report`; its callers are the web report door ~~and the text
        door~~, the text door and the console's re-admission from
        quarantine, `damper.readmit_quarantined` — 2026-11-22, #510 round
        three), so this cure has nothing to confine there."""
        for disposition in ("admitted", "queued"):
            with self.subTest(disposition):
                try:
                    self.setUp()
                    self._sign_in()
                    tag = uuid.uuid4().hex[:10]
                    self._fill_the_window(tag)
                    waiting = [f"The fictional {tag} room {i} has no heat."
                               for i in range(1 if disposition == "admitted"
                                              else CAP)]
                    for i, w in enumerate(waiting):
                        self._queue_one(w, f"dee{i}.{tag}@example.edu")
                    self._roll_the_window()
                    self._revoke("REVOKE UPDATE ON spine.intake_overflow "
                                 "FROM spine_app",
                                 "GRANT UPDATE ON spine.intake_overflow "
                                 "TO spine_app")
                    words = (f"The fictional {tag} side gate is unlocked "
                             "at night.")
                    contact = f"eli.{tag}@example.edu"
                    logged = self._warnings_from(damper.__name__)
                    got = self._report(words, contact)
                    self.assertEqual(got[0], 200, got)
                    self.assertEqual(got[1]["disposition"], disposition, got)
                    self.assertEqual(len(logged), 1, logged)
                    self.assertIn("InsufficientPrivilege", logged[0])
                    for hers in [tag, contact, *waiting]:
                        self.assertNotIn(hers, logged[0])
                    page = self._operator_queue()
                    if disposition == "admitted":
                        self.assertEqual(self._reports_saying(words), 1)
                        self.assertEqual(
                            len(self._cards_saying(page, words)), 1)
                        self.assertEqual(page["backlog"]["waiting"], 1)
                    else:
                        self.assertEqual(self._reports_saying(words), 0)
                        self.assertEqual(self._own(
                            "SELECT count(*) FROM spine.intake_overflow "
                            "WHERE drained_at IS NULL AND "
                            "payload->>'content_text' = %s", words)[0][0], 1)
                        self.assertEqual(page["backlog"]["waiting"], CAP + 1)
                    # the waiting rows: untouched, waiting, every word kept
                    self.assertEqual(sorted(self._own(
                        "SELECT payload->>'content_text' FROM "
                        "spine.intake_overflow WHERE drained_at IS NULL AND "
                        "payload->>'content_text' <> %s", words)),
                        sorted((w,) for w in waiting))
                    self.assertEqual(self._dead_letters(), [])
                    # …and the standing worker still ends loudly on it
                    with self.assertRaises(
                            psycopg.errors.InsufficientPrivilege):
                        worker.drain_tick(self._fresh_app_conn(),
                                          tenant_id=T)
                finally:
                    self.doCleanups()

    def test_any_other_failure_of_the_drain_beside_an_arrival_is_raised(
            self):
        """D5's other half (#510 round three, the checker's G1). The door
        catches `MISSING_RIGHT` and ONLY that class around the drain beside
        an arrival. Every other failure of that drain still fails her
        request, as it did before the cure: it is raised through the door
        (this test's client lets the server's exception through, so its
        class is seen), nothing of hers is stored half-way (the door's one
        transaction rolls back), the waiting rows stay waiting with their
        words, nothing is dead-lettered, and the access line is not
        written for it.

        Each failure arrives AFTER the drain's own savepoint has rolled
        back, so her transaction is still usable and only the catch
        decides: a catch widened past `MISSING_RIGHT` would let her go on
        (here to `queued`, which writes only to the queue) and answer 200.

        - THE WORLD (`LockNotAvailable`, an `OperationalError`): the owner
          holds `spine.reports` against writers and the door's login waits
          at most `lock_timeout`, so the drain's landing gives up. (A
          killed connection is not used: her next statement fails on the
          dead socket whatever the catch, so it could not tell.)
        - A PROGRAMMING ERROR that is not a right (`UndefinedColumn`): the
          claim names a column the table does not have.
        - THE DRAIN'S OWN `RuntimeError` ("finished by another transaction
          while this one held its claim"). By construction it never
          leaves `_drain_locked`: it is raised inside the row's savepoint
          and taken by the dead-letter arm, which files nothing when the
          other transaction finished the row
          (`test_a_row_one_worker_failed_and_another_landed_is_not_dead_
          lettered`). So it is raised at the drain's boundary, as any
          internal error escaping the drain would arrive."""
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        claim_without_its_column = damper._CLAIM_SQL.replace(
            "priority), enqueued_at LIMIT", "priority), enqueued_gone LIMIT")
        self.assertNotEqual(claim_without_its_column, damper._CLAIM_SQL,
                            "fixture: the claim's text moved")

        def the_world(stack):
            stack.enter_context(mock.patch.dict(os.environ, {
                "SPINE_DATABASE_URL": make_conninfo(
                    self.app_dsn,
                    options="-c role=spine_app -c lock_timeout=300ms")}))
            self._hold_against_writers(stack, "spine.reports")

        def a_programming_error(stack):
            stack.enter_context(mock.patch.object(
                damper, "_CLAIM_SQL", claim_without_its_column))

        def the_drains_own(stack):
            stack.enter_context(mock.patch.object(
                damper, "_drain_locked", side_effect=RuntimeError(
                    "queue row 0 was finished by another transaction "
                    "while this one held its claim")))

        for failure, raised in (
                (the_world, psycopg.errors.LockNotAvailable),
                (a_programming_error, psycopg.errors.UndefinedColumn),
                (the_drains_own, RuntimeError)):
            with self.subTest(raised.__name__):
                try:
                    self.setUp()
                    tag = uuid.uuid4().hex[:10]
                    self._fill_the_window(tag)
                    waiting = [f"The fictional {tag} room {i} has no heat."
                               for i in range(CAP)]
                    for i, w in enumerate(waiting):
                        self._queue_one(w, f"dee{i}.{tag}@example.edu")
                    self._roll_the_window()
                    keys = self._own("SELECT count(*) FROM "
                                     "intake_meta.content_keys")[0][0]
                    door = TestClient(app, raise_server_exceptions=True)
                    self.addCleanup(door.close)
                    words = (f"The fictional {tag} side gate is unlocked "
                             "at night.")
                    logged = self._warnings_from(damper.__name__)
                    with contextlib.ExitStack() as stack:
                        failure(stack)
                        with self.assertRaises(raised):
                            door.post("/api/reports", json={
                                "reporter_ref": f"eli.{tag}@example.edu",
                                "content_text": words})
                    self.assertEqual(logged, [],
                                     "a failure that is not a right was "
                                     "logged and swallowed")
                    self.assertEqual(self._reports_saying(words), 0)
                    self.assertEqual(self._own(
                        "SELECT count(*) FROM spine.intake_overflow WHERE "
                        "payload->>'content_text' = %s", words)[0][0], 0,
                        "her report was queued although her request failed")
                    self.assertEqual(self._own(
                        "SELECT count(*) FROM intake_meta.content_keys")[0][0],
                        keys)
                    self.assertEqual(sorted(self._own(
                        "SELECT payload->>'content_text' FROM "
                        "spine.intake_overflow WHERE drained_at IS NULL")),
                        sorted((w,) for w in waiting))
                    self.assertEqual(self._own(
                        "SELECT count(*) FROM spine.intake_overflow WHERE "
                        "drained_at IS NOT NULL")[0][0], 0)
                    self.assertEqual(self._dead_letters(), [])
                finally:
                    self.doCleanups()

    def test_a_row_security_refusal_beside_an_arrival_is_named_as_it_is(
            self):
        """The checker's reasoned note on G1, run. SQLSTATE 42501
        (`InsufficientPrivilege`) is raised for a missing grant AND for a
        row-security policy that refuses a write ("new row violates
        row-level security policy"). Built by construction: a RESTRICTIVE
        policy, made for this test only, refuses `spine_app` the queue
        UPDATE that marks a row done. The door's catch takes it, as the
        same class: like a missing grant it is about the role's access,
        never her report and never the waiting row, so she goes on, the
        row keeps its words and nothing is dead-lettered. The one line
        says what is known, the SQLSTATE and its class, and does not call
        it a right the role lacks, which it is not."""
        tag = uuid.uuid4().hex[:10]
        self._fill_the_window(tag)
        waiting = f"The fictional {tag} room 0 has no heat."
        oid = self._queue_one(waiting, f"dee.{tag}@example.edu")
        self._roll_the_window()
        self._own("CREATE POLICY overflow_r3_refuses_the_mark ON "
                  "spine.intake_overflow AS RESTRICTIVE FOR UPDATE TO "
                  "spine_app USING (true) WITH CHECK (drained_at IS NULL)")
        self.addCleanup(self._own, "DROP POLICY overflow_r3_refuses_the_mark"
                                   " ON spine.intake_overflow")
        with self.assertRaises(psycopg.errors.InsufficientPrivilege) as ctx:
            damper.drain_overflow(self._fresh_app_conn(), tenant_id=T,
                                  source_channel="member_web")
        self.assertIn("row-level security", str(ctx.exception),
                      "fixture: the refusal is not the policy's")
        words = f"The fictional {tag} side gate is unlocked at night."
        contact = f"eli.{tag}@example.edu"
        logged = self._warnings_from(damper.__name__)
        got = self._report(words, contact)
        self.assertEqual(got[0], 200, got)
        self.assertEqual(got[1]["disposition"], "admitted", got)
        self.assertEqual(self._reports_saying(words), 1)
        self.assertEqual(self._reports_saying(waiting), 0)
        row = self._row(oid)
        self.assertIsNone(row["drained_at"])
        self.assertEqual(row["payload"]["content_text"], waiting)
        self.assertEqual(self._dead_letters(), [])
        self.assertEqual(len(logged), 1, logged)
        self.assertIn("InsufficientPrivilege", logged[0])
        self.assertIn("42501", logged[0])
        self.assertNotIn("right the role lacks", logged[0],
                         "a row-security refusal named a missing right")
        for hers in (tag, contact, waiting, words):
            self.assertNotIn(hers, logged[0])

    def _warnings_from(self, name):
        """Every WARNING-or-worse line the named logger emits for the rest
        of this test, formatted as it would be written."""
        lines, logger = [], logging.getLogger(name)
        handler = logging.Handler(logging.WARNING)
        handler.emit = lambda record: lines.append(
            f"{record.levelname}:{record.name}:{record.getMessage()}")
        logger.addHandler(handler)
        self.addCleanup(logger.removeHandler, handler)
        return lines

    def _fresh_app_conn(self):
        conn = self._app_conn(T)
        self.addCleanup(conn.close)
        return conn

    def test_the_waiting_rows_are_read_by_their_own_indexes(self):
        """F3, cured by migration `MIGRATION`. Done rows stay until #516's
        maintenance removal, so every read of the WAITING queue on the
        arrival path (the claim, the bounded backlog count, the age) must
        not walk them. With many done rows and one waiting row, as
        `spine_app`, each statement is served by its partial index and no
        done row is read; and that index's ARRAY literal is the law's
        order (0010's is pinned by test_damper's claim-order test)."""
        import re
        from packages.spine.tests.sqltext import strip_comments
        self._own(
            "INSERT INTO spine.intake_overflow (tenant_id, payload, priority,"
            " enqueued_at, drained_at) SELECT %s, "
            "'{\"source_channel\": \"member_web\"}'::jsonb, 'normal', "
            "now() - make_interval(secs => g), now() - make_interval(secs => "
            "g) + interval '1 second' FROM generate_series(1, %s) g",
            T, DONE_ROWS)
        self._own(
            "INSERT INTO spine.intake_overflow (tenant_id, payload) VALUES "
            "(%s, %s)", T, json.dumps({
                "source_channel": "member_web",
                "reporter_ref": "zed@example.edu",
                "verification_tier": "unverified",
                "content_text": "Fictional: a lamp is out.",
                "provenance": {"source": "member_web", "chain": "direct"}}))
        self._own("ANALYZE spine.intake_overflow")
        claim, age = ("intake_overflow_waiting_claim_by_channel",
                      "intake_overflow_waiting_age")
        reads = {
            "claim": (damper._CLAIM_SQL, (T, "member_web"), {claim}),
            # the count needs only a tenant-leading WAITING index, and
            # either serves it (measured at 200,000 done rows: the planner
            # took the claim one), so pinning one would pin an accident
            "backlog": (damper._BACKLOG_COUNT_SQL, (T, CAP), {claim, age}),
            "age": ("SELECT EXTRACT(EPOCH FROM now() - min(enqueued_at)) "
                    "FROM spine.intake_overflow WHERE tenant_id = %s AND "
                    + damper.ACTIVE, (T,), {age}),
        }
        for label, (sql, params, servers) in reads.items():
            with self.subTest(label):
                with self.app.transaction():
                    (plan,) = self.app.execute(
                        "EXPLAIN (ANALYZE, FORMAT JSON) " + sql,
                        params).fetchone()
                nodes, kinds, removed = [plan[0]["Plan"]], [], 0
                while nodes:
                    node = nodes.pop()
                    kinds.append((node["Node Type"], node.get("Index Name")))
                    removed += node.get("Rows Removed by Filter", 0)
                    nodes += node.get("Plans", [])
                self.assertTrue(servers & {name for _, name in kinds},
                                kinds)
                self.assertNotIn("Seq Scan", [k for k, _ in kinds], kinds)
                self.assertEqual(removed, 0, "done rows were read and "
                                             f"filtered out: {kinds}")
        self.assertEqual(damper.ACTIVE, "drained_at IS NULL",
                         "the partial indexes' predicate is no longer what "
                         "every reader means by a waiting row")
        sql = strip_comments(next(
            (pathlib.Path(damper.__file__).resolve().parents[3]
             / "db/migrations").glob(MIGRATION + "_*.sql")).read_text())
        stmt = re.search(r"CREATE INDEX intake_overflow_waiting_claim_by_"
                         r"channel.*?;", sql, re.S)
        self.assertIsNotNone(stmt, sql)
        self.assertEqual(
            [v.strip().strip("'") for v in
             re.findall(r"ARRAY\[([^\]]+)\]", stmt.group(0))[0].split(",")],
            list(damper.PRIORITY_ORDER))
        for index in (claim, age):
            self.assertRegex(
                self._own("SELECT indexdef FROM pg_indexes WHERE schemaname ="
                          " 'spine' AND indexname = %s", index)[0][0],
                r"WHERE \(drained_at IS NULL\)$", index)



class QueuedContestTest(_Fixture):
    """A contest opens a PERMANENT appeal (0112), and every appeal in the
    window counts as landed against `member_web`'s cap, so it would hold
    the next test's window; its own class gets its own database."""

    def test_a_queued_contest_arrives_once_and_its_row_keeps_none_of_it(self):
        """A CONTEST through the report door ("this is wrong", ruling 252),
        queued by the flood, drained by the standing worker as
        `spine_app`. It opens once; the done row keeps only the door's
        word: none of her words, her contact, her where or her when (the
        checker's c2, driven here)."""
        tag = uuid.uuid4().hex[:10]
        words = f"The fictional {tag} card about my report is wrong."
        contact = f"hana.{tag}@example.edu"
        where = f"Fictional {tag} Hall room 2"
        self._sign_in()
        self._fill_the_window(tag)
        r = self.client.post("/api/reports", json={
            "reporter_ref": contact, "content_text": words,
            "appeal": {"where": where, "when": "2026-07-30 evening"}})
        self.assertEqual((r.status_code, r.json()["disposition"]),
                         (200, "queued"), r.text)
        [(oid,)] = self._own("SELECT overflow_id::text FROM "
                             "spine.intake_overflow WHERE payload->>"
                             "'content_text' = %s", words)
        self._roll_the_window()
        self.assertEqual(worker.drain_tick(self.app, tenant_id=T)["drained"],
                         1)
        opened = "SELECT count(*) FROM spine.appeals WHERE opened_by = %s"
        self.assertEqual(self._own(opened, contact)[0][0], 1)
        row = self._row(oid)
        self.assertIsNotNone(row["drained_at"])
        self.assertEqual(row["payload"], {"source_channel": "member_web"})
        self.assertIsNone(row["contested_report_id"])
        text = json.dumps(row)
        for hers in (tag, contact, "2026-07-30", "evening", "appeal"):
            self.assertNotIn(hers, text, "the done row still holds it")
        self.assertEqual(self._operator_queue()["backlog"]["waiting"], 0)
        worker.drain_tick(self.app, tenant_id=T)
        self.assertEqual(self._own(opened, contact)[0][0], 1,
                         "a done contest row was opened again")


if __name__ == "__main__":
    unittest.main()
