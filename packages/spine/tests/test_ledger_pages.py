"""Opening one card's ledger holds a page of the campus's chain at a time, not
the chain, and says exactly what it said when it held all of it.

`read_ledger` and `read_ledger_as_recorded` fetched every event of the campus
into the process before they walked them, once per reader; the process that
serves the console has half a gigabyte. Now they read the rows `ledger._PAGE`
at a time inside the one snapshot they already had, walk each as it passes
and keep this card's lines. The ways that can fail, each with its witness:

  * the chain is still held (a COUNT of rows alive at once, never a clock and
    never the size of the process);
  * a row is lost, repeated or left out at a page's edge, or the row before
    is forgotten there: every row next to an edge damaged in turn, on chains
    of every length around it;
  * the pages do not see one snapshot;
  * a page that does not move forward is read for ever;
  * a connection that breaks between two pages leaves half an answer;
  * the as-recorded cutoff decides more than which lines are shown: whether
    the card is there, how far the chain is walked, which clock is served;
  * a card withheld from its reader is refused by other work than a card that
    does not exist, so that the time of the refusal says which it was.

No database: `_Conn` serves rows the way PostgreSQL would and answers the
paged statement only in the exact words pinned here. What the words mean to
PostgreSQL is `test_ledger_pages_pg.py`'s."""
import contextlib
import pathlib
import sys
import types
import unittest
import uuid
import weakref
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.console import ledger  # noqa: E402
from packages.spine.tests import (  # noqa: E402
    test_console_ledger_2353_w6_3 as elevated)
from packages.spine.tests.test_ledger_walk_work import (  # noqa: E402
    CANONICAL, CARD, GENESIS, HASH, PREV, TENANT, _row)

OTHER = uuid.UUID("00000000-0000-4000-8000-0000000010c2")
UNKNOWN = uuid.UUID("00000000-0000-4000-8000-0000000010c9")
AT = datetime(2026, 8, 12, 10, 0, tzinfo=timezone.utc)
SECOND = timedelta(seconds=1)
#: When the first page's statement starts, in the stand-in's time.
CLOCK = datetime(2026, 8, 13, 9, 0, tzinfo=timezone.utc)
COLUMNS = ("event_id", "tenant_id", "seq", "card_id", "literal", "actor_type",
           "actor_ref", "payload", "canonical_bytes", "prev_hash", "row_hash",
           "recorded_at")
STATUS = psycopg.pq.TransactionStatus

#: The paged statement, and the one after the last page, word for word.
PAGED = (
    "SELECT statement_timestamp() AS observed_at, "
    "event_id, tenant_id, seq, card_id, literal, actor_type, "
    "actor_ref, payload, canonical_bytes, prev_hash, row_hash, recorded_at "
    "FROM spine.events WHERE tenant_id = %(t)s AND seq >= %(start)s "
    "ORDER BY seq FETCH FIRST %(page)s ROWS WITH TIES")
UNNUMBERED = PAGED.partition(" AND seq")[0] + " AND seq IS NULL"


class _Conn:
    """An idle connection over `rows`. Each fetched row is made fresh, as the
    driver makes it, and counted while anything still holds it."""

    def __init__(self, rows, *, between_pages=None, ignores_bounds=False):
        self.rows, self.between_pages = rows, between_pages
        self.ignores_bounds = ignores_bounds
        self.info = types.SimpleNamespace(transaction_status=STATUS.IDLE)
        self.snapshot, self.isolated = None, False
        self.said, self.pages, self.alive, self.peak = [], 0, set(), 0

    @contextlib.contextmanager
    def transaction(self):
        self.said.append("BEGIN")
        self.info.transaction_status = STATUS.INTRANS
        try:
            yield
        finally:
            self.said.append("END")
            self.info.transaction_status = STATUS.IDLE
            self.snapshot, self.isolated = None, False

    def cursor(self):
        return _Cursor(self)

    def seen(self):
        """The rows this statement sees: the first query's, for the whole
        transaction, under REPEATABLE READ; the latest otherwise."""
        if self.isolated and self.snapshot is None:
            self.snapshot = list(self.rows)
        return self.snapshot if self.isolated else list(self.rows)

    def fresh(self, row):
        eid = uuid.UUID(int=row["event_id"].int)
        self.alive.add(weakref.ref(eid, self.alive.discard))
        self.peak = max(self.peak, len(self.alive))
        return (eid, *(row[c] for c in COLUMNS[1:]),
                CLOCK + (self.pages - 1) * SECOND)


class _Cursor:
    def __init__(self, conn):
        self.conn, self.out, self.description = conn, [], None

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def execute(self, sql, params=None):
        conn, words = self.conn, " ".join(sql.split())
        if words.startswith("SET TRANSACTION"):
            if conn.snapshot is not None or conn.said[-1] != "BEGIN":
                raise AssertionError("SET TRANSACTION after a query")
            conn.isolated = "REPEATABLE READ" in words
            conn.said.append(words)
            return
        rows = conn.seen()
        if "spine.current_tenant()" in words:
            self.out = [(TENANT,)]
        elif "current_setting('app.reader_seat'" in words:
            self.out = [(None,) * 4]
        elif words == UNNUMBERED:
            conn.said.append("unnumbered")
            self.out = [conn.fresh(r) for r in rows if r["seq"] is None]
        elif "FROM spine.events" in words:
            conn.said.append("events")
            conn.pages += 1
            if conn.pages > 1 and conn.between_pages:
                conn.between_pages(conn)
                rows = conn.seen()
            rows = sorted(rows, key=lambda r: (r["seq"] is None, r["seq"]))
            if "LIMIT" in words or "FETCH" in words:
                if words != PAGED:
                    raise AssertionError(f"not the statement: {words}")
                if not conn.ignores_bounds:
                    rows = [r for r in rows if r["seq"] is not None
                            and r["seq"] >= params["start"]]
                    page = rows[:params["page"]]
                    rows = page + [r for r in rows[params["page"]:]
                                   if r["seq"] == page[-1]["seq"]]
            self.description = [types.SimpleNamespace(name=c)
                                for c in (*COLUMNS, "observed_at")]
            self.out = [conn.fresh(r) for r in rows]
        else:
            raise AssertionError(f"unexpected statement: {words}")

    def fetchone(self):
        return self.out.pop(0) if self.out else None

    def fetchall(self):
        out, self.out = self.out, []
        return out


def _chain(n, mine=lambda seq: seq % 7 == 3):
    rows, prev = [], b""
    for seq in range(1, n + 1):
        rows.append(_row(seq, prev, {"n": seq}, recorded_at=AT,
                         card_id=CARD if mine(seq) else OTHER))
        prev = rows[-1]["row_hash"]
    return rows


def _read(conn, card=CARD):
    return ledger.read_ledger(conn, tenant_id=str(TENANT), card_id=str(card))


def _recorded(conn, cutoff=AT, card=CARD):
    return ledger.read_ledger_as_recorded(
        conn, tenant_id=str(TENANT), card_id=str(card),
        recorded_before=cutoff)


def _said(served):
    return ([e.seq for e in served.entries], served.chain.entries,
            served.chain.breaks, served.chain.first_break)


def _paged(size):
    return mock.patch.object(ledger, "_PAGE", size)


class ThePageIsWhatIsHeld(unittest.TestCase):
    def test_no_more_rows_are_alive_for_a_longer_chain(self):
        rows, peaks = _chain(4200), []
        for n in (2100, 4200):
            conn = _Conn(rows[:n])
            self.assertEqual(_read(conn).chain.entries, n)
            peaks.append(conn.peak)
        self.assertLess(max(peaks), 1100, f"rows alive at once: {peaks}")
        self.assertEqual(peaks[0], peaks[1])

    def test_a_card_with_every_event_keeps_lines_and_not_rows(self):
        conn = _Conn(_chain(2100, mine=lambda seq: True))
        self.assertEqual(len(_read(conn).entries), 2100)
        self.assertLess(conn.peak, 1100)

    def test_nor_for_the_as_recorded_read_whatever_its_cutoff(self):
        rows, peaks = _chain(4200, mine=lambda seq: True), []
        for n, cutoff, shown in ((2100, AT, 2100), (4200, AT, 4200),
                                 (4200, AT - SECOND, 0)):
            conn = _Conn(rows[:n])
            served = _recorded(conn, cutoff)
            self.assertEqual((len(served.entries),
                              served.chain_at_read.entries), (shown, n))
            peaks.append(conn.peak)
        self.assertLess(max(peaks), 1100, f"rows alive at once: {peaks}")


class EveryRowIsStillWalked(unittest.TestCase):
    """Pages of 4, so each length, edge and row can be tried."""

    def test_every_length_around_two_edges(self):
        for n in range(1, 14):
            rows = _chain(n, mine=lambda seq: seq != 2)
            conn = _Conn(rows)
            with self.subTest(n=n), _paged(4):
                self.assertEqual(
                    _said(_read(conn)),
                    ([s for s in range(1, n + 1) if s != 2], n, 0, None))
                self.assertEqual(conn.pages, n // 4 + 1)

    def test_a_card_split_by_an_edge_and_one_whole_page_without_it(self):
        rows = _chain(14, mine=lambda seq: seq in (4, 5, 13))
        with _paged(4):
            self.assertEqual(_said(_read(_Conn(rows))),
                             ([4, 5, 13], 14, 0, None))
            self.assertEqual(
                _said(_read(_Conn(rows), OTHER))[0],
                [1, 2, 3, 6, 7, 8, 9, 10, 11, 12, 14])

    def test_each_row_damaged_in_turn_is_named(self):
        """Rows 4, 8 and 12 end a page; 1, 5, 9 and 13 begin one."""
        for seq in range(1, 15):
            follows = seq < 14
            for column, value, breaks in (
                    ("payload", {"n": 0}, [CANONICAL.format(seq)]),
                    ("row_hash", b"\x11" * 32, [HASH.format(seq)] + (
                        [PREV.format(seq + 1), HASH.format(seq + 1)]
                        if follows else [])),
                    ("prev_hash", b"\x11" * 32, [
                        (GENESIS if seq == 1 else PREV).format(seq)])):
                rows = _chain(14)
                rows[seq - 1][column] = value
                with self.subTest(seq=seq, column=column), _paged(4):
                    served = _read(_Conn(rows))
                    self.assertEqual(
                        _said(served),
                        ([3, 10], 14, len(breaks), breaks[0]))

    def test_a_row_taken_out_at_an_edge_breaks_the_next_link(self):
        for seq in range(1, 14):
            rows = _chain(14, mine=lambda s: s == 14)
            del rows[seq - 1]
            words = (GENESIS if seq == 1 else PREV).format(seq + 1)
            with self.subTest(seq=seq), _paged(4):
                self.assertEqual(_said(_read(_Conn(rows))),
                                 ([14], 13, 2, words))

    def test_a_second_row_under_one_number_is_walked_too(self):
        """UNIQUE (tenant_id, seq) forbids it, and a forger who can drop the
        constraint is whom this walk is for."""
        for seq in range(1, 14):
            rows = _chain(14)
            twin = _row(seq, b"\x22" * 32, {"n": "planted"}, recorded_at=AT,
                        event_id=uuid.UUID(int=99))
            rows.insert(seq, twin)
            with self.subTest(seq=seq), _paged(4):
                entries, walked, breaks, first = _said(_read(_Conn(rows)))
                self.assertIn(seq, entries)
                self.assertEqual((walked, breaks), (15, 4))
                self.assertEqual(first, PREV.format(seq))

    def test_a_row_without_a_number_is_walked_last(self):
        """NOT NULL forbids it, as UNIQUE the second row. One statement in seq
        order gave it after every other row, and so do the pages."""
        for n in (1, 3, 4, 9):
            rows = _chain(n, mine=lambda seq: True)
            planted = _row(99, rows[-1]["row_hash"], {"n": "planted"},
                           recorded_at=AT, card_id=OTHER)
            rows.append({**planted, "seq": None})
            for read in (_read, _recorded):
                with self.subTest(n=n, read=read.__name__), _paged(4):
                    served = read(_Conn(rows))
                    chain = getattr(served, "chain", None) or \
                        served.chain_at_read
                    self.assertEqual(
                        (len(served.entries), chain.entries, chain.breaks,
                         chain.first_break),
                        (n, n + 1, 1, CANONICAL.format(None)))

    def test_numbers_that_do_not_start_at_one(self):
        rows = _chain(9)
        for r, seq in zip(rows, (-2**63, -5, 0, 1, 2, 40, 41, 2**62, 2**63 - 2)):
            r["seq"] = seq
        with _paged(4):
            served = _read(_Conn(rows))
        self.assertEqual((served.chain.entries, served.chain.breaks), (9, 9))

    def test_a_card_with_no_event_is_refused_in_the_same_words(self):
        for rows in ([], _chain(3), _chain(8), _chain(9)):
            with self.subTest(n=len(rows)), _paged(4):
                with self.assertRaises(LookupError) as caught:
                    _read(_Conn(rows), UNKNOWN)
                self.assertEqual(caught.exception.args, ("card_not_found",))


class ThePagesSeeOneSnapshot(unittest.TestCase):
    def test_one_transaction_repeatable_read_before_the_first_query(self):
        conn = _Conn(_chain(9))
        with _paged(4):
            _read(conn)
        self.assertEqual(conn.said, [
            "BEGIN",
            "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY",
            "events", "events", "events", "unnumbered", "END"])

    def test_what_is_sealed_or_changed_between_two_pages_is_not_in_it(self):
        def meanwhile(conn):
            grown = _chain(20)
            grown[6]["payload"] = {"n": "changed"}
            conn.rows = grown
        conn = _Conn(_chain(9), between_pages=meanwhile)
        with _paged(4):
            self.assertEqual(_said(_read(conn)), ([3], 9, 0, None))
        self.assertEqual(conn.pages, 3)

    def test_a_callers_open_transaction_keeps_its_one_statement(self):
        """It may be READ COMMITTED, where two statements see two states."""
        conn = _Conn([])
        conn.info.transaction_status = STATUS.INTRANS
        asked = []

        def atomic(cur, **kw):
            asked.append(kw["card_id"])
            return _chain(9)
        with _paged(4), mock.patch.object(
                ledger, "_fetch_intrans_atomic_snapshot", atomic):
            self.assertEqual(_said(_read(conn)), ([3], 9, 0, None))
        self.assertEqual((asked, conn.said), ([CARD], []))


class TheCutoffOnlyChoosesLines(unittest.TestCase):
    """`read_ledger_as_recorded`: seq 1 to 14 in pages of 4, stamped out of
    order, so a cutoff is never a prefix of the chain."""

    def rows(self):
        rows = _chain(14, mine=lambda seq: seq in (2, 4, 5, 11, 13))
        for r in rows:  # not sealed: the bytes do not bind this column
            r["recorded_at"] = AT + (r["seq"] * 5 % 14) * SECOND
        return rows

    def test_inclusive_by_stamp_in_seq_order_and_the_whole_chain_walked(self):
        # stamps of 2, 4, 5, 11, 13: +10, +6, +11, +13, +9
        for at, shown in ((5, []), (6, [4]), (9, [4, 13]), (10, [2, 4, 13]),
                          (11, [2, 4, 5, 13]), (13, [2, 4, 5, 11, 13])):
            conn = _Conn(self.rows())
            with self.subTest(at=at), _paged(4):
                served = _recorded(conn, AT + at * SECOND)
                self.assertEqual([e.seq for e in served.entries], shown)
                self.assertEqual(
                    served.selection, "matching sealed entries" if shown
                    else "no matching sealed entries")
                self.assertEqual((served.chain_at_read.entries,
                                  served.chain_at_read.breaks), (14, 0))
                self.assertEqual(conn.pages, 4)

    def test_damage_after_the_cutoff_and_after_the_card_is_still_named(self):
        for seq in range(1, 15):
            rows = self.rows()
            rows[seq - 1]["payload"] = {"n": 0}
            with self.subTest(seq=seq), _paged(4):
                served = _recorded(_Conn(rows), AT + 6 * SECOND)
                self.assertEqual(served.chain_at_read.first_break,
                                 CANONICAL.format(seq))
                self.assertEqual([e.seq for e in served.entries], [4])

    def test_presence_does_not_ask_the_cutoff(self):
        """Readable and empty before the card's first stamp; a card with no
        event is the same refusal at every cutoff."""
        for cutoff in (AT - timedelta(days=9000), AT, AT + 99 * SECOND):
            with self.subTest(cutoff=cutoff), _paged(4):
                self.assertEqual(_recorded(
                    _Conn(self.rows()), cutoff).chain_at_read.entries, 14)
                for rows in ([], self.rows()):
                    with self.assertRaises(LookupError) as caught:
                        _recorded(_Conn(rows), cutoff, UNKNOWN)
                    self.assertEqual(caught.exception.args,
                                     ("card_not_found",))

    def test_one_clock_the_first_pages_for_the_whole_answer(self):
        conn = _Conn(self.rows())
        with _paged(4):
            served = _recorded(conn)
        self.assertEqual(conn.pages, 4)
        self.assertEqual((served.observed_at, served.chain_at_read.at),
                         (CLOCK, CLOCK))

    def test_one_snapshot_whatever_is_sealed_between_its_pages(self):
        def meanwhile(conn):
            conn.rows = _chain(20, mine=lambda seq: True)
        conn = _Conn(self.rows(), between_pages=meanwhile)
        with _paged(4):
            served = _recorded(conn, AT + 99 * SECOND)
        self.assertEqual([e.seq for e in served.entries], [2, 4, 5, 11, 13])
        self.assertEqual((served.chain_at_read.entries,
                          served.chain_at_read.breaks), (14, 0))
        self.assertEqual(conn.said, [
            "BEGIN",
            "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY",
            *["events"] * 4, "unnumbered", "END"])

    def test_a_callers_open_transaction_keeps_its_one_statement(self):
        conn = _Conn([])
        conn.info.transaction_status = STATUS.INTRANS
        whole = [{**r, "observed_at": CLOCK} for r in self.rows()]
        with _paged(4), mock.patch.object(
                ledger, "_fetch_intrans_atomic_snapshot",
                lambda cur, **kw: whole):
            served = _recorded(conn, AT + 6 * SECOND)
        self.assertEqual(([e.seq for e in served.entries], conn.said),
                         ([4], []))
        self.assertEqual((served.observed_at, served.chain_at_read.entries),
                         (CLOCK, 14))


class ARefusalDoesNotSayWhich(unittest.TestCase):
    """A card withheld from its reader and a card that does not exist are one
    404 in words. They are one in work, too: what each asks of the database is
    compared, never a clock."""
    READS = (
        lambda conn, card, **who: ledger.read_ledger(
            conn, tenant_id=elevated.T1, card_id=card, **who),
        lambda conn, card, **who: ledger.read_ledger_as_recorded(
            conn, tenant_id=elevated.T1, card_id=card,
            recorded_before=elevated.AFTER_EVENT, **who))

    def asked(self, read, card, **who):
        conn = elevated._make_stub_conn()
        with self.assertRaises(LookupError) as caught:
            read(conn, card, **who)
        self.assertEqual(caught.exception.args, ("card_not_found",))
        return [sql for sql, _ in conn.executed]

    def test_both_ask_the_same_and_neither_reads_an_event(self):
        for name, who in (
                ("by handle", {"reader_seat": "dean-rivera",
                               "operator_id": elevated.OP_DEAN_ID}),
                ("by another name", {"operator_id": elevated.OP_DEAN_ID}),
                ("by its id", {"reader_seat": "r-okafor"})):
            for i, read in enumerate(self.READS):
                with self.subTest(implicated=name, read=i):
                    withheld = self.asked(read, elevated.CARD_ELEV, **who)
                    missing = self.asked(read, elevated.CARD_ABSENT, **who)
                    self.assertEqual(missing, withheld)
                    self.assertFalse(
                        [q for q in withheld if "spine.events" in q])

    def test_a_card_with_nothing_sealed_is_still_refused(self):
        """Its reader may see that card: the walk finds no event of it."""
        bare = str(UNKNOWN)
        for i, read in enumerate(self.READS):
            conn = elevated._make_stub_conn()
            conn.cards[elevated.T1, bare] = {
                "elevated": False, "implicated_refs": None}
            with self.subTest(read=i), \
                    self.assertRaises(LookupError) as caught:
                read(conn, bare, reader_seat="dean-rivera")
            self.assertEqual(caught.exception.args, ("card_not_found",))
            self.assertGreater(conn.events_queries, 0)


class TheReadEnds(unittest.TestCase):
    def test_a_page_that_does_not_move_forward_is_refused(self):
        def enough(conn):
            if conn.pages > 5:
                raise AssertionError("read for ever")
        for read in (_read, _recorded):
            conn = _Conn(_chain(9), between_pages=enough, ignores_bounds=True)
            with self.subTest(read=read.__name__), _paged(4), \
                    self.assertRaisesRegex(
                        RuntimeError, "ledger read refused"):
                read(conn)
            self.assertEqual(conn.pages, 2)

    def test_a_connection_lost_between_two_pages_gives_no_answer(self):
        def lost(conn):
            raise psycopg.OperationalError("the connection is lost")
        for read in (_read, _recorded):
            conn = _Conn(_chain(9), between_pages=lost)
            with self.subTest(read=read.__name__), _paged(4), \
                    self.assertRaises(psycopg.OperationalError):
                read(conn)
            self.assertEqual(conn.said[-1], "END")


if __name__ == "__main__":
    unittest.main()
