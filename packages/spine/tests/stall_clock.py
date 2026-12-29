"""A short limit on the wall for a refusal or a scan that only computes, in the thread that asks.

    start = marks()
    ... the call ...
    self.assertLess(seconds_since(start), LIMIT)

A thread pushed off the CPU for a moment is no fault of the product. The one exception below takes that out, and only
where the system says so; everywhere else this is the wall clock, also for a process that was stopped and continued.
"""
import resource
import time


def marks():
    """The wall clock, this thread's CPU seconds, and how often it gave the CPU up by itself (None where the system does not say)."""
    thread = getattr(resource, "RUSAGE_THREAD", None)
    return (time.perf_counter(), time.thread_time(),
            None if thread is None else resource.getrusage(thread).ru_nvcsw)


def waits_are_counted():
    """Whether this system's count can be trusted: a short sleep has to move it. Where it stands still, every wait would pass."""
    before = marks()[2]
    time.sleep(0.001)
    return before is not None and marks()[2] > before


def seconds_since(start):
    """Seconds on the wall since `start`, with one exception: where the thread never gave the CPU up by itself, the machine
    took the rest, and its CPU seconds are the answer. A wait that sleeps or blocks gives the CPU up and counts in full. A
    loop that only asks again and again does not: with a CPU to itself its seconds are CPU seconds, on a shared one it can pass."""
    wall, cpu, gave_up = (None if b is None else b - a for a, b in zip(start, marks()))
    return cpu if gave_up == 0 and waits_are_counted() else wall
