"""Bounds on the WORK of a call, for tests that guard against an input whose cost explodes.

A clock on the wall also counts the wait for a CPU, so a busy machine turns it red; a count is the same on every
machine. Each counter raises `TooMuchWork` from inside the call once its limit is passed, so a broken product goes red
at once and never hangs. It is a BaseException, so that neither an `except Exception` in the product nor an
`assertRaises(ValueError)` in a test can take it for a refusal.

Limits: only the calling thread is counted, and `calls` and `lines` do not see how long one C call (a regex, a
`str.translate`) takes. A test whose risk is inside such a call needs CPU time as well."""
import contextlib
import signal
import sys
import time
from unittest import mock


class TooMuchWork(BaseException):
    """The call did more work than the test allows."""


class TooMuchCpu(TooMuchWork):
    """`cpu_alarm` ended the block."""


class Meter:
    def __init__(self, what, limit):
        self.what, self.limit, self.count = what, limit, 0

    def add(self):
        self.count += 1
        if self.count > self.limit:
            raise TooMuchWork(f"more than {self.limit} {self.what}")


@contextlib.contextmanager
def calls_of(owner, name, limit):
    """Count the calls of the module's own function `name` (its recursive calls too: they look the name up)."""
    real, meter = getattr(owner, name), Meter(f"calls of {name}", limit)

    def counted(*args, **kwargs):
        meter.add()
        return real(*args, **kwargs)

    with mock.patch.object(owner, name, counted):
        yield meter


@contextlib.contextmanager
def calls(limit):
    """Count every call, of Python and of C functions, made in the block."""
    meter, before = Meter("calls", limit), sys.getprofile()

    def on_event(_frame, event, _arg):
        if event in ("call", "c_call"):
            meter.add()

    sys.setprofile(on_event)
    try:
        yield meter
    finally:
        sys.setprofile(before)


@contextlib.contextmanager
def lines(limit):
    """Count every line of Python run by the functions that the block calls."""
    meter, before = Meter("lines", limit), sys.gettrace()

    def on_event(_frame, event, _arg):
        if event == "line":
            meter.add()
        return on_event

    sys.settrace(on_event)
    try:
        yield meter
    finally:
        sys.settrace(before)


@contextlib.contextmanager
def cpu_alarm(seconds):
    """End a block that never comes back: raise `TooMuchWork` after `seconds` of this process's own CPU time.

    A process that waits for a CPU uses none, so a busy machine cannot set it off. For the same reason it does not end
    a block that SLEEPS or waits for a lock: use it only around code that computes. Any long C call is ended when it
    returns; the `re` module looks for signals every few thousand steps, so a regex that explodes is ended as well, but
    late on a long text (a limit of 1 s and 3,000,000 characters: after 11 s on macOS, 36 s on Linux, as SIGALRM).
    Main thread only, as every Python signal handler. Do not nest, inside `least_cpu` neither: the inner one ends the
    outer one."""
    def on_alarm(_signum, _frame):
        raise TooMuchCpu(f"more than {seconds} s of CPU")

    before = signal.signal(signal.SIGPROF, on_alarm)
    try:
        signal.setitimer(signal.ITIMER_PROF, seconds)
        yield
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, before)


def least_cpu(call, limit, *, alarm=None, seconds_of=None):
    """`(what call() returned, the CPU seconds it took)`: the LEAST of up to three calls. The second and the third are
    made only when none before took less than `limit`, so a sound call is made once.

    A virtual machine books time that its host takes away as CPU time of the thread that ran, so CPU time alone still
    turns a sound call red on a busy host. That only ever adds: one call below the limit is the right answer, and a
    call that is really too slow is over the limit all three times. The caller still compares the seconds with its limit.

    Each call has its own `cpu_alarm`, at `alarm` seconds or at twice the limit, so a call that never ends costs at
    most three alarms. A call that the alarm ended counts as one over the limit; if all three end so, `TooMuchCpu` is
    raised. Any other error, a passed count of work among them, is raised at once.

    `call` must do the whole work each time: empty the product's caches in it, or the second call is quick for the
    wrong reason. `seconds_of(result)` reads the time out of the result, for work done in another thread or process;
    then there is no alarm. A `limit` of 0 makes all three calls (give `alarm`): for a time that is itself a limit,
    where stolen time would hide a slow product."""
    best = ended = None
    for _ in range(3):
        if seconds_of is not None:
            result = call()
            seconds = seconds_of(result)
        else:
            began = time.thread_time()
            try:
                with cpu_alarm(alarm or 2 * limit):
                    result = call()
            except TooMuchCpu as late:
                ended = late
                continue
            seconds = time.thread_time() - began
        if best is None or seconds < best[1]:
            best = result, seconds
        if seconds < limit:
            break
    if best is None:
        raise ended
    return best
