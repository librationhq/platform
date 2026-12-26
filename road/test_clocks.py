"""Tests of road/clocks.py under time that a host takes away from a virtual machine: the guest books it as CPU time of
the call that ran. No real time is measured here: the clock is one that only the work under test moves.
    python3 -I -B road/test_clocks.py"""
import os, sys, unittest
from unittest.mock import patch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import clocks  # noqa: E402


class AStolenCpu(unittest.TestCase):
    def check(self, cost, stolen, size=8000):
        """`check_growth` of work that costs `cost(n)`, when the host takes `stolen(i, n)` more in the i-th call."""
        now, calls = [0.0], []

        def work(n):
            def call():
                calls.append(n)
                now[0] += cost(n) + stolen(len(calls), n)
            return call

        with patch.object(clocks.time, "thread_time", lambda: now[0]):
            clocks.check_growth(self, work, size, "work")

    def test_a_stall_that_the_guest_books_as_cpu_makes_no_linear_work_red(self):
        now, wholes = [0.0], []

        def work(n):
            def call():
                if n == 8000:
                    wholes.append(n)
                stolen = 6 if len(wholes) <= 5 and not (len(wholes) == 5 and n != 8000) else 1
                now[0] += n * 1e-7 * stolen  # in proportion to n, always
            return call

        with patch.object(clocks.time, "thread_time", lambda: now[0]):
            clocks.check_growth(self, work, 8000, "work in proportion to its input")

    def test_time_stolen_from_each_of_the_first_rounds_does_not_use_up_the_rounds_that_would_show_it(self):
        """As measured in a virtual machine, where each round of a text of 0.8 ms was booked with some 20 ms."""
        whole = []
        self.check(lambda n: n * 1e-7,
                   lambda i, n: 0.020 if n == 8000 and (whole.append(i) or len(whole) <= clocks.ROUNDS) else 0)

    def test_seconds_stolen_from_all_but_one_call_of_the_dearest_text_do_not_pass_the_ceiling(self):
        whole = []
        self.check(lambda n: n * 6e-6, lambda i, n: 2.0 if n == 8000 and (whole.append(i) or len(whole) != 5) else 0)

    def test_quadratic_or_dear_work_stays_red_when_time_is_stolen(self):
        def burst(i, _n):
            return 0.002 if i % 40 < 10 else 0

        with self.assertRaisesRegex(AssertionError, "16 times the input takes 256 times the work"):
            self.check(lambda n: n * n * 1e-10, burst)
        with self.assertRaisesRegex(AssertionError, "seconds of CPU"):
            self.check(lambda n: n * 7e-5, burst)


if __name__ == "__main__":
    unittest.main()
