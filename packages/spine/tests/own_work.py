"""What the product does itself, for tests whose clock does not run.

Such a test cannot feel that the product became slow. It holds instead what the product does on the path whose seconds
are promised to somebody:

    with noted_sleeps() as slept:            # the seconds of each `time.sleep` the product called
        send()
    self.assertEqual(slept, [])

    sent = []
    with noted_statements(conn, sent.append):   # each statement `conn` sent
        land()
    self.assertEqual([" ".join(text.split()[:3]) for text in sent], ["UPDATE spine.cards SET"])

Only a call written in the product counts as its sleep: a test's fake, a stall put in, or a library may sleep in any
thread. Not seen: a statement, a lock, a computation or a wait other than `time.sleep` that has itself become slow.
"""
import contextlib
import pathlib
import sys
import time
from unittest import mock

_ROOT = pathlib.Path(__file__).resolve().parents[3]


def called_by_the_product(frame) -> bool:
    """Whether the code of `frame` is the product's: under `packages` or `tools`, and no test's."""
    path = pathlib.Path(frame.f_code.co_filename)
    if not path.is_relative_to(_ROOT):
        return False
    inside = path.relative_to(_ROOT).parts
    return inside[0] in ("packages", "tools") and "tests" not in inside and not inside[-1].startswith("test_")


@contextlib.contextmanager
def noted_sleeps():
    """The list of the product's sleeps while this holds. Every sleep still sleeps."""
    slept, really = [], time.sleep

    def sleep(seconds):
        if called_by_the_product(sys._getframe(1)):
            slept.append(seconds)
        really(seconds)

    with mock.patch.object(time, "sleep", sleep):
        yield slept


@contextlib.contextmanager
def noted_statements(conn, note):
    """`note(text)` for every statement `conn` sends, spaces folded; an `executemany` counts once per row.
    `conn.transaction()` sends its own BEGIN and COMMIT, which are not noted."""
    plain = conn.cursor_factory

    class Noted(plain):
        def execute(self, query, *args, **kw):
            note(" ".join(str(query).split()))
            return super().execute(query, *args, **kw)

        def executemany(self, query, params_seq, **kw):
            rows = list(params_seq)
            for _ in rows:
                note(" ".join(str(query).split()))
            return super().executemany(query, rows, **kw)

    conn.cursor_factory = Noted
    try:
        yield
    finally:
        conn.cursor_factory = plain
