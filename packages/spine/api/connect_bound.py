"""How long a door waits for its database connection to open.

psycopg's own default is 130 s, and a request waiting on it holds one of the
process's 40 worker threads the whole time: 40 people opening the report page
while the database accepts connections and never replies was enough to stop every
other page for over two minutes. A wait that runs out raises
`psycopg.errors.ConnectionTimeout`, an `OperationalError`: each door already
answers it exactly as it answers a refused connection.

**A bound also refuses a slow but LIVE database**, which would have opened late,
so it belongs only where a person is told it did not work and can try again. A
write nobody is watching keeps psycopg's own wait, by `connect_wait(None)`: a
text or an email event (nothing here shows that a carrier sends it again), and
the deflection seal. `access.seal_page` keeps it too: it fails open.
"""
import os
from contextlib import contextmanager
from contextvars import ContextVar

from psycopg.conninfo import conninfo_to_dict

#: Engineering's choices, not ratified numbers, from live databases starved of CPU
#: (the measurements are in the pull request that added this). A page that is read
#: loses nothing by a reload; 5 s refused far more of them than 10 s. On a busy
#: database given 0.4 of a CPU or less, 10 s still refuses some.
CONNECT_SECONDS = 10
#: What a person sends waits longer, because refusing it costs more. It is a margin
#: and not a promise: on a busy database given 0.2 of a CPU or less, some
#: connections took longer than 20 s. The report page says
#: "Not yet received" and names whom to call for as long as it waits. The console's own
#: connections all wait this long: its reads and its acts (freeze, a notice's
#: approval, a handoff claim) open through the same few lines.
SEND_SECONDS = 20

_WAIT: ContextVar[int | None] = ContextVar("_api_connect_wait", default=CONNECT_SECONDS)


@contextmanager
def connect_wait(seconds: int | None):
    """The bound for connections opened inside; None is psycopg's own wait."""
    token = _WAIT.set(seconds)
    try:
        yield
    finally:
        _WAIT.reset(token)


def connect_bound(dsn: str) -> dict[str, int]:
    """The keyword that bounds `psycopg.connect(dsn, ...)`; empty where the door
    waits (`connect_wait(None)`) or the operator named a bound of their own, in
    the DSN or in `PGCONNECT_TIMEOUT`."""
    seconds = _WAIT.get()
    if (seconds is None or "PGCONNECT_TIMEOUT" in os.environ
            or "connect_timeout" in conninfo_to_dict(dsn)):
        return {}
    return {"connect_timeout": seconds}
