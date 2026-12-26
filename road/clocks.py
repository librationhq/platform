"""road/clocks.py: what a test under road/ uses in place of a limit on the machine's own clock. A runner that is
busy, or stands still for seconds, changes none of these answers. Tests import it; no check does."""
import contextlib, os, signal, tempfile, time
from unittest.mock import patch

_STEPPED = """\
import signal, time
signal.alarm(240)  # ends a child that waits for ever on a clock that stands; no answer depends on it
_now = [0.0]
def _sleep(seconds):
    _now[0] += seconds
time.monotonic = lambda: _now[0]
time.sleep = _sleep
"""


@contextlib.contextmanager
def stepped_worker():
    """Every Python process started inside this block (without -I) has a clock of its own that only `time.sleep`
    moves, at once: a fixture that sleeps 2 s is measured as exactly 2.0 s, and one that does not as exactly 0.0.
    The clock is in the child because the measurement is: a clock patched in this process would not reach it. Not for
    a child that itself waits for something real with a time limit."""
    with tempfile.TemporaryDirectory(prefix="stepped-clock-") as folder:
        with open(os.path.join(folder, "sitecustomize.py"), "w", encoding="utf-8") as fh:
            fh.write(_STEPPED)
        path = os.pathsep.join(p for p in (folder, os.environ.get("PYTHONPATH")) if p)
        with patch.dict(os.environ, PYTHONPATH=path):
            yield


class TooMuchWork(BaseException):
    """Not an Exception, so that no `except Exception` of the product and no assertRaises takes it for a refusal."""


@contextlib.contextmanager
def cpu_alarm(seconds):
    """End a computation that would never come back: raise TooMuchWork after `seconds` of this process's own CPU.
    It proves nothing by itself, it makes an endless product red and not a job that hangs. Waiting for a CPU uses
    none, so a busy machine does not set it off; what sleeps is not ended. A long call in C is ended when it returns,
    a search of `re` after some thousand steps. Main thread only."""
    def on_alarm(_signum, _frame):
        raise TooMuchWork(f"ended after {seconds} s of CPU")

    before = signal.signal(signal.SIGPROF, on_alarm)
    try:
        signal.setitimer(signal.ITIMER_PROF, seconds)
        yield
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, before)


PIECES, ROUNDS = 16, 5
GROWS = 4.0  # the limit of `grown`: work in proportion reads about 1 or less, quadratic work up to PIECES
CPU = 0.5  # the limit of `seconds`: the dearest text in use costs 0.045 s on a machine with a load of 137
ENDS = 10  # seconds of CPU for all rounds of one text, 19 times what the dearest takes; more is no result but an end


def growth(work, size):
    """-> (grown, seconds). `work(n)` makes a call on an input of size n; only the call is timed. `grown` is how much
    more CPU `work(size)()` takes than the same amount of input in PIECES pieces, `work(size // PIECES)()`: in proportion
    to its input at most about 1 (the pieces also pay the fixed cost PIECES times), quadratic PIECES. `seconds` is what
    the whole takes. Both sides do the same work, in turns, in this one thread, and the least of ROUNDS counts: a slow
    or shared CPU slows both, and a stall is no CPU time. What waits, or works elsewhere, is not seen here."""
    whole, piece = work(size), work(size // PIECES)
    least = [float("inf"), float("inf")]
    for _ in range(ROUNDS):
        for side, (call, times) in enumerate(((whole, 1), (piece, PIECES))):
            started = time.thread_time()
            for _ in range(times):
                call()
            least[side] = min(least[side], time.thread_time() - started)
        if least[0] > 10 * CPU:
            break  # so far past the limit that more rounds only cost time
    return least[0] / max(least[1], 1e-9), least[0]


def check_growth(case, work, size, words):
    """The test `case` fails when `work` grows faster than its input, or takes long for its size."""
    try:
        with cpu_alarm(ENDS):
            grown, seconds = growth(work, size)
    except TooMuchWork as end:
        case.fail(f"{words}: {end}")
    case.assertLess(grown, GROWS, f"{words}: {PIECES} times the input takes {grown * PIECES:.0f} times the work")
    case.assertLess(seconds, CPU, f"{words}: seconds of CPU")
