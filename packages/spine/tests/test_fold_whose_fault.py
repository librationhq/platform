"""THE FOLD ASKS WHOSE FAULT IT IS before it calls a staged event poison.

An event the fold files in `staging_quarantine` never enters the sealed
chain. That is right for a malformed event and wrong for a healthy one that
met a time-out, a lock or a release whose schema does not fit.

HOW THE CHANGE CAN FAIL, each held here on a real server as `spine_app`:
  F1  a healthy event is filed as poison because the database refused it.
  F2  what folded before the refusal is lost, or what waits seals out of
      order, twice, or never.
  F3  a malformed event stops the chain instead of being filed.
  F4  a release broken for ONE kind of event holds the chain for good.
  F5  a release broken for ALL events costs events one by one, or costs
      those that were passed over before it was cured.
  F6  a stop ends the beat, or is told to nobody.
  F7  a kill, a dead connection or a second worker loses or doubles an event.
  F8  the cost of a fold follows the chain's age.

The refusals are the server's own: a lock another session holds, a column
that is not there, and a trigger on this class's own database that raises
the SQLSTATE a session asks for. Every event is fictional.
"""
import contextlib
import hashlib
import json
import threading
import time
import unittest
import uuid
from unittest import mock

import psycopg

from packages.spine import worker
from packages.spine.store import fold
from packages.spine.tests import db_util

BOUND = 60
PASSING = ("57014", "55P03", "40P01", "40001", "53100", "53200", "58030",
           "25006")
BROKEN_RELEASE = ("42703", "42P01", "42883", "42501", "3F000", "0A000",
                  "26000", "55000", "2F005", "XX000", "XX002")
THE_EVENTS_OWN = ("22P02", "23505", "23514", "P0001", "54000", "54001")

#: Raises, for the event a session names in `test.refuse`, the SQLSTATE it
#: names there; `kill` ends that session where it stands.
_TRIGGER = """
CREATE FUNCTION public.refuse_on_request() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER AS $$
DECLARE code text := NULLIF(current_setting('test.refuse', true), '')::jsonb
                     ->> (NEW.payload->>'mark');
BEGIN
    IF code = 'kill' THEN
        PERFORM pg_terminate_backend(pg_backend_pid());
        PERFORM pg_sleep(30);
    ELSIF code IS NOT NULL THEN
        RAISE EXCEPTION USING ERRCODE = code, MESSAGE = 'a fictional refusal';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER refuse_on_request BEFORE INSERT ON spine.events
    FOR EACH ROW EXECUTE FUNCTION public.refuse_on_request();
"""


class _Counting(psycopg.Cursor):
    """Counts the statements of its connection, refused ones too, shows each
    to the connection's `before`, and hands that session to its `kill` right
    after the one named by `kill_after`."""

    def execute(self, query, params=None, **kw):
        pid = self.connection.info.backend_pid
        vars(self.connection).get("before", str)(query)
        try:
            return super().execute(query, params, **kw)
        finally:
            seen = vars(self.connection).setdefault("seen", [])
            seen.append(query)
            if len(seen) == vars(self.connection).get("kill_after"):
                self.connection.kill(pid)


class FoldWhoseFault(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            conn.execute(_TRIGGER)

    @classmethod
    def tearDownClass(cls):
        db_util.stop_db()

    def setUp(self):
        self.admin = self.enterContext(
            psycopg.connect(db_util.DSN, autocommit=True))
        self.conn = self._new_campus()

    # ── the campus ───────────────────────────────────────────────────────
    def _new_campus(self, **connect):
        self.campus = str(uuid.uuid4())
        self.admin.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
            "synthetic) VALUES (%s, %s, 'Fictional Fold Campus', true)",
            (self.campus, f"fold-{self.campus[:8]}"))
        return self._worker(**connect)

    def _worker(self, **connect):
        """A worker's own session, as the deployed role."""
        conn = psycopg.connect(db_util.DSN, autocommit=True, **connect)
        self.addCleanup(conn.close)
        conn.execute("SET ROLE spine_app")
        conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                     (self.campus,))
        return conn

    def _stage(self, *marks, literal="notice.drafted"):
        for mark in marks:  # one transaction each, so in this order
            self.admin.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, gen_random_uuid(), %s, %s)",
                (self.campus, literal, json.dumps({"mark": mark})))

    @staticmethod
    def _refuse(conn, **codes):
        conn.execute("SELECT set_config('test.refuse', %s, false)",
                     (json.dumps(codes),))

    @staticmethod
    def _seal(conn, campus):
        """The chain organ: (sealed, quarantined, what it says)."""
        try:
            report, said = worker._seal(conn, tenant_id=campus, sign=None), None
        except worker._Partial as exc:
            report, said = exc.report, str(exc)
        return report["sealed"], report["quarantined"], said

    def _fold(self):
        return self._seal(self.conn, self.campus)

    def _sealed(self):
        """The marks in the chain, in order, with every link recomputed."""
        prev, marks = b"", []
        for n, (seq, mark, prev_hash, row_hash, canonical) in enumerate(
                self.admin.execute(
                    "SELECT seq, payload->>'mark', prev_hash, row_hash, "
                    "canonical_bytes FROM spine.events WHERE tenant_id = %s "
                    "ORDER BY seq", (self.campus,)).fetchall(), 1):
            self.assertEqual((seq, prev_hash or b""), (n, prev))
            prev = hashlib.sha256(prev + canonical).digest()
            self.assertEqual(row_hash, prev)
            marks.append(mark)
        head = self.admin.execute(
            "SELECT head_seq, head_hash FROM spine.chain_state "
            "WHERE tenant_id = %s", (self.campus,)).fetchone()
        self.assertIn(head, [(len(marks), prev or None), None])
        return marks

    def _filed(self):
        return [m for (m,) in self.admin.execute(
            "SELECT staging_row->'payload'->>'mark' FROM "
            "spine.staging_quarantine WHERE tenant_id = %s "
            "ORDER BY 1", (self.campus,)).fetchall()]

    def _waiting(self):
        return [m for (m,) in self.admin.execute(
            "SELECT payload->>'mark' FROM spine.event_staging WHERE "
            "tenant_id = %s AND NOT folded ORDER BY staging_seq",
            (self.campus,)).fetchall()]

    # ── F1, F2 · the database refused, and nothing is lost ───────────────
    def test_a_lock_another_session_holds_costs_no_event(self):
        """Nothing planted: the third event's vocabulary row is locked, and
        this connection gives up a lock wait after 200 ms."""
        self.conn = self._new_campus(options="-c lock_timeout=200ms")
        self._stage("e1", "e2")
        self._stage("e3", literal="notice.addition_dispatched")
        self._stage("e4", "e5")
        with psycopg.connect(db_util.DSN) as holder:
            holder.execute("SELECT 1 FROM spine.event_literals WHERE literal "
                           "= 'notice.addition_dispatched' FOR UPDATE")
            sealed, filed, said = self._fold()
        self.assertEqual((sealed, filed), (2, 0), said)
        self.assertIn("LockNotAvailable", said)
        self.assertEqual(self._waiting(), ["e3", "e4", "e5"])
        self.assertEqual(self._fold(), (3, 0, None))
        self.assertEqual(self._sealed(), ["e1", "e2", "e3", "e4", "e5"])
        self.assertEqual(self._filed(), [])

    def test_no_refusal_of_the_database_s_own_files_a_healthy_event(self):
        for code in PASSING + BROKEN_RELEASE:
            with self.subTest(code=code):
                self.conn = self._new_campus()
                self._stage("e1", "e2", "e3", "e4", "e5")
                self._refuse(self.conn, e3=code)
                sealed, filed, said = self._fold()
                self.assertEqual((sealed, filed), (2, 0), said)
                self.assertEqual(self._waiting(), ["e3", "e4", "e5"])
                self.assertEqual(self._sealed(), ["e1", "e2"])
                staging_id = self.admin.execute(
                    "SELECT staging_id::text FROM spine.event_staging WHERE "
                    "tenant_id = %s AND payload->>'mark' = 'e3'",
                    (self.campus,)).fetchone()[0]
                self.assertIn(staging_id, said)  # F6: the log names it
                self.assertIn(psycopg.errors.lookup(code).__name__, said)
                self._refuse(self.conn)
                self.assertEqual(self._fold(), (3, 0, None))
                self.assertEqual(self._sealed(),
                                 ["e1", "e2", "e3", "e4", "e5"])

    def test_a_passing_refusal_never_counts_against_the_event(self):
        self._ten_minutes_later()
        self._stage("e1", "e2")
        self._refuse(self.conn, e1="57014")
        for _ in range(5):
            self.assertEqual(self._fold()[:2], (0, 0))
        self._refuse(self.conn, e1="42883")
        for _ in range(2):  # the first two of a broken release
            self.assertEqual(self._fold()[:2], (0, 0))
        self._refuse(self.conn)
        self.assertEqual(self._fold(), (2, 0, None))
        self.assertEqual((self._sealed(), self._filed()), (["e1", "e2"], []))

    # ── F3 · a malformed event is filed as before ────────────────────────
    def test_an_event_s_own_fault_is_filed_at_once_and_the_chain_goes_on(self):
        for code in THE_EVENTS_OWN:
            with self.subTest(code=code):
                self.conn = self._new_campus()
                self._stage("e1", "e2", "e3")
                self._refuse(self.conn, e2=code)
                self.assertEqual(self._fold(), (2, 1, None))
                self.assertEqual((self._sealed(), self._filed()),
                                 (["e1", "e3"], ["e2"]))

    def test_a_value_of_the_wrong_type_is_the_event_s_own_fault(self):
        """Compared with a text column in SQL, each of these reads "no such
        operator", which is what a release says whose schema does not fit."""
        links = {
            "verification.class_selected": (
                "_leaf_source_staging_id", "leaf", "issue_class_run"),
            "verification.confirmed": (
                "_class_selection_staging_id", "class", "leaf")}
        person = {"type": "human", "ref": "fictional-dean"}
        staged = 0
        for literal, names in links.items():
            whole = {n: str(uuid.uuid4()) for n in names}
            for name in names:
                for wrong in (5, 0.5, True, ["x"], {"x": 1}):
                    self.admin.execute(
                        "INSERT INTO spine.event_staging (tenant_id, card_id, "
                        "literal, payload) VALUES (%s, gen_random_uuid(), %s, "
                        "%s)", (self.campus, literal,
                                json.dumps({**whole, name: wrong,
                                            "_actor": person})))
                    staged += 1
        self._stage("e1")
        self.assertEqual(self._fold(), (1, staged, None))
        self.assertEqual(self._sealed(), ["e1"])
        # for its type, and not for something else it lacks
        self.assertEqual(self.admin.execute(
            "SELECT DISTINCT reason FROM spine.staging_quarantine "
            "WHERE tenant_id = %s", (self.campus,)).fetchall(),
            [("unfoldable staging row: TypeError",)])

    # ── F4, F5 · a broken release ────────────────────────────────────────
    def _ten_minutes_later(self):
        """The fold's own clock has run; its count of folds has not."""
        self.enterContext(mock.patch.object(fold, "_GIVE_UP_AFTER_S", 0,
                                            create=True))

    def test_a_release_broken_for_ten_minutes_costs_no_event(self):
        self._stage("e1", "e2", "e3")
        self._refuse(self.conn, e2="42501")
        self.assertEqual(self._fold()[:2], (1, 0))
        for _ in range(10):  # one pass may fold more than once
            self.assertEqual(self._fold()[:2], (0, 0))
        self._refuse(self.conn)
        self.assertEqual(self._fold(), (2, 0, None))
        self.assertEqual((self._sealed(), self._filed()),
                         (["e1", "e2", "e3"], []))

    def test_a_release_broken_for_one_kind_does_not_hold_the_chain_for_good(
            self):
        self._ten_minutes_later()
        self._stage("e1", "e2", "e3", "e4", "e5")
        self._refuse(self.conn, e2="42883", e4="42883")
        self.assertEqual(self._fold()[:2], (1, 0))
        self.assertEqual(self._fold()[:2], (0, 0))
        self.assertEqual(self._fold(), (2, 2, None))
        self.assertEqual((self._sealed(), self._filed(), self._waiting()),
                         (["e1", "e3", "e5"], ["e2", "e4"], []))
        # the next one of that kind is counted from the start
        self._stage("e2", "e6")
        self.assertEqual(self._fold()[:2], (0, 0))

    def test_a_release_broken_for_every_event_costs_none(self):
        """The worker of the new release runs before its migration has."""
        self._ten_minutes_later()
        self._stage("e1", "e2", "e3")
        self.admin.execute("ALTER TABLE spine.events "
                           "RENAME COLUMN actor_ref TO actor_name")
        try:
            for _ in range(5):
                sealed, filed, said = self._fold()
                self.assertEqual((sealed, filed), (0, 0), said)
                self.assertIn("UndefinedColumn", said)
        finally:
            self.admin.execute("ALTER TABLE spine.events "
                               "RENAME COLUMN actor_name TO actor_ref")
        self.assertEqual(self._fold(), (3, 0, None))
        self.assertEqual((self._sealed(), self._filed()),
                         (["e1", "e2", "e3"], []))

    def test_a_release_cured_during_the_look_files_only_the_malformed(self):
        """The worker's role may not write the chain; it is given the right
        back while the fold looks past e1. The healthy events that were
        passed over seal in their own places."""
        self._ten_minutes_later()
        self.conn = self._new_campus(cursor_factory=_Counting)
        self._stage("e1", "e2", "e3", "e4", "e5", "e6")
        self._refuse(self.conn, e2="23514")
        self.addCleanup(self.admin.execute,
                        "GRANT INSERT ON spine.events TO spine_app")
        self.admin.execute("REVOKE INSERT ON spine.events FROM spine_app")
        for _ in range(2):
            self.assertEqual(self._fold()[:2], (0, 0))
        tries = []

        def cured_at_the_fourth(query):
            if query.startswith("INSERT INTO spine.events"):
                tries.append(query)
                if len(tries) == 4:
                    self.admin.execute(
                        "GRANT INSERT ON spine.events TO spine_app")

        self.conn.before = cured_at_the_fourth
        self.assertEqual(self._fold(), (5, 1, None))
        self.assertEqual((self._sealed(), self._filed()),
                         (["e1", "e3", "e4", "e5", "e6"], ["e2"]))

    def test_an_event_that_needs_a_passed_over_one_is_not_filed_alone(self):
        """e2 fails by itself only because e1 has not sealed."""
        self._ten_minutes_later()
        self._stage("e1", "e2")
        self._refuse(self.conn, e1="42883", e2="23514")
        for _ in range(5):
            self.assertEqual(self._fold()[:2], (0, 0))
        self._refuse(self.conn)
        self.assertEqual(self._fold(), (2, 0, None))
        self.assertEqual((self._sealed(), self._filed()), (["e1", "e2"], []))

    def test_a_time_out_behind_a_passed_over_event_files_neither(self):
        self._ten_minutes_later()
        self._stage("e1", "e2", "e3")
        self._refuse(self.conn, e1="42883", e2="57014")
        for _ in range(4):
            self.assertEqual(self._fold()[:2], (0, 0))
        self.assertEqual(self._waiting(), ["e1", "e2", "e3"])

    # ── F6 · through the worker's own beat ───────────────────────────────
    def test_a_beat_says_that_the_fold_stopped_and_goes_on(self):
        """XX000 is the class the beat ends on elsewhere: at one event, on
        every pass, that would keep every later organ from running."""
        self._stage("e1", "e2", "e3")
        self._refuse(self.conn, e2="XX000")
        out = worker.beat(self.conn, tenant_id=self.campus,
                          claimant="fictional-fold-worker")
        self.assertEqual((out["chain"]["sealed"], out["chain"]["quarantined"]),
                         (1, 0), out)
        self.assertIn("InternalError_", out["errors"]["chain"])
        self.assertIsNotNone(self.admin.execute(
            "SELECT last_beat_at FROM spine.tenants WHERE tenant_id = %s",
            (self.campus,)).fetchone()[0], "the beat did not end")
        self._refuse(self.conn)
        out = worker.beat(self.conn, tenant_id=self.campus,
                          claimant="fictional-fold-worker")
        self.assertNotIn("chain", out["errors"])
        self.assertEqual((self._sealed(), self._filed()),
                         (["e1", "e2", "e3"], []))

    # ── F7 · a dead connection, a kill, a second worker ──────────────────
    def test_a_connection_that_dies_at_an_event_undoes_the_whole_fold(self):
        self._stage("e1", "e2", "e3")
        self._refuse(self.conn, e2="kill")
        with self.assertRaises(psycopg.OperationalError):
            self._fold()
        self.assertEqual((self._sealed(), self._filed(), self._waiting()),
                         ([], [], ["e1", "e2", "e3"]))
        self.conn = self._worker()
        self.assertEqual(self._fold(), (3, 0, None))
        self.assertEqual(self._sealed(), ["e1", "e2", "e3"])

    def _kill(self, pid):
        self.admin.execute("SELECT pg_terminate_backend(%s, 10000)", (pid,))

    def test_a_kill_after_any_statement_loses_and_doubles_nothing(self):
        """Killed after each statement in turn, in a fold that stops at e2
        and in one that files e2. Either all of a fold stands or none."""
        for code, whole in (("57014", (["e1"], [], ["e2", "e3"])),
                            ("23514", (["e1", "e3"], ["e2"], []))):
            nth, killed = 0, True
            while killed:
                nth += 1
                self.conn = self._new_campus(cursor_factory=_Counting)
                self._stage("e1", "e2", "e3")
                self._refuse(self.conn, e2=code)
                self.conn.seen, self.conn.kill_after = [], nth
                self.conn.kill = self._kill
                with self.subTest(code=code, after=self.conn.seen):
                    try:
                        self._fold()
                        killed = False
                        self.assertEqual((self._sealed(), self._filed(),
                                          self._waiting()), whole)
                    except psycopg.Error:
                        self.assertTrue(self.conn.closed)
                        self.assertEqual((self._sealed(), self._filed(),
                                          self._waiting()),
                                         ([], [], ["e1", "e2", "e3"]))
                    self.conn = self._worker()
                    self._fold()
                    self.assertEqual(self._waiting(), [])
                    self.assertEqual(
                        sorted(self._sealed() + self._filed()),
                        ["e1", "e2", "e3"])
            self.assertGreater(nth, 9, "the kills did not cover the fold")

    def test_a_second_worker_goes_on_where_the_first_one_stopped(self):
        self._stage("e1", "e2", "e3", "e4")
        self._refuse(self.conn, e3="57014")
        other = self._worker()
        with contextlib.ExitStack() as held:
            holder = held.enter_context(psycopg.connect(db_util.DSN))
            # the first fold of a campus makes its chain row: hold the campus
            # row until both workers stand at it
            holder.execute("SELECT 1 FROM spine.tenants WHERE tenant_id = %s "
                           "FOR UPDATE", (self.campus,))
            got = {}
            threads = [threading.Thread(target=lambda n=n, c=c: got.update(
                {n: self._seal(c, self.campus)}))
                for n, c in (("first", self.conn), ("second", other))]
            for thread, conn in zip(threads, (self.conn, other)):
                thread.start()
                self._until_blocked(conn.info.backend_pid)
        for thread in threads:
            thread.join(BOUND)
            self.assertFalse(thread.is_alive())
        self.assertEqual(sum(r[0] for r in got.values()), 4, got)
        self.assertEqual((self._sealed(), self._filed(), self._waiting()),
                         (["e1", "e2", "e3", "e4"], [], []))

    def _until_blocked(self, pid):
        end = time.monotonic() + BOUND
        while time.monotonic() < end:
            if self.admin.execute(
                    "SELECT wait_event_type = 'Lock' FROM pg_stat_activity "
                    "WHERE pid = %s", (pid,)).fetchone()[0]:
                return
            time.sleep(0.02)
        self.fail(f"session {pid} never waited for the lock")

    # ── F8 · the cost does not follow the chain's age ────────────────────
    def _visited(self):
        return int(self.conn.execute(
            "SELECT sum(seq_tup_read + coalesce(idx_tup_fetch, 0)) FROM "
            "pg_stat_xact_all_tables WHERE schemaname = 'spine'").fetchone()[0])

    def test_a_fold_costs_the_same_on_ten_and_on_a_thousand_events(self):
        cost = {}
        for before in (10, 1000):
            self.conn = self._new_campus(cursor_factory=_Counting)
            self.admin.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) SELECT %s, gen_random_uuid(), "
                "'notice.drafted', jsonb_build_object('mark', 'old') "
                "FROM generate_series(1, %s)", (self.campus, before))
            self.assertEqual(self._fold(), (before, 0, None))
            self.admin.execute("ANALYZE spine.events, spine.event_staging")
            self._stage("e1", "e2", "e3", "e4", "e5")
            for name, codes, want in (
                    ("a fold that stops", {"e3": "57014"}, (2, 0)),
                    ("a fold that ends", {}, (3, 0))):
                self._refuse(self.conn, **codes)
                with self.conn.transaction():
                    start = self._visited()
                    self.conn.seen = []
                    self.assertEqual(self._fold()[:2], want)
                    statements = len(self.conn.seen)
                    cost[name, before] = statements, self._visited() - start
        print(f"fold cost, (statements, rows visited): {cost}")
        for name in ("a fold that stops", "a fold that ends"):
            small, large = cost[name, 10], cost[name, 1000]
            self.assertEqual(small[0], large[0], cost)
            self.assertLessEqual(large[1] - small[1], 10, cost)


if __name__ == "__main__":
    unittest.main()
