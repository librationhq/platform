"""road/clocks.py: what some tests under road/ and tools/ use in place of a limit on the machine's own clock. Tests import
this file; no check does. It is no general way to judge time, and each part holds only under its conditions.

`check_growth` is for a pure computation in one thread, on a text made for the call. The first call on a text is held to a
limit too. Rounds go on until a text has used 0.2 s of CPU of its own, however many that takes. The ratio of two sizes
decides; seconds of CPU are only a ceiling far above the need. Do not use it for anything with a cache, a warm-up or a
batch: it takes the least of many calls, so one cheap call in seven hides quadratic work in the other six. It does not see
what waits, other threads or other processes. A virtual machine books the time that its host takes away as CPU of the
thread that ran; `growth` says how much of that it bears.

`stepped_worker` is for a child whose seconds come from `time.sleep` alone: it does not see work, by CPU or by the clock.
`cpu_alarm` proves nothing, it ends a computation that would never come back."""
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
    none, so a busy machine does not set it off (time that a host takes from a virtual machine counts); what sleeps is
    not ended. A long call in C is ended when it returns,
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


PIECES, ROUNDS = 16, 10
OWN = 0.2  # seconds of CPU that all rounds of a text need by themselves, at least; time a host took away is not counted
FIRST = 0.2  # seconds of CPU from which a text's first call is held to GROWS too: 4 times the dearest text in use
GROWS = 4.0  # the limit of `grown`: work in proportion reads about 1 or less, quadratic work up to PIECES
CPU = 0.5  # the limit of `seconds`: the dearest text in use costs 0.045 s on a loaded Mac, 0.11 s in an overloaded virtual machine
ENDS = 10  # seconds of CPU for all rounds of one text, some 9 times what the dearest takes; more is no result but an end


def growth(work, size):
    """-> (grown, seconds). `work(n)` makes a call on an input of size n; only the call is timed. `grown` is how much
    more CPU `work(size)()` takes than the same amount of input in PIECES pieces, `work(size // PIECES)()`: in proportion
    to its input at most about 1 (the pieces also pay the fixed cost PIECES times), quadratic PIECES. `seconds` is what
    the whole takes, the dearer of the first time and later. Both sides do the same work, in turns, in this one thread,
    and the least of all rounds counts: a slow or shared CPU slows both. What waits, or works elsewhere, is not seen here.
    A virtual machine books time that its host takes away as CPU of the call that ran. That only ever adds, so one round
    without it is enough for the right answer. Five rounds of a cheap text last some 10 ms and one stall covered them
    all (measured: 6.1 for work in proportion), so there are ROUNDS at least and more until they come to OWN seconds.
    They are reckoned from the smaller of the two sides, not read from the clock, so stolen time does not shorten them.
    What this does not bear: a host that takes nine tenths of the time from every call on the dearest text passes CPU,
    and one that takes most of ENDS seconds from a text ends it.
    Work that is done once for a text and then remembered shows only in the first call on that text. So every other
    one of the first ROUNDS also calls `work` once on a whole and on a piece that no call had before (a piece is 2
    shorter each time, so that an even size stays even; `work` has to make another text for each size), and the least of
    those counts as well: for `seconds` always, for `grown` from FIRST seconds on, because these are too few to tell the
    growth of a cheap text from a stall. Not seen: remembered work below that, and what a process does once whatever the text."""
    whole, piece = work(size), work(size // PIECES)
    least, rounds = [float("inf")] * 4, 0
    while rounds < ROUNDS or rounds * max(2 * min(least[:2]), OWN / 1000) < OWN:  # 1,000 rounds at most
        rounds += 1
        calls = [(whole, 1), (piece, PIECES)]
        if rounds <= ROUNDS and rounds % 2:
            fresh = size // PIECES - (rounds + 1)
            calls += [(work(fresh * PIECES), 1), (work(fresh), 1)]
        for side, (call, times) in enumerate(calls):
            started = time.thread_time()
            for _ in range(times):
                call()
            least[side] = min(least[side], time.thread_time() - started)
    grown = least[0] / max(least[1], 1e-9)
    if least[2] >= FIRST:
        grown = max(grown, least[2] / max(least[3] * PIECES, 1e-9))
    return grown, max(least[0], least[2])


def check_growth(case, work, size, words):
    """The test `case` fails when `work` grows faster than its input, or takes long for its size."""
    try:
        with cpu_alarm(ENDS):
            grown, seconds = growth(work, size)
    except TooMuchWork as end:
        case.fail(f"{words}: {end}")
    case.assertLess(grown, GROWS, f"{words}: {PIECES} times the input takes {grown * PIECES:.0f} times the work")
    case.assertLess(seconds, CPU, f"{words}: seconds of CPU")
