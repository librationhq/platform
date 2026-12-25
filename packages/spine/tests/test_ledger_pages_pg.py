"""What the ledger's paged reads mean to PostgreSQL (`test_ledger_pages.py`
holds the loop, without one). As `spine_app`, row security binding:

  * every way an idle connection comes in reads its pages under REPEATABLE
    READ, whatever the session's own default is;
  * an event sealed by another connection between two pages is in neither the
    count nor the breaks, and is there on the next read;
  * the paged answer is the one-statement answer, at every page size;
  * the as-recorded read, too: at any cutoff, and with one clock, which is not
    earlier than the snapshot and is the first page's;
  * a second row under one number, planted at a page's edge by someone who
    dropped the constraint, is still walked;
  * each page is an index scan that reads a page, prepared or not.

Fictional campus. The planted row lives in a transaction that is rolled
back."""
import json
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
import psycopg.sql  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine.console import ledger  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = "00000000-0000-4000-8000-0000000010b1"
EVENTS = 60
BIRTH = datetime(2026, 1, 1, tzinfo=timezone.utc)  # before every event


def _app(**kw):
    """An idle connection as the shipped role, its tenant set."""
    conn = psycopg.connect(
        make_conninfo(db_util.DSN, options="-c role=spine_app"),
        **{"autocommit": True, **kw})
    conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
    if not conn.autocommit:
        conn.commit()
    return conn


class _Watched:
    """A real connection whose cursors say what they run, and let another
    connection act just before a page is asked for."""

    def __init__(self, conn, before_page=None):
        self.conn, self.before_page = conn, before_page
        self.isolation = []
        self.info, self.transaction = conn.info, conn.transaction

    def cursor(self):
        outer, cur = self, self.conn.cursor()
        run = cur.execute

        class Cursor:
            description = property(lambda _: cur.description)
            fetchone, fetchall = cur.fetchone, cur.fetchall

            def __enter__(self):
                return self

            def __exit__(self, *exc):
                cur.close()

            def execute(self, sql, params=None):
                if "WITH TIES" in sql:
                    outer.isolation.append(
                        run("SHOW transaction_isolation").fetchone()[0])
                    if outer.before_page:
                        outer.before_page(len(outer.isolation))
                return run(sql, params)
        return Cursor()


class LedgerPagesPgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.su = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.su.close)
        cls.su.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
            "synthetic) VALUES (%s, 'ledger-pages', 'Ledger Pages College', "
            "true) ON CONFLICT DO NOTHING", (T1,))
        cls.su.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        cls.card, cls.other = (str(cls.su.execute(
            "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'active') "
            "RETURNING card_id", (T1,)).fetchone()[0]) for _ in range(2))
        for i in range(EVENTS):
            cls._stage(cls.card if i % 3 == 0 else cls.other, i)
        fold_staging(cls.su, tenant_id=T1)

    @classmethod
    def _stage(cls, card, i):
        cls.su.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) VALUES (%s, %s, 'claim.ratified', %s)",
            (T1, card, json.dumps({"note": f"fictional {i}", "_actor": {
                "type": "human", "ref": "ops-lead"}})))

    def _count(self):
        return self.su.execute(
            "SELECT count(*) FROM spine.events WHERE tenant_id = %s",
            (T1,)).fetchone()[0]

    def _said(self, conn, page, card=None):
        with mock.patch.object(ledger, "_PAGE", page):
            said = ledger.read_ledger(
                conn, tenant_id=T1, card_id=card or self.card).model_dump()
        del said["chain"]["at"]
        return said

    def _recorded(self, conn, page, cutoff, card=None):
        with mock.patch.object(ledger, "_PAGE", page):
            return ledger.read_ledger_as_recorded(
                conn, tenant_id=T1, card_id=card or self.card,
                recorded_before=cutoff)

    def test_the_fixture_is_a_whole_chain(self):
        self.assertGreaterEqual(self._count(), EVENTS)

    def test_the_answer_is_the_one_statement_answer_at_every_page_size(self):
        """The caller's-transaction branch still reads one statement: it is
        the judge here."""
        with _app() as conn:
            for card in (self.card, self.other):
                with conn.transaction():
                    conn.execute("SELECT 1")
                    whole = self._said(conn, 500, card)
                self.assertEqual(whole["chain"]["breaks"], 0)
                self.assertTrue(whole["entries"])
                n = whole["chain"]["entries"]
                for page in (1, 2, 7, n - 1, n, n + 1, 500):
                    with self.subTest(card=card, page=page):
                        self.assertEqual(self._said(conn, page, card), whole)
            with self.assertRaises(LookupError) as caught:
                self._said(conn, 7, str(uuid.uuid4()))
            self.assertEqual(caught.exception.args, ("card_not_found",))

    def test_as_recorded_too_at_every_cutoff(self):
        stamp = self.su.execute(
            "SELECT max(recorded_at) FROM spine.events WHERE tenant_id = %s "
            "AND card_id = %s", (T1, self.card)).fetchone()[0]
        with _app() as conn:
            for cutoff in (stamp - timedelta(days=1), stamp,
                           stamp - timedelta(microseconds=1),
                           stamp + timedelta(days=1)):
                with conn.transaction():
                    conn.execute("SELECT 1")
                    whole = self._recorded(conn, 500, cutoff)
                n = whole.chain_at_read.entries
                self.assertEqual(whole.chain_at_read.breaks, 0)
                for page in (1, 7, n, n + 1, 500):
                    with self.subTest(cutoff=cutoff, page=page):
                        said = self._recorded(conn, page, cutoff)
                        self.assertEqual(said.entries, whole.entries)
                        self.assertEqual(said.selection, whole.selection)
                        self.assertEqual(
                            (said.chain_at_read.entries,
                             said.chain_at_read.breaks), (n, 0))
                with self.assertRaises(LookupError) as caught:
                    self._recorded(conn, 7, cutoff, str(uuid.uuid4()))
                self.assertEqual(caught.exception.args, ("card_not_found",))

    def test_as_recorded_one_snapshot_and_the_first_pages_clock(self):
        before, clocks = self._count(), []

        def seal(page):
            clocks.append(self.su.execute(
                "SELECT clock_timestamp()").fetchone()[0])
            if page == 2:
                self._stage(self.card, "between two as-recorded pages")
                fold_staging(self.su, tenant_id=T1)
        with _app() as conn:
            watched = _Watched(conn, before_page=seal)
            far = self.su.execute(
                "SELECT now() + interval '1 day'").fetchone()[0]
            said = self._recorded(watched, 20, far)
            self.assertEqual(set(watched.isolation), {"repeatable read"})
            self.assertEqual((said.chain_at_read.entries,
                              said.chain_at_read.breaks), (before, 0))
            # after the first page was asked for, before the second was
            self.assertLessEqual(clocks[0], said.observed_at)
            self.assertLess(said.observed_at, clocks[1])
            self.assertEqual(said.chain_at_read.at, said.observed_at)
            self.assertEqual(
                len(self._recorded(conn, 20, far).entries),
                len(said.entries) + 1)

    def test_every_way_in_is_repeatable_read(self):
        committed = psycopg.IsolationLevel.READ_COMMITTED
        for autocommit in (True, False):
            for level in (None, committed,
                          psycopg.IsolationLevel.SERIALIZABLE):
                for default in ("read committed", "serializable"):
                    with self.subTest(autocommit=autocommit, level=level,
                                      default=default), \
                            _app(autocommit=autocommit) as conn:
                        conn.execute("SELECT set_config("
                                     "'default_transaction_isolation', %s, "
                                     "false)", (default,))
                        conn.commit()  # idle again, the default kept
                        conn.isolation_level = level
                        for read in (self._said, self._recorded):
                            watched = _Watched(conn)
                            read(watched, 20, *(
                                (BIRTH,) if read == self._recorded else ()))
                            self.assertGreater(len(watched.isolation), 2)
                            self.assertEqual(set(watched.isolation),
                                             {"repeatable read"})

    def test_an_event_sealed_between_two_pages_waits_for_the_next_read(self):
        before = self._count()

        def seal(page):
            if page == 2:
                self._stage(self.card, "between two pages")
                fold_staging(self.su, tenant_id=T1)
        with _app() as conn:
            said = self._said(_Watched(conn, before_page=seal), 20)
            self.assertEqual(self._count(), before + 1)
            self.assertEqual(
                (said["chain"]["entries"], said["chain"]["breaks"]),
                (before, 0))
            after = self._said(conn, 20)
        self.assertEqual((after["chain"]["entries"],
                          after["chain"]["breaks"]), (before + 1, 0))
        self.assertEqual(len(after["entries"]), len(said["entries"]) + 1)

    def test_a_second_row_under_one_number_at_a_pages_edge_is_walked(self):
        """The paged statement itself, inside the forger's own transaction:
        rolled back, so nobody else ever sees the dropped constraint."""
        before = self._count()
        with self.su.transaction(), self.su.cursor() as cur:
            name = cur.execute(
                "SELECT conname FROM pg_constraint WHERE conrelid = "
                "'spine.events'::regclass AND contype = 'u' AND "
                "pg_get_constraintdef(oid) = 'UNIQUE (tenant_id, seq)'"
            ).fetchone()[0]
            cur.execute(psycopg.sql.SQL(
                "ALTER TABLE spine.events DROP CONSTRAINT {} CASCADE").format(
                    psycopg.sql.Identifier(name)))
            cur.execute(
                "INSERT INTO spine.events (tenant_id, seq, card_id, literal, "
                "actor_type, actor_ref, payload, canonical_bytes, prev_hash, "
                "row_hash) VALUES (%s, 20, %s, 'claim.ratified', 'human', "
                "'forged', '{}', %s, %s, %s)",
                (T1, self.card, b"forged", b"\x00" * 32, b"\x11" * 32))
            with mock.patch.object(ledger, "_PAGE", 20):
                walked, breaks = ledger._walk(ledger._event_pages(cur, T1))
            self.assertEqual(walked, before + 1)
            self.assertTrue(any(b.startswith("seq 20:") for b in breaks))
            raise psycopg.Rollback
        self.assertEqual(self._count(), before)

    def test_a_page_reads_a_page(self):
        """On a campus large enough for the planner to have a choice, with
        its statistics fresh: an index scan, no sort, and no more rows than
        the page and the one after it."""
        big = "00000000-0000-4000-8000-0000000010b2"
        self.su.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
            "synthetic) VALUES (%s, 'ledger-pages-big', 'Ledger Pages Large "
            "College', true) ON CONFLICT DO NOTHING", (big,))
        self.su.execute(
            "INSERT INTO spine.events (tenant_id, seq, literal, actor_type, "
            "actor_ref, payload, canonical_bytes, prev_hash, row_hash) "
            "SELECT %s, n, 'access.member_view', 'system_job', 'fictional', "
            "jsonb_build_object('note', repeat('x', 300)), "
            "convert_to(repeat('y', 400), 'UTF8'), decode(repeat('00', 32), "
            "'hex'), decode(repeat('11', 32), 'hex') "
            "FROM generate_series(1, 20000) n", (big,))
        self.su.execute("ANALYZE spine.events")
        sql = "EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) " + ledger._EVENTS
        with _app() as conn:
            conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (big,))
            for mode in ("force_custom_plan", "force_generic_plan"):
                conn.execute("SELECT set_config('plan_cache_mode', %s, "
                             "false)", (mode,))
                for start in (-2**63, 10_000, 19_501):
                    with self.subTest(mode=mode, start=start):
                        plan = conn.execute(sql, {
                            "t": big, "start": start, "page": 500},
                            prepare=True).fetchone()[0][0]["Plan"]
                        nodes, todo = [], [plan]
                        while todo:
                            node = todo.pop()
                            nodes.append(node)
                            todo += node.get("Plans", [])
                        scan = nodes[-1]
                        self.assertEqual(
                            [n["Node Type"] for n in nodes],
                            ["Limit", "Index Scan"], plan)
                        self.assertIn("seq", scan["Index Cond"])
                        self.assertLessEqual(scan["Actual Rows"], 501)


if __name__ == "__main__":
    unittest.main()
