"""The worker's own check before it closes a card stops reading the campus once
the verifier is sure to refuse it, and says what it says over the whole campus.

THE VERIFIER DECIDES, never the count that says when to ask it: words, layer and
the order of refusals are the whole file's (`_whole_file_way`), whatever the
unread rows hold. The hash differs: without a file there is none. So does what
is said of a row that no file can hold, which is refused before the verifier.

No database here; the same over a real one: `test_seal_check_stops_early_pg`.
"""
from __future__ import annotations

import random
import unittest
from unittest import mock

from packages.spine.proof import export as proof_export
from packages.spine.proof import verify as proof_verify
from packages.spine.tests import test_seal_check_pages as pages
from packages.spine.tests.test_seal_check_pages import (
    AWKWARD, CARDS, TENANT, _answer, _by_pages, _campus, _event, _nested,
    _whole_file_way)

NOBODY = "44444444-2222-4222-8222-222222222222"
HIGHEST, LOWEST = 2**63 - 1, -2**63  # what `seq` and `event_id` can hold
LAST_ID = "ffffffff-ffff-ffff-ffff-ffffffffffff"
FIRST_ID = "00000000-0000-0000-0000-000000000000"


class _Counting(pages._Cursor):
    """The stand-in cursor, noting each statement and the rows it handed out."""

    log: list = []

    def execute(self, sql, params=None):
        super().execute(sql, params)
        self.log.append((" ".join(sql.split()), params, len(self._rows)))


class StopsEarly(unittest.TestCase):
    def setUp(self):
        self.log = []
        for target, name, stand_in in (
                (proof_verify, "_token_refusal", lambda *_: None),
                (proof_verify, "_gen_time", lambda *_: None),
                (pages, "_Cursor", type("C", (_Counting,), {"log": self.log})),
                (proof_export, "_PAGE_ROWS", 4)):
            patcher = mock.patch.object(target, name, stand_in)
            patcher.start()
            self.addCleanup(patcher.stop)

    def _limits(self, size, nodes=proof_verify.MAX_NODES):
        patcher = mock.patch.multiple(proof_verify, MAX_BYTES=size, MAX_NODES=nodes)
        patcher.start()
        self.addCleanup(patcher.stop)
        other = mock.patch.object(proof_export, "MAX_BYTES", size, create=True)
        other.start()
        self.addCleanup(other.stop)

    def _events_read(self):
        return sum(n for sql, _p, n in self.log if "canonical_bytes" in sql)

    def _check(self, rows, card=CARDS[1]):
        """Both ways; and how many events the check read, or None for all."""
        expected = _answer(_whole_file_way, rows, card)
        self.log.clear()
        got = _answer(_by_pages, rows, card)
        early = len(got) == 5 and got[3] == ""
        if early:
            self.assertEqual((got[:3], got[4]), (expected[:3], expected[4]))
            self.assertIs(got[0], False)
        else:
            self.assertEqual(got, expected)
        return got, self._events_read() if early else None

    def test_an_oversized_campus_is_refused_without_reading_it_all(self):
        self._limits(20_000)
        read = {}
        for count in (60, 120, 240):
            got, read[count] = self._check(_campus(count))
            self.assertEqual(got[1], "unusable")
            self.assertIn("bytes", got[2])
        # what is read does not grow with the campus
        self.assertEqual(read[60], read[240], read)
        self.assertIsNotNone(read[60])
        self.assertLess(read[60], 40)
        # and neither do the other two tables
        self.assertEqual([n for sql, _p, n in self.log if "spine.checkpoints"
                          in sql or "card_merkle" in sql], [1, 1])

    def test_what_the_unread_rows_hold_does_not_change_the_words(self):
        self._limits(20_000)
        for n, name in ((0, "oldest"), (30, "unread"), (100, "newest page"),
                        (118, "newest")):
            for value in (float("inf"), _nested(120), "other"):
                with self.subTest(at=name, value=str(value)[:9]):
                    rows = _campus(120)
                    _event(rows, n, payload={"n": value})
                    self.assertIsNotNone(self._check(rows)[1])

    def test_a_defect_the_verifier_meets_first_is_still_what_it_names(self):
        self._limits(20_000)
        rows = _campus(120)
        _event(rows, 110, payload={"n": float("inf")})
        self.assertIn("non-finite", self._check(rows)[0][2])

    def test_no_events_and_no_checkpoint_still_come_first(self):
        self._limits(20_000)
        rows = _campus(120)
        self.assertIn("has no events", self._check(rows, NOBODY)[0][1])
        rows[2].clear()
        self.assertIn("has no events", self._check(rows, NOBODY)[0][1])
        self.assertIn("has no checkpoint", self._check(rows)[0][1])
        # and before a defect that parsing the newest rows would raise
        _event(rows, 119, payload={"n": "\ud800"})
        self.assertIn("has no checkpoint", self._check(rows)[0][1])

    def test_a_card_only_among_the_unread_rows_has_events(self):
        self._limits(20_000)
        rows = _campus(120)
        _event(rows, 0, card_id=NOBODY)
        got, read = self._check(rows, NOBODY)
        self.assertEqual(got[1], "unusable")
        self.assertIsNotNone(read)

    def test_its_leaves_say_that_an_old_card_has_events(self):
        """Only a card without them is looked for among the unread events,
        which no index helps with."""
        self._limits(20_000)
        looked = []
        for leaf in (True, False):
            rows = _campus(120)
            _event(rows, 0, card_id=NOBODY)
            if leaf:
                rows[1].append((NOBODY, rows[0][0][0], b"x" * 32))
            self.assertEqual(self._check(rows, NOBODY)[0][1], "unusable")
            looked.append([sql for sql, _p, _n in self.log if sql.startswith(
                "SELECT 1 FROM spine.events ")])
        self.assertEqual([len(sqls) for sqls in looked], [0, 1])
        # a leaf whose event is another card's says nothing
        rows = _campus(120)
        rows[1].append((NOBODY, rows[0][0][0], b"x" * 32))
        self.assertIn("has no events", self._check(rows, NOBODY)[0][1])

    def test_it_does_not_ask_before_the_verifier_is_sure(self):
        """A count a few bytes a row above the verifier's own would ask too
        soon and then read the whole campus, on every pass of the worker."""
        rows = _campus(300)
        for size in range(60_000, 120_000, 5_900):
            with self.subTest(size=size), \
                    mock.patch.object(proof_export, "_PAGE_ROWS", 1), \
                    mock.patch.object(proof_verify, "MAX_BYTES", size), \
                    mock.patch.object(proof_export, "MAX_BYTES", size,
                                      create=True):
                self.assertIsNotNone(self._check(rows)[1])

    def test_a_wrong_count_asks_and_then_reads_it_all(self):
        """Canonical bytes far longer than their row, or a constant too large:
        the verifier does not refuse for size, so nothing is stopped."""
        self._limits(60_000)
        rows = _campus(30)
        with mock.patch.object(proof_export, "_ROW_BYTES", 50_000, create=True):
            got, read = self._check(rows)
        self.assertEqual((got[0], read), (True, None))
        self.assertEqual(len(got[4]), 6)

    def test_the_value_limit_alone_stops_nothing(self):
        """An older row could still make the byte limit fire first."""
        self._limits(proof_verify.MAX_BYTES, 500)
        got, read = self._check(_campus(120))
        self.assertIn("values", got[2])
        self.assertIsNone(read)

    def test_random_damage_at_random_limits(self):
        r = random.Random(11)
        stopped = 0
        for n in range(150):
            rows = _campus(r.randrange(20, 70), payload=lambda seq: (
                AWKWARD if seq % 9 == 0 else {"n": seq}))
            for _ in range(r.randrange(3)):
                at = r.randrange(len(rows[0]))
                _event(rows, at, **r.choice((
                    {"payload": {"n": float("inf")}},
                    {"payload": {"n": _nested(r.choice((90, 97, 98, 120)))}},
                    {"row_hash": b"x" * 32},
                    {"canonical_bytes": b"{}"},
                    {"canonical_bytes": b"," * 9_000},
                    {"canonical_bytes": b"x" * 9_000})))
            if r.random() < 0.1:
                rows[2].clear()
            with self.subTest(n=n), mock.patch.object(
                    proof_export, "_PAGE_ROWS", r.randrange(1, 9)):
                size, nodes = r.randrange(5_000, 90_000), r.choice(
                    (10**6, r.randrange(200, 4_000)))
                with mock.patch.multiple(proof_verify, MAX_BYTES=size,
                                         MAX_NODES=nodes), \
                        mock.patch.object(proof_export, "MAX_BYTES", size, create=True):
                    stopped += self._check(
                        rows, r.choice((*CARDS, NOBODY)))[1] is not None
        self.assertGreater(stopped, 20)

    def test_an_unread_row_that_no_file_can_hold_is_not_met(self):
        """Another answer, and a refusal both ways: the driver, or `json`,
        raised on such a row before the verifier ran."""
        self._limits(20_000)
        rows = _campus(120)
        _event(rows, 3, payload={"n": 10**5000})
        self.assertEqual(_answer(_whole_file_way, rows)[0], "ValueError")
        got = _answer(_by_pages, rows)
        self.assertEqual((*got[:2], *got[3:4]), (False, "unusable", ""))

    def test_two_rows_no_file_can_hold_are_refused_in_other_words(self):
        """One old and unread, one new: `ValueError` both ways, but each names
        the one it meets."""
        self._limits(20_000)
        rows = _campus(120)
        _event(rows, 3, payload={"n": 10**5000})
        _event(rows, 118, payload={"n": "a\x00"})
        whole = _answer(_whole_file_way, rows)
        early = _answer(_by_pages, rows)
        self.assertEqual((whole[0], early[0]), ("ValueError", "ValueError"))
        self.assertIn("digits", whole[1])
        self.assertIn("NUL", early[1])

    def test_a_read_that_does_not_move_forward_is_refused(self):
        class Stuck(_Counting):
            log = self.log

            def execute(self, sql, params=None):
                if "(seq, event_id) <" in sql:
                    if len(self.log) > 50:
                        raise AssertionError("it would never end")
                    params = (params[0], 2**63 - 1, "f" * 36)
                super().execute(sql, params)

        with mock.patch.object(pages, "_Cursor", Stuck):
            self.assertEqual(
                _answer(_by_pages, _campus(12))[0], "RuntimeError")

    def _with(self, *keys, card=CARDS[0]):
        """A sound campus and, beside its chain, a row at each key: what every
        export of the campus carries, and is refused for."""
        rows = _campus(5)
        for seq, event_id in keys:
            rows[0].append((event_id, TENANT, seq, card, *rows[0][4][4:]))
        return rows

    def test_a_row_at_either_end_of_the_keys_is_read(self):
        """The first page once began below the highest key, and a card closed
        over the row that was there. Whatever a page begins or ends with."""
        ends = [(seq, event_id) for seq in (HIGHEST, HIGHEST - 1, 0, LOWEST)
                for event_id in (LAST_ID, FIRST_ID)]
        for keys in (*((end,) for end in ends),
                     ((HIGHEST, LAST_ID), (LOWEST, FIRST_ID)),
                     ((HIGHEST, LAST_ID), (HIGHEST, FIRST_ID)),
                     ((LOWEST, LAST_ID), (LOWEST, FIRST_ID))):
            for name, card in (("closing", CARDS[1]), ("another", CARDS[0])):
                rows = self._with(*keys, card=card)
                for size in range(1, len(rows[0]) + 2):
                    with self.subTest(keys=keys, card=name, page_rows=size), \
                            mock.patch.object(proof_export, "_PAGE_ROWS", size):
                        got, read = self._check(rows)
                        self.assertEqual((got[0], read), (False, None))

    def test_a_row_at_either_end_when_it_stops_early(self):
        """The same words as of the whole campus: the row at the highest key
        is the first the verifier meets, the one at the lowest is not read."""
        self._limits(20_000)
        for key, word in (((HIGHEST, LAST_ID), "non-finite"),
                          ((LOWEST, FIRST_ID), "bytes")):
            with self.subTest(key=key):
                rows = _campus(120)
                rows[0].append((key[1], TENANT, key[0], CARDS[0],
                                *rows[0][4][4:]))
                _event(rows, 120, payload={"n": float("inf")})
                got, read = self._check(rows)
                self.assertIn(word, got[2])
                self.assertIsNotNone(read)

    def test_a_row_that_no_page_gave_is_noticed(self):
        """Whatever the reason, and wherever it is: the count of the server
        says so. The verifier alone would accept the campus without the row
        at either end, which is not of the chain."""
        lost = []

        class Losing(_Counting):
            log = self.log

            def execute(self, sql, params=None):
                super().execute(sql, params)
                if "canonical_bytes" in sql:
                    self._rows = [r for r in self._rows if r[0] not in lost]

        rows = self._with((HIGHEST, LAST_ID), (LOWEST, FIRST_ID))
        with mock.patch.object(pages, "_Cursor", Losing):
            for name, ids in (("highest", [LAST_ID]), ("lowest", [FIRST_ID]),
                              ("both", [LAST_ID, FIRST_ID]),
                              ("in the chain", [rows[0][2][0]])):
                with self.subTest(lost=name), \
                        mock.patch.object(proof_export, "_PAGE_ROWS", 500):
                    lost[:] = ids
                    got = _answer(_by_pages, rows)
                    self.assertEqual(got[0], "RuntimeError", got)
                    self.assertIn(f"{7 - len(ids)} came in pages, 7 are there",
                                  got[1])

    def test_two_rows_at_one_key_are_never_taken_for_one(self):
        """The table's keys forbid it. If a page ends between them the second
        is on no page, and the count says so; else the verifier names them."""
        rows = self._with((HIGHEST, LAST_ID), (HIGHEST, LAST_ID))
        whole = _answer(_whole_file_way, rows)
        self.assertIs(whole[0], False)
        for size in range(1, 9):
            with self.subTest(page_rows=size), \
                    mock.patch.object(proof_export, "_PAGE_ROWS", size):
                got = _answer(_by_pages, rows)
                if size == 1:
                    self.assertEqual(got[0], "RuntimeError", got)
                else:
                    self.assertEqual(got, whole)

    def test_nothing_is_prepared_and_the_connection_is_left_as_it_was(self):
        """PostgreSQL may plan a prepared page for a campus of average size."""
        rows = _campus(60)
        for size, card, answer in ((10**9, CARDS[1], True),
                                   (20_000, CARDS[1], False),
                                   (20_000, NOBODY, "ValueError")):
            with self.subTest(answer=answer):
                self._limits(size)
                conn, seen = pages._Conn(lambda: rows), []
                conn.prepare_threshold = 5
                conn.cursor = lambda conn=conn, real=conn.cursor: (
                    seen.append(conn.prepare_threshold) or real())
                self.assertEqual(
                    _answer(lambda _conn, c: _by_pages(conn, c), rows, card)[0],
                    answer)
                self.assertEqual((seen, conn.prepare_threshold), ([None], 5))

    def test_only_the_worker_s_check_reads_in_pages(self):
        """An export asks whether the card has events, then reads them all in
        the one statement it always did."""
        rows = _campus(12)
        proof_export._read_chain_rows(
            pages._Conn(lambda: rows).cursor(), tenant_id=TENANT,
            card_id=CARDS[1])
        self.assertEqual(
            [sql for sql, _p, _n in self.log if "spine.events" in sql],
            ["SELECT 1 FROM spine.events WHERE tenant_id = %s "
             "AND card_id = %s LIMIT 1",
             "SELECT event_id, tenant_id, seq, card_id, literal, actor_type, "
             "actor_ref, payload, canonical_bytes, prev_hash, row_hash "
             "FROM spine.events WHERE tenant_id = %s ORDER BY seq"])
        in_pages = mock.Mock(side_effect=AssertionError("in pages"))
        with mock.patch.multiple(
                proof_export, _read_newest_events=in_pages,
                read_bulk_export_threshold=lambda cur: 150,
                read_snapshot_subject_sum=lambda cur, **_: 0):
            conn = pages._Conn(lambda: rows)
            who = {"tenant_id": TENANT, "card_id": CARDS[1]}
            self.assertEqual(
                len(proof_export.export_card(conn, **who)["events"]), 12)
            self.assertEqual(
                len(proof_export.export_card_scoped(conn, **who)["events"]), 4)
            proof_export.plan_bulk_export(conn, **who)
            with self.assertRaisesRegex(AssertionError, "in pages"):
                _by_pages(conn, CARDS[1])


if __name__ == "__main__":
    unittest.main()
