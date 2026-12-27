"""`each` WALKS A LIST so that one failing item does not stop the others
(`packages/spine/work.py`). The two clocks that use it are held on a real
server by `test_each_in_the_clocks.py`.

HOW IT CAN FAIL, each held here without a database:
  W1  an item is skipped, done twice or done out of order, or an error is
      swallowed, changed or raised too early, or what did move is lost
      with it.
  W2  what merely fails, or is held by somebody else, ends a walk; or what
      says that the database is sick does not.
  W3  a lost connection or an exhausted machine is taken for an item's fault.
  W4  a stop is not heard, or what it leaves is told to nobody.
  W5  the walk itself asks the database for something, or costs more for each
      item of a longer list.
  W6  ten thousand failures fill the memory or the log, or an error's text,
      which may hold a person's words, reaches the log.
"""
import gc
import types
import unittest
import weakref
from unittest import mock

import psycopg

from packages.spine.work import each, raise_first


class _Untouched:
    """A connection that may only be asked whether it is still there."""
    closed = broken = False

    def __getattr__(self, name):
        raise AssertionError(f"the walk itself used the connection: {name}")


def _error(code):
    return psycopg.errors.lookup(code)("a fictional refusal")


class Each(unittest.TestCase):
    def _walk(self, errors, n=8, conn=None, **kw):
        """Walks 0 to n-1, where `errors` says which item raises what: (the
        outcome, the items in the order they were tried)."""
        tried = []

        def do(item):
            tried.append(item)
            if item in errors:
                raise errors[item]
            return 1
        return each(conn or _Untouched(), range(n), do, name=str, **kw), tried

    # ── W1 ───────────────────────────────────────────────────────────────
    def test_every_item_has_one_turn_and_the_first_error_is_the_last_word(
            self):
        for bad in ((0,), (4,), (7,), (2, 5), (0, 1, 2, 3, 4, 5, 6, 7)):
            with self.subTest(bad=bad), self.assertLogs(
                    "packages.spine.work", "WARNING"):
                errors = {n: ValueError(n) for n in bad}
                out, tried = self._walk(errors)
                self.assertEqual(tried, list(range(8)))
                self.assertEqual((out.moved, out.left), (8 - len(bad), 0))
                self.assertEqual(out.failed,
                                 [(str(n), "ValueError") for n in bad])
                with self.assertRaises(ValueError) as got:
                    raise_first({"moved": out.moved}, out)
                self.assertIs(got.exception, errors[bad[0]])
                self.assertEqual(got.exception.walked,
                                 {"moved": 8 - len(bad)})

    def test_a_good_walk_says_nothing_and_raises_nothing(self):
        with self.assertNoLogs("packages.spine.work"):
            out, _ = self._walk({})
            self.assertEqual(raise_first({"moved": 8}, out, out),
                             {"moved": 8})
        self.assertEqual((out.moved, out.left, out.failed), (8, 0, []))

    def test_the_first_error_of_several_walks_is_raised(self):
        first, second = _error("23514"), _error("57014")
        with self.assertLogs("packages.spine.work", "WARNING"):
            outs = [self._walk(errors)[0]
                    for errors in ({}, {6: first}, {1: second})]
        with self.assertRaises(psycopg.errors.CheckViolation) as got:
            raise_first({}, *outs)
        self.assertIs(got.exception, first)

    def test_a_list_that_cannot_be_read_is_this_walk_s_failure(self):
        def items():
            raise _error("22008")
        with self.assertLogs("packages.spine.work", "WARNING"):
            out = each(_Untouched(), items, self.fail)
        with self.assertRaises(psycopg.errors.DatetimeFieldOverflow):
            raise_first({}, out)
        self.assertEqual(each(_Untouched(), lambda: [1, 2], int).moved, 3)

    # ── W2 ───────────────────────────────────────────────────────────────
    def test_only_a_sick_database_ends_a_walk_and_only_three_times_in_a_row(
            self):
        sick = ("57014", "53100", "53200", "58030", "25006", "40003",
                "55006", None)
        not_sick = ("55P03", "40P01", "40001",           # somebody holds it
                    "23514", "P0001", "22P02", "54000",  # the item's own
                    "42703", "42501", "27000", "2D000",  # the release
                    "2F002", "38001", "39000", "55000", "XX002")
        for codes, tried_to in (
                *(((code,) * 3, 4) for code in sick),
                *(((code,) * 5, 8) for code in not_sick),
                (("57014", "57014", "", "57014", "57014"), 8),
                (("57014", "57014", "55P03", "57014", "57014"), 8),
                (("57014", "53100", None), 4)):
            with self.subTest(codes=codes), self.assertLogs(
                    "packages.spine.work", "WARNING") as log:
                out, tried = self._walk(
                    {n: _error(code) if code
                     else psycopg.OperationalError("a fictional refusal")
                     for n, code in enumerate(codes, 1) if code != ""})
                self.assertEqual(tried, list(range(tried_to)))
                self.assertEqual(out.left, 8 - tried_to)
                self.assertIn(f"{8 - tried_to} left", log.output[0])

    # ── W3 ───────────────────────────────────────────────────────────────
    def test_a_lost_connection_or_machine_is_raised_at_once(self):
        for gone, exc in (
                ({}, psycopg.InterfaceError("gone")),
                ({}, ConnectionResetError("gone")),
                ({}, MemoryError()),
                ({"closed": True}, _error("23514")),
                ({"broken": True}, _error("57P01"))):
            with self.subTest(exc=type(exc), gone=gone):
                conn, tried = types.SimpleNamespace(closed=False), []

                def do(item, conn=conn, tried=tried, gone=gone, exc=exc):
                    tried.append(item)
                    if item == 1:
                        raise ValueError("an earlier one")
                    if item == 3:
                        vars(conn).update(gone)
                        raise exc
                with self.assertLogs("packages.spine.work", "WARNING") as log:
                    with self.assertRaises(type(exc)) as got:
                        each(conn, range(8), do, name=str)
                self.assertIs(got.exception, exc)
                self.assertEqual(tried, [0, 1, 2, 3])
                self.assertIn("1 ValueError", log.output[0])  # still told

    def test_a_stand_in_that_is_merely_truthy_is_not_gone(self):
        with self.assertLogs("packages.spine.work", "WARNING"):
            out, tried = self._walk({3: ValueError()}, conn=mock.Mock())
        self.assertEqual([tried, out.moved], [list(range(8)), 7])

    def test_what_is_no_error_passes_through(self):
        for exc in (KeyboardInterrupt(), SystemExit(1)):
            with self.assertRaises(type(exc)):
                self._walk({2: exc})

    # ── W4 ───────────────────────────────────────────────────────────────
    def test_a_stop_is_asked_before_each_item_and_what_is_left_is_told(self):
        for after in (0, 1, 8):
            with self.subTest(after=after):
                asked = []

                def stop():
                    asked.append(1)
                    return len(asked) > after
                if after == 8:
                    with self.assertNoLogs("packages.spine.work"):
                        out, tried = self._walk({}, stop=stop)
                else:
                    with self.assertLogs("packages.spine.work") as log:
                        out, tried = self._walk({}, stop=stop)
                    self.assertIn(f"{8 - after} left", log.output[0])
                self.assertEqual(tried, list(range(after)))
                self.assertEqual((out.moved, out.left), (after, 8 - after))
                raise_first({}, out)  # a stop is no failure

    # ── W5, W6 ───────────────────────────────────────────────────────────
    def test_the_walk_runs_nothing_of_its_own_however_long_the_list(self):
        for n in (0, 3, 300):
            out, tried = self._walk({}, n=n)
            self.assertEqual((out.moved, len(tried)), (n, n))
        with self.assertLogs("packages.spine.work", "WARNING"):
            out, tried = self._walk({n: _error("23514") for n in range(300)},
                                    n=300)
        self.assertEqual((out.moved, len(tried)), (0, 300))

    def test_ten_thousand_failures_keep_one_error_and_one_short_line(self):
        class Refused(Exception):
            pass
        alive = weakref.WeakSet()
        words = "\n\u202eher own words " + "x" * 8000

        def do(item):
            exc = Refused(words)
            alive.add(exc)
            raise exc
        with self.assertLogs("packages.spine.work", "WARNING") as log:
            out = each(_Untouched(), range(10_000), do, name=str)
        gc.collect()
        self.assertEqual([len(out.failed), len(alive)], [10_000, 1])
        [line] = log.output
        self.assertIn("10000 failed", line)
        self.assertLess(len(line), 1_000)
        self.assertNotIn("her own words", line)
        self.assertNotIn("\n", line)

    def test_without_a_name_the_log_only_counts(self):
        def do(item):
            raise ValueError(item)
        with self.assertLogs("packages.spine.work", "WARNING") as log:
            each(_Untouched(), ["a-fictional-id"], do)
        self.assertIn("1 failed", log.output[0])
        self.assertNotIn("a-fictional-id", log.output[0])


if __name__ == "__main__":
    unittest.main()
