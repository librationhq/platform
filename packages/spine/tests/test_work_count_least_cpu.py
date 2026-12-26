"""`work_count.least_cpu`: time that a host takes from the machine does not turn a sound call red, and three calls do
not let a slow one pass. The clock is a stand-in; only the endless call uses CPU time."""
import unittest
from unittest import mock

from packages.spine.tests import work_count


class LeastCpuTests(unittest.TestCase):
    def least(self, costs, limit=8.0, **more):
        """`least_cpu` of a call that takes `costs[n]` seconds the n-th time: `(result, seconds, calls made)`."""
        now, made = [0.0], []

        def call():
            now[0] += costs[len(made)]
            made.append(len(made) + 1)
            return made[-1]

        with mock.patch.object(work_count.time, "thread_time", lambda: now[0]):
            result, seconds = work_count.least_cpu(call, limit, **more)
        return result, seconds, len(made)

    def test_a_sound_call_is_made_once(self):
        self.assertEqual(self.least([1.0]), (1, 1.0, 1))

    def test_stolen_time_in_one_call_or_in_two_does_not_count(self):
        self.assertEqual(self.least([11.0, 1.0]), (2, 1.0, 2))
        self.assertEqual(self.least([11.0, 9.0, 1.0]), (3, 1.0, 3))

    def test_a_slow_call_is_over_the_limit_after_three_and_no_more(self):
        self.assertEqual(self.least([9.0, 8.5, 9.0]), (2, 8.5, 3))
        self.assertEqual(self.least([8.0, 8.0, 8.0]), (1, 8.0, 3))

    def test_a_limit_of_nought_makes_all_three_calls(self):
        self.assertEqual(self.least([1.0, 11.0, 2.0], limit=0, alarm=15), (1, 1.0, 3))

    def test_the_time_can_be_read_out_of_the_result(self):
        answers = iter([("a", 3.0), ("b", 0.5)])
        self.assertEqual(work_count.least_cpu(lambda: next(answers), 2.0, seconds_of=lambda r: r[1]), (("b", 0.5), 0.5))

    def test_a_call_that_never_ends_is_ended_three_times_and_raises(self):
        made = []

        def endless():
            made.append(1)
            while True:
                pass

        with self.assertRaises(work_count.TooMuchCpu):
            work_count.least_cpu(endless, 0.02)
        self.assertEqual(len(made), 3)

    def test_a_call_ended_by_the_alarm_once_is_made_again(self):
        made = []

        def once_endless():
            made.append(1)
            while len(made) == 1:
                pass
            return "done"

        result, _ = work_count.least_cpu(once_endless, 0.5)
        self.assertEqual((result, len(made)), ("done", 2))

    def test_a_passed_count_of_work_is_raised_at_once(self):
        made = []

        def too_many_lines():
            made.append(1)
            raise work_count.TooMuchWork("more than 5 lines")

        with self.assertRaisesRegex(work_count.TooMuchWork, "5 lines"):
            work_count.least_cpu(too_many_lines, 1.0)
        self.assertEqual(len(made), 1)


if __name__ == "__main__":
    unittest.main()
