"""Tests of road/clocks.py under time that a host takes away from a virtual machine: the guest books it as CPU time of
the call that ran. No real time is measured here: the clock is one that only the work under test moves.
    python3 -I -B road/test_clocks.py"""
import os, sys, unittest
from unittest.mock import patch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import clocks  # noqa: E402


class AStolenCpu(unittest.TestCase):
    def check(self, cost, stolen):
        """`check_growth` of work that costs `cost(n)` on a text of 8,000, when the host takes `stolen(k, n)` more from
        a call on n characters after the k-th call on the whole text has begun."""
        now, wholes = [0.0], []

        def work(n):
            def call():
                if n == 8000:
                    wholes.append(n)
                now[0] += cost(n) + stolen(len(wholes), n)
            return call

        with patch.object(clocks.time, "thread_time", lambda: now[0]):
            clocks.check_growth(self, work, 8000, "work")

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
        self.check(lambda n: n * 1e-7, lambda k, n: 0.020 if n == 8000 and k <= clocks.ROUNDS else 0)

    def test_seconds_stolen_from_all_but_one_call_of_the_dearest_text_do_not_pass_the_ceiling(self):
        self.check(lambda n: n * 6e-6, lambda k, n: 2.0 if n == 8000 and k != 5 else 0)

    def test_time_stolen_from_first_calls_makes_no_linear_work_red(self):
        """The first calls on a text are few, so a stall may cover them all: neither a cheap nor the dearest text is red."""
        self.check(lambda n: n * 1e-7, lambda _k, n: 0.15 if 4000 < n < 8000 else 0)
        self.check(lambda n: n * 6e-6, lambda k, n: n * 3e-5 if n > 4000 and k <= 5 else 0)

    def test_quadratic_or_dear_work_stays_red_when_time_is_stolen(self):
        def burst(k, _n):
            return 0.002 if k % 3 == 1 else 0

        with self.assertRaisesRegex(AssertionError, "16 times the input takes 256 times the work"):
            self.check(lambda n: n * n * 1e-10, burst)
        with self.assertRaisesRegex(AssertionError, "seconds of CPU"):
            self.check(lambda n: n * 7e-5, burst)


class RememberedWork(unittest.TestCase):
    def check(self, cost):
        """Work that costs `cost(n)` the first time a text is seen, and nothing worth naming when it is seen again."""
        now, seen = [0.0], set()

        def work(n):
            def call():
                now[0] += 1e-7 * n if n in seen else cost(n)
                seen.add(n)
            return call

        with patch.object(clocks.time, "thread_time", lambda: now[0]):
            clocks.check_growth(self, work, 8000, "work")

    def test_the_first_call_on_a_text_is_held_to_both_limits(self):
        with self.assertRaisesRegex(AssertionError, "times the input takes"):
            self.check(lambda n: n * n * 5e-9)  # 0.32 s, below the ceiling
        with self.assertRaisesRegex(AssertionError, "seconds of CPU"):
            self.check(lambda n: n * 1e-4)  # 0.8 s, in proportion

    def test_remembering_an_answer_is_no_fault(self):
        self.check(lambda n: n * 3e-5)  # 0.24 s, in proportion: a piece that is remembered must not look cheap


if __name__ == "__main__":
    unittest.main()
