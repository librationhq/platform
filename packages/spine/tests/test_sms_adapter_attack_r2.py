"""Attack round two on #847 (#502 slice 1): the linearity witness on a busy runner, and the adapter's own area-code
gate.

Each test here is a finding: it fails on the candidate (BLOCKING) or is marked as an expected failure naming what it
waits for (OPEN). The provider is the candidate's own fake, in its own process. Every number is built at run time
from a three-digit area code and the fictional `555 0142`, so this file holds no telephone number.

No database. Fictional data only.
"""
import time
import unittest
from unittest import mock

from packages.spine.notify.provider import SendRefused
from packages.spine.tests import test_sms_transport_parse as parse_tests
from packages.spine.tests.test_sms_adapter import NOT_DIALABLE, _Case

#: How much slower than its own CPU time a loaded runner ran the LARGER size of the trickled family, while the
#: smaller size ran at its idle speed. Measured on the attacker's machine (10 cores; 6 copies under 8 CPU burners,
#: and 10 copies under 12): in the six failing runs the smaller size took 1.06 to 1.12 ms (1.06 idle) and the larger
#: 36 to 57 ms (16.4 idle), so 2.2x to 3.5x. Ten runs under the second load, read through the thread's CPU clock,
#: gave ratios of 14.1 to 22.7 (15.7 idle) where the wall clock gave 9.1 to 40.9.
SLOWDOWN = 2.5


class _BusierWhileTheLargerSizeRuns:
    """The `time` module the candidate's parse test reads, as a busy runner shows it to that test. Its
    `perf_counter` advances with this thread's CPU time, which a busy runner does not stretch (measured), times
    `SLOWDOWN` while `busy` is set, which is what a busy runner did to the wall clock (measured). Every other name
    is the real `time` module's."""

    def __init__(self, slowdown):
        self.slowdown, self.busy = slowdown, False
        self._cpu, self._now = time.thread_time(), 0.0

    def perf_counter(self):
        cpu = time.thread_time()
        self._now += (cpu - self._cpu) * (self.slowdown if self.busy else 1.0)
        self._cpu = cpu
        return self._now

    def __getattr__(self, name):
        return getattr(time, name)


class TheLinearityWitnessHoldsOnABusyRunner(unittest.TestCase):
    def test_the_TRICKLED_HEAD_witness_holds_when_the_runner_is_busier_while_the_larger_size_runs(self):
        """FINDING A3-LINEARITY-UNDER-LOAD (BLOCKING). `TheWorkIsLinear._cost`
        (`packages/spine/tests/test_sms_transport_parse.py:195`) times each size on the wall clock, and the trickled
        family (`:242`) allows 32-fold growth against an idle 15.5-fold: a margin of 2x. On a loaded machine the
        larger size's wall time grows while the smaller's does not, and the witness fails with no fault in the
        parser. Measured: 0 of 17 runs without CPU burners failed; 2 of 6 runs failed with 6 copies under 8
        burners (34x, 34x), and 4 of 10 with 10 copies under 12 burners (34x, 38x, 46x, 52x). The PR says "a busy machine slows both
        sizes alike and the ratio stays put". The hosted suite runs two processes per job beside a database.

        This test runs the candidate's own witness, unchanged, through the clock such a runner shows it: the larger
        size's measurement 2.5x slower than its CPU time, the smaller at its CPU time. A witness that measures the
        work, not the wall clock (the thread's CPU clock held the ratio at 14.1 to 22.7 under the same load), or one
        whose allowance covers the measured slowdown, passes. If a cure removes `_cost` or the wall clock, replace
        this test with one that injects the same slowdown into the cure's measurement."""
        clock = _BusierWhileTheLargerSizeRuns(SLOWDOWN)
        real_cost = parse_tests.TheWorkIsLinear._cost
        measured = []

        def cost(case, steps):
            clock.busy = len(measured) == 1  # the second size measured is the larger
            measured.append(len(steps))
            try:
                return real_cost(case, steps)
            finally:
                clock.busy = False

        name = "test_a_HEAD_that_arrives_ONE_BYTE_AT_A_TIME_is_scanned_once"
        case = parse_tests.TheWorkIsLinear(name)
        with mock.patch.object(parse_tests, "time", clock), \
                mock.patch.object(parse_tests.TheWorkIsLinear, "_cost", cost):
            try:
                getattr(case, name)()
            except AssertionError as exc:
                self.fail(f"the candidate's linearity witness failed on a busier runner, with no fault in the "
                          f"parser: {exc}")
        # Not vacuous: both sizes were measured, the larger second.
        self.assertEqual(len(measured), 2)
        self.assertGreater(measured[1], measured[0])


#: Non-geographic service area codes of the North American plan (general knowledge, not verified against the
#: numbering authority): none is a place, so none is covered by the reasoning that makes `555 0100` to `0199`
#: fictional in a geographic area code, exactly as the gate's own docstring says of the toll-free codes it refuses.
NON_GEOGRAPHIC = {
    "456": "inbound international carrier services",
    "500": "personal communications services",
    "521": "personal communications services",
    "533": "personal communications services",
    "600": "Canadian non-geographic services",
    "622": "Canadian non-geographic services",
    "700": "interexchange carrier services",
    "710": "United States government",
    "900": "premium-rate services",
}


def _number(area: str) -> str:
    return "+1" + area + "555" + "0142"


class TheAreaCodeGateKeepsItsOwnRule(_Case):
    @unittest.expectedFailure
    def test_a_NON_GEOGRAPHIC_service_area_code_is_refused_before_a_byte_as_toll_free_is(self):
        """EXPECTED_FAILURE: #TBD-nongeo-area, the adapter's area-code gate refuses the non-geographic service codes (456, 5XX, 600, 622, 700, 710, 900) on the ground it already gives for toll-free, or #550 establishes against the numbering authority that 555 0100 to 0199 is fictional under them.
        EXPECTED_FAILURE_PATH: packages/spine/notify/twilio_shape.py

        FINDING A2-NONGEO-AREA (OPEN: waits for a real provider, #550; nothing is wired). `_dialable_area`
        (`packages/spine/notify/twilio_shape.py:108`) refuses the toll-free codes because it is not established that the
        fictional hundred of the 555 exchange is reserved for fiction under them as under geographic codes, and says that
        admitting a code that is not dialable-and-fictional "would be the adapter's wall failing". The same is not
        established for the other non-geographic codes, and the gate admits every one of them, 900 (premium rate)
        included. The candidate's fake accepts them too, so the adapter returns an id for each."""
        fake = self.fake()
        admitted = []
        for area, kind in NON_GEOGRAPHIC.items():
            ref, exc, _ = self.send(self.adapter(fake.port), endpoint=_number(area))
            if not (type(exc) is SendRefused and str(exc) == NOT_DIALABLE):
                admitted.append(f"{area} ({kind}): {'an id' if exc is None else type(exc).__name__}")
        self.assertEqual(admitted, [], "non-geographic area codes the gate let through to the provider")
        self.assertEqual((fake.rows(), fake.connections()), ([], 0))


if __name__ == "__main__":
    unittest.main()
