"""Model calls on a clock the test moves.

`run_pipeline` starts one thread per step and one collector waits for them against budgets of seconds. A test that
lets those seconds pass for real is slow, and it goes red when the machine, not the product, is late. Here the
product keeps its threads, its collector and its database. Only its clock is replaced: it moves when every call has
finished or is parked in `sleep`, and then goes straight to whatever comes next.

    with SteppedCalls() as clock:
        def call(step, prompt, on_progress):
            clock.sleep(2.0)            # two seconds of the pass, none of ours
            return answer
        clock.at(4.4, look_at_the_card)  # runs when the pass is 4.4 s old
        run_pipeline(...)
        clock.elapsed                    # how long the pass took, exactly

The product's own work: a `time.sleep` in the collecting thread moves the clock too, `statements` lists what the pass
sends, so that a test can hold the number, and `computed` is the CPU time that the pass has used itself. That time does
not move the clock. A test of a promise in seconds adds it to the clock; for every other one the block fails at its end
when the pass computed for `COMPUTES_AT_MOST` or longer. Not seen: a statement that the database takes long for, and
a wait for a lock.
"""
import contextlib
import heapq
import itertools
import sys
import threading
import time
from unittest import mock

from packages.spine.tests.own_work import called_by_the_product, noted_statements
from packages.spine.understand import pipeline

#: Ends a hang and proves nothing: how long a call may run for real without finishing or parking.
HANG_SECONDS = 60.0
#: How often the pass may read the clock between two waits. A few readings per call is what it needs; a collector that
#: never waits reads it for ever, and the clock, which only waiting moves, would never end it.
READINGS = 10_000
#: The most CPU time one pass may use itself: half a second is what AC-5 leaves between the card's deadline and the
#: operator (measured for a whole pass: 0.016 s at most, on a machine under heavy load).
COMPUTES_AT_MOST = 0.5


class CallsEnded(BaseException):
    """Raised in a call that is still parked when the test is over, so that no thread outlives it."""


class _Over:
    """The real module, with some of its names replaced."""

    def __init__(self, module, **names):
        self.__dict__.update(names, _module=module)

    def __getattr__(self, name):
        return getattr(self._module, name)


class _Wake:
    """The event a round's collector waits on. Waiting is what moves the clock."""

    def __init__(self, clock):
        self._clock, self._set = clock, False

    def set(self):
        self._set = True

    def clear(self):
        self._set = False

    def is_set(self):
        return self._set

    def wait(self, timeout=None):
        return self._clock._run_until(self, timeout)


class SteppedCalls:
    def __init__(self, computes_at_most=COMPUTES_AT_MOST):
        self._computes_at_most = computes_at_most
        self._start = self._now = 0.0
        self._turn = threading.Condition()
        self._running = self._readings = 0
        self._closed = False
        self._cpu, self._marks = 0.0, {}   # booked so far; each product thread's own CPU time when it last took over
        self._order = itertools.count()
        self._agenda = []               # (when, order, a parked call's gate or a test's act)
        self._noted = contextlib.ExitStack()

    @property
    def elapsed(self):
        return round(self._now - self._start, 6)

    @property
    def computed(self):
        """The CPU seconds that the pass has used so far: in the collecting thread and in the threads of its calls,
        without what this clock and the test's own acts use."""
        return self._cpu

    def _takes_over(self):
        self._marks[threading.get_ident()] = time.thread_time()

    def _hands_over(self):
        with self._turn:
            self._cpu += time.thread_time() - self._marks.pop(threading.get_ident())

    def monotonic(self):
        self._readings += 1
        if self._readings > READINGS:
            raise AssertionError(f"the clock was read {READINGS} times without one wait: the collector spins")
        return self._now

    def wake(self):
        return _Wake(self)

    def at(self, seconds, act):
        """Run `act` in the collecting thread when the clock is `seconds` old."""
        self._plan(self._start + seconds, act)

    def sleep(self, seconds):
        """For a call's thread: let `seconds` of the product's time pass."""
        gate = threading.Event()
        self._hands_over()
        with self._turn:
            if self._closed:
                self._takes_over()
                raise CallsEnded()
            self._plan(self._now + seconds, gate)
            self._running -= 1
            self._turn.notify_all()
        gate.wait()
        self._takes_over()
        if self._closed:
            raise CallsEnded()

    def hang(self):
        """For a call's thread: never answer."""
        self.sleep(float("inf"))

    def statements(self, conn):
        """A list that fills with `(age of the pass, text)` for each statement `conn` sends until this clock ends."""
        sent = []
        self._noted.enter_context(noted_statements(conn, lambda text: sent.append((self.elapsed, text))))
        return sent

    def _product_sleep(self, seconds):
        """`time.sleep`, wherever the product calls it: in the collecting thread it costs the pass its seconds."""
        if threading.get_ident() == self._collector and called_by_the_product(sys._getframe(1)):
            self._run_until(None, seconds)
        else:
            self._real_sleep(seconds)

    def _plan(self, when, what):
        heapq.heappush(self._agenda, (when, next(self._order), what))

    def _settle(self):
        with self._turn:
            if not self._turn.wait_for(lambda: self._running == 0, HANG_SECONDS):
                raise AssertionError(f"{self._running} model call(s) neither finished nor parked in the stepped "
                                     f"clock's sleep within {HANG_SECONDS:.0f} s")

    def _run_until(self, wake, timeout):
        self._hands_over()
        try:
            return self._move_until(wake, timeout)
        finally:
            self._takes_over()

    def _move_until(self, wake, timeout):
        self._readings = 0
        limit = float("inf") if timeout is None else self._now + timeout
        while True:
            self._settle()
            if wake is not None and wake.is_set():
                return True
            if not self._agenda or self._agenda[0][0] > limit:
                if limit == float("inf"):
                    raise AssertionError("the collector waits without a limit for calls that never answer")
                self._now = limit
                return False
            when, _, what = heapq.heappop(self._agenda)
            self._now = max(self._now, when)
            if isinstance(what, threading.Event):
                with self._turn:
                    self._running += 1
                what.set()
            else:
                what()

    def __enter__(self):
        spawn, run_step = pipeline._spawn, pipeline._run_step

        def started(delta):
            with self._turn:
                self._running += delta
                self._turn.notify_all()

        def counted_spawn(*args):
            started(1)
            try:
                spawn(*args)
            except BaseException:
                started(-1)
                raise

        def counted_run_step(*args):
            self._takes_over()
            try:
                run_step(*args)
            finally:
                self._hands_over()
                started(-1)

        self._collector, self._real_sleep = threading.get_ident(), time.sleep
        self._sleep = mock.patch.object(time, "sleep", self._product_sleep)
        self._patch = mock.patch.multiple(
            pipeline, _spawn=counted_spawn, _run_step=counted_run_step,
            time=_Over(time, monotonic=self.monotonic), threading=_Over(threading, Event=self.wake))
        self._patch.start()
        self._sleep.start()
        self._takes_over()
        return self

    def __exit__(self, *exc):
        self._hands_over()
        with self._turn:
            self._closed = True
            for _, _, what in self._agenda:
                if isinstance(what, threading.Event):
                    self._running += 1
                    what.set()
            self._agenda.clear()
        try:
            self._settle()
        finally:
            self._sleep.stop()
            self._patch.stop()
            self._noted.close()
        if exc == (None, None, None) and self.computed >= self._computes_at_most:
            raise AssertionError(f"the pass computed for {self.computed:.2f} s of CPU, which its clock does not feel: "
                                 f"{self._computes_at_most} s is all that a card's five seconds leave")
