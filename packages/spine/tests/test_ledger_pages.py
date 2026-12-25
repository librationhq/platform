"""Opening one card's ledger holds a page of the campus's chain at a time, not
the chain, and says exactly what it said when it held all of it.

`read_ledger` fetched every event of the campus into the process before it
walked them, once per reader; the process that serves the console has half a
gigabyte. Now it reads the rows `ledger._PAGE` at a time inside the one
snapshot it already had, walks each as it passes and keeps this card's lines.
The ways that can fail, each with its witness here:

  * the chain is still held (a COUNT of rows alive at once, never a clock and
    never the size of the process);
  * a row is lost, repeated or left out at a page's edge, or the row before
    is forgotten there: every row next to an edge damaged in turn, on chains
    of every length around it;
  * the pages do not see one snapshot;
  * a page that does not move forward is read for ever;
  * a connection that breaks between two pages leaves half an answer.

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
from datetime import datetime, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.console import ledger  # noqa: E402
from packages.spine.tests.test_ledger_walk_work import (  # noqa: E402
    CANONICAL, CARD, GENESIS, HASH, PREV, TENANT, _row)

OTHER = uuid.UUID("00000000-0000-4000-8000-0000000010c2")
UNKNOWN = uuid.UUID("00000000-0000-4000-8000-0000000010c9")
AT = datetime(2026, 8, 12, 10, 0, tzinfo=timezone.utc)
COLUMNS = ("event_id", "tenant_id", "seq", "card_id", "literal", "actor_type",
           "actor_ref", "payload", "canonical_bytes", "prev_hash", "row_hash",
           "recorded_at")
STATUS = psycopg.pq.TransactionStatus

#: The paged statement, word for word.
PAGED = (
    "SELECT event_id, tenant_id, seq, card_id, literal, actor_type, "
    "actor_ref, payload, canonical_bytes, prev_hash, row_hash, recorded_at "
    "FROM spine.events WHERE tenant_id = %(t)s AND seq >= %(start)s "
    "ORDER BY seq FETCH FIRST %(page)s ROWS WITH TIES")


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
        return (eid, *(row[c] for c in COLUMNS[1:]))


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
        elif "FROM spine.events" in words:
            conn.said.append("events")
            conn.pages += 1
            if conn.pages > 1 and conn.between_pages:
                conn.between_pages(conn)
                rows = conn.seen()
            rows = sorted(rows, key=lambda r: r["seq"])
            if "LIMIT" in words or "FETCH" in words:
                if words != PAGED:
                    raise AssertionError(f"not the statement: {words}")
                if not conn.ignores_bounds:
                    rows = [r for r in rows if r["seq"] >= params["start"]]
                    page = rows[:params["page"]]
                    rows = page + [r for r in rows[params["page"]:]
                                   if r["seq"] == page[-1]["seq"]]
            self.description = [types.SimpleNamespace(name=c)
                                for c in COLUMNS]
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
            "events", "events", "events", "END"])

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


class TheReadEnds(unittest.TestCase):
    def test_a_page_that_does_not_move_forward_is_refused(self):
        conn = _Conn(_chain(9), ignores_bounds=True)

        def enough(conn):
            if conn.pages > 5:
                raise AssertionError("read for ever")
        conn.between_pages = enough
        with _paged(4), self.assertRaisesRegex(
                RuntimeError, "ledger read refused"):
            _read(conn)
        self.assertEqual(conn.pages, 2)

    def test_a_connection_lost_between_two_pages_gives_no_answer(self):
        def lost(conn):
            raise psycopg.OperationalError("the connection is lost")
        conn = _Conn(_chain(9), between_pages=lost)
        with _paged(4), self.assertRaises(psycopg.OperationalError):
            _read(conn)
        self.assertEqual(conn.said[-1], "END")


if __name__ == "__main__":
    unittest.main()
