"""Attack, round two, on #874 (pull request #886): the round-two classing of
the living-audience witnesses, judged on products that do NOT keep their
promise. A witness that keeps a promise must name a product that breaks it
as the product's failure; "too slow to judge, which says nothing of the
product" said of a broken product is the red a reader is told to retry.

Each test runs one of `test_living_audience`'s own witnesses exactly as
unittest runs it (its class fixture, its database, its cleanups) with the
product changed IN-PROCESS only, through the module names the witness
itself patches or calls, and reads the witness's verdict. No product file
changes. Fictional data only: the witnessed module's own fictional campus.
"""
import inspect
import textwrap
import threading
import time
import types
import unittest
from unittest import mock

from packages.spine.notify import living_audience
from packages.spine.tests import test_living_audience as witnessed

W4 = "test_b_TWO_WORKERS_record_one_delta_ONCE"
W5 = "test_c_a_NAMED_HUMANS_ANSWER_is_not_REFUSED_the_MACHINE_YIELDS"


def _verdict(name):
    """Run one witness of `LivingAudienceEdges` as unittest runs it; return
    `("ok", "")`, `("fail", traceback)` or `("error", traceback)`."""
    result = unittest.TestResult()
    unittest.TestSuite([witnessed.LivingAudienceEdges(name)]).run(result)
    if result.failures:
        return "fail", result.failures[0][1]
    if result.errors:
        return "error", result.errors[0][1]
    return "ok", ""


def _park_write_under(*settings):
    """`open_task` as the product would run it with `settings` (SQL run on
    the organ's own cursor, inside its record transaction) set at the park
    write itself, after the record step set its own lock timeout."""
    real = living_audience.open_task

    def changed(cur, **kwargs):
        for sql in settings:
            cur.execute(sql)
        return real(cur, **kwargs)
    return changed


class BrokenProductIsNamedAsTheProducts(unittest.TestCase):

    def test_a_a_MACHINE_that_does_NOT_YIELD_at_its_park_write_is_W5s_FAIL(
            self):
        """BLOCKING. The product's park write runs under a 5 s lock timeout,
        set at the write (as a change to the shared `open_task` would set
        it), so the machine no longer yields to the named human: PostgreSQL's
        deadlock check refuses the human, on any runner, at any speed. Main's
        W5 and round one's both FAIL this at "a named person's answer did not
        get 200". Round two reads the organ's lock timeout BEFORE the park
        write (250 ms, the record step's), then infers from "the human was
        refused while the park write was granted" that the write began late,
        and ends the test `RunnerTooSlow` ("says nothing of the product")
        although the write began milliseconds after the human's wait. (The
        same with the write's lock timeout at 1 s, equal to the deadlock
        check.) Read at the write, the lock timeout is not below
        `deadlock_timeout`, and by round two's own rule no timing is blamed."""
        with mock.patch.object(
                living_audience, "open_task",
                _park_write_under("SET LOCAL lock_timeout = '5s'")):
            kind, text = _verdict(W5)
        self.assertEqual(
            kind, "fail",
            "a machine that does not yield to a named human was not W5's "
            f"product FAIL:\n{text}")
        self.assertIn("a named person's answer did not get 200", text)

    @unittest.expectedFailure
    def test_b_a_PRODUCT_STATEMENT_TIMEOUT_is_not_the_witnesses_HANG_GUARD(
            self):
        """OPEN: no pass of the organ or of a worker runs under a
        statement_timeout of the product's own today. The witnesses'
        `_GuardedCursor` marks a connection on ANY "statement timeout"
        cancellation, so a product that yields by its own 250 ms
        statement_timeout (as `triage/handoff.py` bounds its own statements)
        reports `QueryCanceled`, not `LockNotAvailable`; W5's product
        assertion fails, and the test ends `HangGuardFired`: "a statement ran
        past the hang guard (statement_timeout 10s)", of a statement that ran
        250 ms. Main's W5 and round one's FAIL it at the product assertion.
        EXPECTED_FAILURE: #TBD-hang-guard-marks-product-timeouts, the hang guard's mark is set only by the witnesses' own statement_timeout, never by one the product sets
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_living_audience.py
        """
        with mock.patch.object(
                living_audience, "open_task",
                _park_write_under("SET LOCAL lock_timeout = 0",
                                  "SET LOCAL statement_timeout = '250ms'")):
            kind, text = _verdict(W5)
        self.assertEqual(kind, "fail",
                         f"a product's own 250 ms statement timeout was read "
                         f"as the witnesses' hang guard:\n{text}")

    @unittest.expectedFailure
    def test_c_W4_catches_a_ONCE_GUARD_READ_BEFORE_THE_LOCK_however_slow(
            self):
        """OPEN: on main before #886 as well. Round two makes a worker that
        yielded meet the once-only guard on a later pass, and so catches a
        guard that is gone, per worker, keyed wrong or checked after the
        write, at every speed. A guard that reads the stored digest BEFORE
        the record step takes the card (a check-then-act race: both workers
        read "nothing recorded" and both record) fails only when the two
        record steps overlap. When the first record step outlasts the
        second worker's 250 ms yield, the second retries alone, reads the
        first's digest and is refused, and W4 passes. Here `_observe` is the
        product's own, with only that read moved before the lock, and the
        first recorder holds its record step three yields long (an injected
        wait): W4 must still FAIL at "two workers recorded one delta twice".
        EXPECTED_FAILURE: #TBD-w4-record-race-by-speed, W4 makes the two record steps overlap whatever the first one costs, so a once-only guard read before the lock records twice
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_living_audience.py
        """
        source = textwrap.dedent(inspect.getsource(living_audience._observe))
        moves = (
            ("    # THE RECORD: one short transaction",
             "    with conn.cursor() as early_cur:\n"
             "        early_cur.execute(\n"
             "            \"SELECT living_delta_digest, living_delta_parked \"\n"
             "            \"FROM spine.notices WHERE tenant_id = %s AND \"\n"
             "            \"notice_id = %s\", (tenant_id, notice_id))\n"
             "        early = early_cur.fetchone()\n"
             "    # THE RECORD: one short transaction"),
            ("        stored, handled = cur.fetchone()\n",
             "        cur.fetchone()\n        stored, handled = early\n"))
        for old, new in moves:
            if source.count(old) != 1:
                raise RuntimeError(f"the product's record step no longer "
                                   f"reads as this attack expects: {old!r}")
            source = source.replace(old, new)
        space = dict(vars(living_audience))
        exec(compile(source, living_audience.__file__, "exec"), space)
        built = space["_observe"]
        # The module's own globals, so the witness's patches reach it.
        read_early = types.FunctionType(built.__code__, vars(living_audience),
                                        built.__name__)
        read_early.__kwdefaults__ = built.__kwdefaults__
        timeout = living_audience.RECORD_LOCK_TIMEOUT
        hold = 3 * (int(timeout[:-2]) / 1000 if timeout.endswith("ms")
                    else float(timeout.rstrip("s")))
        real_open, holder = living_audience.open_task, []

        def held(cur, **kwargs):
            if (threading.current_thread() is not threading.main_thread()
                    and not holder):
                holder.append(threading.get_ident())
                time.sleep(hold)                  # the injected wait
            return real_open(cur, **kwargs)

        with mock.patch.object(living_audience, "_observe", read_early), \
                mock.patch.object(living_audience, "open_task", held):
            kind, text = _verdict(W4)
        self.assertIn("recorded one delta twice", text,
                      f"W4 passed with the once-only guard read before the "
                      f"lock, the first record step {hold} s long: {kind}")


if __name__ == "__main__":
    unittest.main()
