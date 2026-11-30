"""THE ATTACK ON #1042 (THE SEALED END OF A NOTICE SAYS WHOSE CLOCK ENDED IT),
round one, by a reviewer who built none of it.

Driven through the console's approve route, the worker's beat with its send
clock passed in, the lifecycle organ's own function with its clock passed in,
and the console's export (the bundle a stranger verifies). On today's paths
the change's code kept every case I ran: an ordinary notice's end credits the
dispatch, a confession's end names the seat that chose its window, a moved
clock is credited to nobody, and the mark the readers key on is unchanged.
What it does not keep:

  W1  BLOCKING. No witness ends two notices with different setters in ONE
      sweep. With the attribution read once per sweep and reused for every
      later notice (`lifecycle.py::expire_due_notices`), every test of the
      change's module passes.
  W2  BLOCKING. The C1 witnesses (test_a, test_b) reject only the old
      literal. With the dispatch's sentence saying a named human chose the
      clock (`lifecycle.py::_whose_clock`), every test of the change's
      module passes.
  O1  OPEN. A held row the dispatch's clock ended still says, from the
      release's epoch refusal, that a named human set that clock, beside the
      end's words that no human chose it (`dispatch.py`, `send.py`; on main
      before this change, and untouched by it).
  O2  OPEN. When the attribution cannot be read, the end seals "the record
      does not show who set this clock" while the record's own
      `notice.dispatched` shows exactly that instant (`lifecycle.py`).

W1 and W2 run the change's module whole, as the suite would (its own class,
its own database), with one break bound in THIS process, and assert that at
least one of its tests fails; an error in that run is never counted as a
kill. Each is cured by a leg in `test_notice_end_says_whose_clock.py`; this
module then passes unchanged. O1 and O2 build their state through the same
doors and hold it by construction (a send clock passed in eight days back; a
read made to fail), never by the machine's speed.

Every campus, seat, person and endpoint is fictional (`example.edu`,
`555-01xx`, the living campus's fictional seats).
"""
import os
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from unittest import mock

import psycopg

from packages.spine import worker
from packages.spine.notify import lifecycle
from packages.spine.tests import db_util
from packages.spine.tests import test_living_loop as loop
from packages.spine.tests.local_tsa import _generate_local_tsa
# The change's own witness module, run whole under each break. Imported as a
# module (never its class, which the loader would collect twice).
from packages.spine.tests import test_notice_end_says_whose_clock as witness

T1 = loop.T1
A = loop.SEAT


class EndedRowsSayWhoseClock(unittest.TestCase):
    """O1 and O2, each through the change's own doors."""
    _understanding = loop.LivingLoop._understanding
    _report = loop.LivingLoop._report
    _notice_of = loop.LivingLoop._notice_of
    _sign_in = loop.LivingLoop._sign_in
    _beat = loop.LivingLoop._beat
    _work_orders_of = loop.LivingLoop._work_orders_of
    _tuple_of = loop.LivingLoop._tuple_of
    _to_the_gate = loop.LivingLoop._to_the_gate
    _close_the_circuit = loop.LivingLoop._close_the_circuit
    _db_now = witness.NoticeEndSaysWhoseClock._db_now
    _send_beat = witness.NoticeEndSaysWhoseClock._send_beat
    _approved = witness.NoticeEndSaysWhoseClock._approved
    _state_and_expiry = witness.NoticeEndSaysWhoseClock._state_and_expiry
    _end_on = witness.NoticeEndSaysWhoseClock._end_on
    _sealed_end = witness.NoticeEndSaysWhoseClock._sealed_end
    _withdrawn = witness.NoticeEndSaysWhoseClock._withdrawn

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        loop.prepare_living_campus(cls)
        cls.tsa = tempfile.mkdtemp(prefix="libration-1042-attack-tsa-")
        _generate_local_tsa(cls.tsa)
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": cls.tsa})
        cls.sign = staticmethod(sign)
        with open(os.path.join(cls.tsa, "ca.crt"), "rb") as f:
            cls.ca = f.read()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tsa, True)
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        self._close_the_circuit()

    @unittest.expectedFailure
    def test_O1_a_row_the_dispatch_clock_ended_does_not_say_a_named_human_set_it(
            self):
        """OPEN. An ordinary notice approved through the console's route is
        dispatched on a send clock eight days back (the change's own test_a
        construction), so the clock the dispatch seats (send clock plus 7
        days) has passed. In that same beat the release re-verifies the held
        rows' epoch, `dispatch.py::verify_hold_epoch` refuses on the passed
        clock with "a held row does not outlive the clock a named human set
        on the notice it belongs to", and `send.py::release_deferred` writes
        that onto every queued row. The next beat ends the notice and appends
        the change's true words. Every withdrawn row then reads both "the
        clock a named human set" and "the dispatch set this clock ... no
        human chose it". TO A PERSON: whoever reads the row (today a machine
        reader; PR 1016's classified read is next) is told a named human set
        a clock no human set: issue 1042's false sentence, on the rows it
        names. On main before this change too, and outside its paths, so
        OPEN. Fixture assertions say "fixture:".
        EXPECTED_FAILURE: no issue found: a held row's release refusal on a passed clock names no human for a clock the dispatch seated (#1042's remnant outside lifecycle.py)
        EXPECTED_FAILURE_PATH: packages/spine/notify/dispatch.py
        EXPECTED_FAILURE_PATH: packages/spine/notify/send.py
        """
        card, notice = self._approved(
            "The Loop Hall service lift stopped with its doors open.")
        first = self._send_beat(self._db_now() - timedelta(days=8))
        refused = [r for r in first["dispatch"].get("released", [])
                   if str(r.get("notice_id")) == str(notice)
                   and "epoch_refused" in r]
        self.assertTrue(refused, "fixture: the release did not refuse this "
                                 f"notice on its clock: {first['dispatch']}")
        ended = self._send_beat(self._db_now())
        self.assertEqual(ended["lifecycle"].get("dispatch_expired"), 1,
                         f"fixture: {ended['lifecycle']}")
        reason = self._sealed_end(card, notice)["reason"]
        self.assertIn("no human chose it", reason,
                      "fixture: the end does not credit the dispatch")
        rows = self._withdrawn(notice)
        self.assertTrue(rows, "fixture: the end withdrew no row")
        for detail in rows:
            self.assertTrue(detail.endswith(reason),
                            f"fixture: the row lacks the end's reason: "
                            f"{detail!r}")
            self.assertNotRegex(
                detail, r"\bhuman set\b",
                "a row the dispatch's clock ended says a named human set "
                f"that clock, beside the end's 'no human chose it': {detail!r}")

    @unittest.expectedFailure
    def test_O2_a_failed_read_does_not_seal_that_the_record_lacks_what_it_holds(
            self):
        """OPEN. An ordinary notice dispatches and activates on the present
        send clock; its clock is the dispatch's, sealed with that instant in
        `notice.dispatched`. The attribution read then fails (a statement
        cancelled, bound on `_whose_clock`, the one seam it has, as the
        change's test_f binds it). The change ends the notice, as it says,
        but `expire_due_notices` seals `_UNATTRIBUTED`, "the record does not
        show who set this clock", the words it also seals when the record
        truly shows no setter. TO A PERSON: the verifier reading the export
        finds the end asserting that the record does not show who set the
        clock, while the same export's `notice.dispatched` shows the dispatch
        set exactly that instant: a sealed sentence untrue of the record it
        sits in. Only when the read fails (a condition the change handles but
        nothing makes happen today), and main sealed a false sentence on every
        end, so OPEN. Fixture assertions say "fixture:".
        EXPECTED_FAILURE: no issue found: an end whose attribution could not be read seals that it could not be read, never that the record does not show who set a clock the record's notice.dispatched shows
        EXPECTED_FAILURE_PATH: packages/spine/notify/lifecycle.py
        """
        card, notice = self._approved(
            "The Loop Hall dryer room smells of burning.")
        self._send_beat(self._db_now())
        state, expiry = self._state_and_expiry(notice)
        self.assertEqual(state, "notice_active", "fixture: not active")
        cancelled = psycopg.errors.QueryCanceled(
            "canceling statement due to statement timeout (fictional)")
        with mock.patch.object(lifecycle, "_whose_clock",
                               side_effect=cancelled):
            with self.assertLogs(lifecycle._LOG, "ERROR"):
                ended = self._end_on(expiry + timedelta(seconds=1))
        self.assertEqual(len(ended), 1, "fixture: the notice did not end")
        self._sign_in(A)
        r = self.client.get(f"/api/console/cards/{card}/export")
        self.assertEqual(r.status_code, 200, "fixture: " + r.text[:300])
        [dispatched] = [e for e in r.json()["events"]
                        if e["literal"] == "notice.dispatched"
                        and e["payload"]["notice_id"] == notice]
        self.assertEqual(datetime.fromisoformat(dispatched["payload"]["expiry"]),
                         expiry, "fixture: the record does not show the "
                                 "dispatch set this clock")
        reason = self._sealed_end(card, notice)["reason"]
        self.assertNotIn(
            "the record does not show who set this clock", reason,
            "the end seals that the record does not show who set its clock; "
            "the same export's notice.dispatched sealed this very instant")


def _once_per_sweep(real):
    """W1's break: the first attribution a sweep reads is reused for every
    later notice of that sweep (the read hoisted out of the per-notice loop).
    A sweep is one frame of `expire_due_notices`, held so it cannot be
    mistaken for the next one."""
    held = {"sweep": None, "whose": None, "reused": 0}

    def whose_clock(conn, tenant_id, notice_id, expiry):
        sweep = sys._getframe(1)
        if held["sweep"] is not sweep:
            held["sweep"] = sweep
            held["whose"] = real(conn, tenant_id, notice_id, expiry)
        else:
            held["reused"] += 1
        return held["whose"]
    return whose_clock, held


def _claims_a_human(real):
    """W2's break: the dispatch's sentence says a named human chose it."""
    calls = []

    def whose_clock(*args):
        calls.append(args[2])
        return real(*args).replace("no human chose it",
                                   "a named human chose it")
    return whose_clock, calls


class WitnessesOfWhoseClock(unittest.TestCase):
    """W1 and W2: the change's witnesses, run whole under one break each."""

    def _kills(self, finding, patcher):
        with patcher:
            suite = unittest.defaultTestLoader.loadTestsFromModule(witness)
            result = unittest.TestResult()
            suite.run(result)
        failed = sorted(t.id().rsplit(".", 1)[1] for t, _tb in result.failures)
        errored = sorted(t.id() for t, _tb in result.errors)
        print(f"{finding}: the change's module ran {result.testsRun}; "
              f"failures {failed}; errors {errored}", flush=True)
        self.assertEqual(errored, [], f"{finding}: the change's module did "
                         "not run cleanly, so nothing here is a kill")
        self.assertGreaterEqual(result.testsRun, 6,
                                f"{finding}: the change's module ran less")
        self.assertTrue(failed, f"{finding}: every test of "
                        f"{witness.__name__} passes with this rule broken, "
                        "so nothing witnesses it")

    def test_W1_each_notice_of_one_sweep_is_credited_to_its_own_setter(self):
        """BLOCKING. Break: `expire_due_notices` reads whose clock it was
        once per sweep and reuses that answer for every later notice the
        sweep ends (the read hoisted out of its per-notice loop). No test of
        the change ends two notices with different setters in one sweep, so
        none sees it. FAULT:
        `packages/spine/tests/test_notice_end_says_whose_clock.py` (no such
        leg), guarding `packages/spine/notify/lifecycle.py`,
        `expire_due_notices` (its per-notice `_whose_clock` call). TO A
        PERSON: when a confession whose window a seat chose and an ordinary
        notice end in the same sweep (any beat after an outage, or two clocks
        that pass between two beats), the ordinary notice's sealed end, read
        by the operator and by a stranger verifying the export, says that
        seat chose a clock the dispatch seated: issue 1042's false sentence,
        now with a named seat in it (in the other order, the confession's end
        says no human chose the window its seat chose). With this break every
        one of the
        change's tests stays green (C2 is the change's own failure mode).
        CURE: a leg that ends a confession (its window first) and an
        ordinary notice in one call of the organ and reads each end's
        reason."""
        whose_clock, held = _once_per_sweep(lifecycle._whose_clock)
        try:
            self._kills("W1", mock.patch.object(lifecycle, "_whose_clock",
                                                whose_clock))
            self.assertIsNotNone(held["sweep"], "W1: the break was never "
                                 "reached, so it proves nothing")
        finally:
            held["sweep"] = None

    def test_W2_the_dispatch_clock_end_claims_no_human_in_any_words(self):
        """BLOCKING. Break: the dispatch's sentence reads "the dispatch set
        this clock by its own rule (its send clock plus 7 days); a named
        human chose it" (`_whose_clock`'s negation turned). The change's C1
        is "the end of a clock the dispatch seated says a human set it", and
        its witnesses, test_a and test_b, reject only the old literal "a
        human set this clock" and require "the dispatch set this clock"; the
        broken sentence keeps both. FAULT:
        `packages/spine/tests/test_notice_end_says_whose_clock.py`, test_a
        and test_b, guarding `packages/spine/notify/lifecycle.py`,
        `_whose_clock` (the dispatch arm's return). TO A PERSON: the sealed
        end of every ordinary notice tells the operator and the stranger
        that a named human chose a clock the dispatch seated, the defect
        this change exists to cure, and every one of the change's tests
        stays green. CURE: test_a and test_b hold the end's attribution to
        the dispatch's whole sentence (or at least require "no human chose
        it" and refuse any other human's act)."""
        whose_clock, calls = _claims_a_human(lifecycle._whose_clock)
        self._kills("W2", mock.patch.object(lifecycle, "_whose_clock",
                                            whose_clock))
        self.assertTrue(calls, "W2: the break was never reached, so it "
                               "proves nothing")


if __name__ == "__main__":
    unittest.main()
