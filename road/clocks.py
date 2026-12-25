"""road/clocks.py: what a test under road/ uses in place of a limit on the machine's own clock. A runner that is
busy, or stands still for seconds, changes none of these answers. Tests import it; no check does."""
import contextlib, os, tempfile, time
from unittest.mock import patch

_STEPPED = """\
import time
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


PIECES, ROUNDS = 16, 5
GROWS = 4.0  # the limit of `grown`: work in proportion reads about 1 or less, quadratic work up to PIECES
CPU = 0.5  # the limit of `seconds`: the dearest text in use costs 0.045 s on a machine with a load of 137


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
    grown, seconds = growth(work, size)
    case.assertLess(grown, GROWS, f"{words}: {PIECES} times the input takes {grown * PIECES:.0f} times the work")
    case.assertLess(seconds, CPU, f"{words}: seconds of CPU")
