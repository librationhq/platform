"""Attack round three on #847 (#502 slice 1). This round found no defect; the module holds one guard, NOT A FINDING.

Round two's A3 test (`test_sms_adapter_attack_r2.TheLinearityWitnessHoldsOnABusyRunner`) injected a 2.5x slowdown
into the wall clock while the larger size ran. The cure moved the timing witness to the thread's CPU clock and raised
the trickled family's allowance from 32 to 64, so that test now passes whichever clock the witness reads (16 x 2.5 =
40, under 64): it is vacuous. Measured: the witness with its clock swapped back to `time.perf_counter` passes every
test of the four modules.

The guard below replaces it. It stretches every wall clock of `time` (`perf_counter`, `monotonic`, `time`, and their
`_ns` forms) eightfold while the larger size of each timed family runs, and leaves the thread's CPU clock alone.
Eight times the idle ratio is beyond the allowance of every family (token about 29 against 16, blanks about 38
against 32, trickled about 128 against 64; spaces and tabs about 17 against 16). A witness that reads the
CPU clock, as the cure says, passes; one that reads any wall clock fails. No database, no socket. Fictional data only.
"""
import time
import unittest
from unittest import mock

from packages.spine.tests import test_sms_transport_parse as parse_tests

#: Eightfold: each family's idle ratio (the pull request's table, median and largest: spaces 2.06 and 2.21, tabs
#: 2.06 and 2.15, blanks 4.72 and 4.93, token 3.57 and 3.69, trickled 15.84 and 16.19) times eight is above its
#: allowance, so a witness that reads a wall clock fails, with the widest margins in the token, blanks and trickled
#: families. Measured with the clock swapped back: spaces 16.4 to 19.3, tabs 16.6 to 20.0, blanks 37.6 to 38.5,
#: token 28.8 to 29.9, trickled 125.
STRETCH = 8.0
_WALL = ("perf_counter", "monotonic", "time")


class _WallStretchedWhileTheLargerSizeRuns:
    """The `time` module the candidate's parse test reads: its wall clocks run `STRETCH` times fast while `busy` is
    set and at their own pace otherwise; every other name (the thread's CPU clock among them) is the real one."""

    def __init__(self):
        self.busy = False
        self._last = {name: getattr(time, name)() for name in _WALL}
        self._now = dict(self._last)

    def _read(self, name):
        real = getattr(time, name)()
        self._now[name] += (real - self._last[name]) * (STRETCH if self.busy else 1.0)
        self._last[name] = real
        return self._now[name]

    def perf_counter(self):
        return self._read("perf_counter")

    def monotonic(self):
        return self._read("monotonic")

    def time(self):
        return self._read("time")

    def perf_counter_ns(self):
        return int(self._read("perf_counter") * 1e9)

    def monotonic_ns(self):
        return int(self._read("monotonic") * 1e9)

    def time_ns(self):
        return int(self._read("time") * 1e9)

    def __getattr__(self, name):
        return getattr(time, name)


class TheTimingWitnessReadsNoWallClock(unittest.TestCase):
    def test_EVERY_timed_family_holds_when_the_wall_clock_runs_eightfold_during_the_larger_size(self):
        """NOT A FINDING: the guard that replaces round two's A3 test (see the module's docstring). It turns red
        under the mutant that swaps the witness's clock back to the wall clock, which every other test passes."""
        clock = _WallStretchedWhileTheLargerSizeRuns()
        real_cost = parse_tests.TheWorkIsLinear._cost
        measured = []

        def cost(case, steps):
            clock.busy = len(measured) % 2 == 1  # in each family the larger size is measured second
            measured.append(sum(len(data) for data, _ in steps if type(data) is bytes))  # the reply's bytes
            try:
                return real_cost(case, steps)
            finally:
                clock.busy = False

        families = sorted(parse_tests.TheWorkIsLinear.FAMILIES)
        failures = []
        with mock.patch.object(parse_tests, "time", clock), \
                mock.patch.object(parse_tests.TheWorkIsLinear, "_cost", cost):
            case = parse_tests.TheWorkIsLinear("test_a_WIDE_value_of_spaces")
            for family in families:
                build, size = parse_tests.TheWorkIsLinear.FAMILIES[family]
                try:
                    case.assertLinear(family, build, size)
                except AssertionError as exc:
                    failures.append(f"{family}: {exc}")
        self.assertEqual(failures, [], "a timing witness read a wall clock: other processes' time entered its ratio")
        # Not vacuous: every family measured both sizes through the stand-in, the larger second.
        self.assertEqual(len(measured), 2 * len(families))
        self.assertTrue(all(measured[i + 1] > measured[i] for i in range(0, len(measured), 2)))


if __name__ == "__main__":
    unittest.main()
