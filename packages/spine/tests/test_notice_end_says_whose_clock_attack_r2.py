"""THE ATTACK ON #1042 (THE SEALED END OF A NOTICE SAYS WHOSE CLOCK ENDED IT),
the confirm round, by a reviewer who built none of it.

Round one's four findings are kept on this head: W1 and W2 are cured by
test_g and the whole-sentence reads, O2 by the failed read's own words, and
O1 still fails on its defect. On today's paths the change's code kept every
case I drove through the console's routes, the worker's beat and the export,
as the application's runtime role too. What its witnesses do not keep:

  W3  BLOCKING. No witness ends, in ONE sweep, a notice whose attribution
      was read and then a notice whose read fails. With the failed-read
      fallback taken from the sweep's previous answer instead of `_UNREAD`
      (`lifecycle.py::expire_due_notices`, its `except` arm), every test of
      the change's module passes, and an ordinary notice's sealed end reads
      "ops-lead chose this clock when authorizing this notice".

W3 runs the change's module whole, as the suite would (its own class, its
own database), with the break bound in THIS process on
`lifecycle._end_notice` (the call the sweep makes for each notice, looked up
at call time), and asserts that at least one of its tests fails; an error in
that run is never counted as a kill. Cured by a leg in
`test_notice_end_says_whose_clock.py`; this module then passes unchanged.

Every campus, seat, person and endpoint is fictional (`example.edu`,
`555-01xx`, the living campus's fictional seats).
"""
import re
import sys
import unittest
from unittest import mock

from packages.spine.notify import lifecycle
# The change's own witness module, run whole under the break. Imported as a
# module (never its class, which the loader would collect twice).
from packages.spine.tests import test_notice_end_says_whose_clock as witness

#: The sweeper's frame, as the change seals it.
_FRAME = re.compile(r"(the notice's own expiry \S+ passed — )(.+)"
                    r"(, and the sweeper enforces it)")


def _failed_read_keeps_the_last_answer(real):
    """W3's break: in one sweep, a notice whose attribution read failed is
    ended with the last answer that sweep read for an earlier notice (the
    fallback hoisted above the loop and no longer reset in the `except`
    arm), and with `_UNREAD` only when the sweep has read none yet. A sweep
    is one frame of `expire_due_notices`, held so it cannot be mistaken for
    the next one."""
    held = {"sweep": None, "last": None, "ends": 0, "kept": 0}

    def end_notice(conn, *args, **kw):
        m = _FRAME.fullmatch(kw.get("reason") or "")
        if kw.get("actor_ref") == "notify.expiry_sweeper" and m:
            sweep = sys._getframe(1)
            if held["sweep"] is not sweep:
                held["sweep"], held["last"] = sweep, None
            held["ends"] += 1
            if m.group(2) != lifecycle._UNREAD:
                held["last"] = m.group(2)
            elif held["last"] is not None:
                held["kept"] += 1
                kw["reason"] = m.group(1) + held["last"] + m.group(3)
        return real(conn, *args, **kw)
    return end_notice, held


class WitnessOfAFailedReadInOneSweep(unittest.TestCase):
    """W3: the change's witnesses, run whole under one break."""

    def test_W3_a_failed_read_after_a_good_one_is_not_credited_with_its_answer(
            self):
        """BLOCKING. Break: when `_whose_clock` fails for a notice, the
        sweep ends it with the answer it read for the previous notice of the
        same sweep (`whose = _UNREAD` hoisted above the loop and dropped from
        the `except` arm, two lines). test_f and the attack's O2 make every
        read of their sweep fail, so the fallback is never preceded by a
        good answer; test_g reads every notice of its sweep; nothing ends a
        notice whose read fails after a notice whose read held. With this
        break every test of the change's module stays green. FAULT:
        `packages/spine/tests/test_notice_end_says_whose_clock.py` (no such
        leg), guarding `packages/spine/notify/lifecycle.py`,
        `expire_due_notices` (its `except` arm, `whose = _UNREAD`), and the
        description's claims 4 and 5. TO A PERSON: run on this head with the
        break in `lifecycle.py`, a confession whose window `ops-lead` chose
        and an ordinary notice end in one sweep, the ordinary notice's read
        fails, and its sealed end, read by the operator and by a stranger
        verifying the export, says "ops-lead chose this clock when
        authorizing this notice": a named seat credited with a clock the
        dispatch seated, issue 1042's false sentence with a name in it.
        CURE: a leg that ends a notice whose read holds and then, in the
        same call of the organ, a notice whose read fails (a dispatching one
        would also witness the `dispatch_expired` arm), and reads that the
        second says "the sweeper could not read who set this clock"."""
        end_notice, held = _failed_read_keeps_the_last_answer(
            lifecycle._end_notice)
        try:
            with mock.patch.object(lifecycle, "_end_notice", end_notice):
                suite = unittest.defaultTestLoader.loadTestsFromModule(witness)
                result = unittest.TestResult()
                suite.run(result)
        finally:
            held["sweep"] = None
        failed = sorted(t.id().rsplit(".", 1)[1] for t, _tb in result.failures)
        errored = sorted(t.id() for t, _tb in result.errors)
        print(f"W3: the change's module ran {result.testsRun}; failures "
              f"{failed}; errors {errored}; sweep ends {held['ends']}; "
              f"answers kept across a failed read {held['kept']}", flush=True)
        self.assertEqual(errored, [], "W3: the change's module did not run "
                         "cleanly, so nothing here is a kill")
        self.assertGreaterEqual(result.testsRun, 7,
                                "W3: the change's module ran less")
        self.assertGreater(held["ends"], 0, "W3: the break was never "
                           "reached, so it proves nothing")
        self.assertTrue(failed, f"W3: every test of {witness.__name__} "
                        "passes with a failed read credited with the "
                        "sweep's previous answer, so nothing witnesses it")


if __name__ == "__main__":
    unittest.main()
