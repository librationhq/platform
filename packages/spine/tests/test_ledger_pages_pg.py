"""What the ledger's paged reads mean to PostgreSQL (`test_ledger_pages.py`
holds the loop, without one). As `spine_app`, row security binding:

  * every way an idle connection comes in reads its pages under REPEATABLE
    READ, whatever the session's own default is;
  * an event sealed by another connection between two pages is in neither the
    count nor the breaks, and is there on the next read;
  * the paged answer is the one-statement answer, at every page size;
  * the as-recorded read, too: at any cutoff, and with one clock, the first
    page's;
  * a second row under one number, planted at a page's edge by someone who
    dropped the constraint, is still walked, and so is a row with no number;
  * each page is an index scan that reads a page, prepared or not;
  * a card withheld from its reader, another campus's and one that does not
    exist are refused after the same statements, none of which reads an event.

Fictional campuses. The planted rows live in transactions that are rolled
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
T2 = "00000000-0000-4000-8000-0000000010b3"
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
        self.isolation, self.asked, self.clocks = [], [], []
        self.info, self.transaction = conn.info, conn.transaction

    def cursor(self):
        outer, cur = self, self.conn.cursor()
        run = cur.execute

        class Cursor:
            description = property(lambda _: cur.description)
            fetchone = cur.fetchone

            def __enter__(self):
                return self

            def __exit__(self, *exc):
                cur.close()

            def execute(self, sql, params=None):
                outer.asked.append(" ".join(sql.split()))
                if "WITH TIES" in sql:
                    outer.isolation.append(
                        run("SHOW transaction_isolation").fetchone()[0])
                    if outer.before_page:
                        outer.before_page(len(outer.isolation))
                return run(sql, params)

            def fetchall(self):
                rows = cur.fetchall()
                if rows and cur.description[0].name == "observed_at":
                    outer.clocks.append(rows[0][0])
                return rows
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
        before = self._count()

        def seal(page):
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
            # What the pages themselves served is compared, never another
            # reading of the server's clock: its host may set that back.
            first, *later = watched.clocks
            self.assertGreater(len(later), 1)
            self.assertEqual(said.observed_at, first)
            self.assertNotIn(first, later)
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

    def test_a_row_without_a_number_is_walked(self):
        """The same forger, without NOT NULL: a chain that goes on past its
        last number, linked and hashed as it should be."""
        before = self._count()
        with self.su.transaction(), self.su.cursor() as cur:
            last = cur.execute(
                "SELECT row_hash FROM spine.events WHERE tenant_id = %s "
                "ORDER BY seq DESC LIMIT 1", (T1,)).fetchone()[0]
            cur.execute("ALTER TABLE spine.events ALTER COLUMN seq "
                        "DROP NOT NULL")
            cur.execute(
                "INSERT INTO spine.events (tenant_id, seq, card_id, literal, "
                "actor_type, actor_ref, payload, canonical_bytes, prev_hash, "
                "row_hash) VALUES (%s, NULL, %s, 'claim.ratified', 'human', "
                "'forged', '{}', %s, %s, sha256(%s))",
                (T1, self.card, b"forged", last, bytes(last) + b"forged"))
            for page in (20, before, 500):
                with mock.patch.object(ledger, "_PAGE", page):
                    walked, breaks = ledger._walk(ledger._event_pages(cur, T1))
                with self.subTest(page=page):
                    self.assertEqual(walked, before + 1)
                    self.assertEqual(len(breaks), 1, breaks)
                    self.assertTrue(breaks[0].startswith("seq None:"))
            raise psycopg.Rollback
        self.assertEqual(self._count(), before)

    def test_a_refusal_does_not_say_which(self):
        """Refused alike in words, and after the same work. The statements are
        compared, not the time."""
        self.su.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
            "synthetic) VALUES (%s, 'ledger-pages-other', 'Ledger Pages Other "
            "College', true) ON CONFLICT DO NOTHING", (T2,))
        reader = str(self.su.execute(
            "INSERT INTO spine.operators (tenant_id, handle, display_name, "
            "password_hash) VALUES (%s, 'dean-rivera', 'Dean Rivera', "
            "crypt('fictional', gen_salt('bf'))) RETURNING operator_id",
            (T1,)).fetchone()[0])
        cards = {}
        for tenant in (T1, T2):
            self.su.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (tenant,))
            cards[tenant] = str(self.su.execute(
                "INSERT INTO spine.cards (tenant_id, base, implicated_refs) "
                "VALUES (%s, 'triaged', %s) RETURNING card_id",
                (tenant, ["dean-rivera"])).fetchone()[0])
            self.su.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, "
                "source_channel, reporter_ref, verification_tier, "
                "shield_level, content_text, provenance, intake_priority) "
                "VALUES (%s, %s, 'member_web', 'reporter@example.edu', "
                "'unverified', 'elevated', 'Fictional report', '{}', "
                "'normal')", (tenant, cards[tenant]))
        self.su.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        self._stage(cards[T1], "on a withheld card")
        fold_staging(self.su, tenant_id=T1)
        reads = (
            lambda conn, card, **who: ledger.read_ledger(
                conn, tenant_id=T1, card_id=card, **who),
            lambda conn, card, **who: ledger.read_ledger_as_recorded(
                conn, tenant_id=T1, card_id=card, recorded_before=BIRTH,
                **who))
        with _app() as conn:
            for i, read in enumerate(reads):
                for who in ({"reader_seat": "dean-rivera",
                             "operator_id": reader},
                            {"operator_id": reader}):
                    asked = []
                    for card in (cards[T1], cards[T2], str(uuid.uuid4())):
                        watched = _Watched(conn)
                        with self.assertRaises(LookupError) as caught:
                            read(watched, card, **who)
                        self.assertEqual(caught.exception.args,
                                         ("card_not_found",))
                        asked.append(watched.asked)
                    with self.subTest(read=i, who=sorted(who)):
                        self.assertEqual(asked[1:], asked[:1] * 2)
                        self.assertFalse(
                            [q for q in asked[0] if "spine.events" in q])
                # it is there, and anybody else may read it
                read(conn, cards[T1], reader_seat="ops-lead")

    def test_a_page_reads_a_page(self):
        """On a campus large enough for the planner to have a choice, with
        its statistics fresh: an index scan, no sort, and no more rows than
        the page and the one after it, none of them read and thrown away.
        The same with the plan a statement keeps once it is prepared."""
        big = "00000000-0000-4000-8000-0000000010b2"
        self.su.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
            "synthetic) VALUES (%s, 'ledger-pages-big', 'Ledger Pages Large "
            "College', true) ON CONFLICT DO NOTHING", (big,))
        self.su.execute(
            "INSERT INTO spine.events (tenant_id, seq, card_id, literal, "
            "actor_type, actor_ref, payload, canonical_bytes, prev_hash, "
            "row_hash) "
            "SELECT %s, n, %s, 'claim.ratified', 'system_job', 'fictional', "
            "jsonb_build_object('note', repeat('x', 300)), "
            "convert_to(repeat('y', 400), 'UTF8'), decode(repeat('00', 32), "
            "'hex'), decode(repeat('11', 32), 'hex') "
            "FROM generate_series(1, 20000) n", (big, self.other))
        self.su.execute("ANALYZE spine.events")
        page = ledger._EVENTS % {"t": "$1", "start": "$2", "page": "$3"}
        rest = ledger._UNNUMBERED_EVENTS % {"t": "$1"}
        with _app() as conn:
            conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (big,))
            conn.execute(f"PREPARE page (uuid, bigint, bigint) AS {page}")
            conn.execute(f"PREPARE rest (uuid) AS {rest}")

            def plan(run):
                """The nodes of its plan, from the top."""
                nodes = [conn.execute(
                    "EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) EXECUTE " + run
                ).fetchone()[0][0]["Plan"]]
                while "Plans" in nodes[-1]:
                    nodes += nodes[-1]["Plans"]
                return nodes
            for mode in ("custom", "generic"):
                conn.execute(f"SET plan_cache_mode = force_{mode}_plan")
                for start in (-2**63, 10_000, 19_501):
                    with self.subTest(mode=mode, start=start):
                        nodes = plan(f"page ('{big}', '{start}', 500)")
                        # a "Result" is row security's check, made once
                        self.assertEqual(
                            [n["Node Type"] for n in nodes
                             if n["Node Type"] != "Result"],
                            ["Limit", "Index Scan"], nodes[0])
                        scan = nodes[-1]
                        self.assertIn("seq >= $2" if mode == "generic"
                                      else "seq >= ", scan["Index Cond"])
                        self.assertLessEqual(scan["Actual Rows"], 501)
                        self.assertEqual(
                            scan.get("Rows Removed by Filter", 0), 0, scan)
                with self.subTest(mode=mode, start="no number"):
                    top = plan(f"rest ('{big}')")[0]
                    self.assertEqual(top["Actual Rows"], 0)
                    self.assertLessEqual(top["Shared Hit Blocks"]
                                         + top["Shared Read Blocks"], 10)


if __name__ == "__main__":
    unittest.main()
