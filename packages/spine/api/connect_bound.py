"""How long a door waits for its database connection to open.

psycopg's own default is 130 s, and a request waiting on it holds one of the
process's 40 worker threads the whole time: 40 people opening the report page
while the database accepts connections and never replies was enough to stop every
other page for over two minutes. A wait that runs out raises
`psycopg.errors.ConnectionTimeout`, an `OperationalError`: each door already
answers it exactly as it answers a refused connection.
"""
import os

from psycopg.conninfo import conninfo_to_dict

#: Engineering's choice, not a ratified number. A slow but LIVE database must not
#: be refused: with the database starved of CPU, 5 s cut off connections that
#: would have opened, and 10 s cut off none until the load was doubled (measured
#: in the pull request that added this). No longer, because the report page gives up on its own confirmation
#: after 10 s (`SEAL_WAIT_MS`).
CONNECT_SECONDS = 10


def connect_bound(dsn: str) -> dict[str, int]:
    """The keyword that bounds `psycopg.connect(dsn, ...)`; empty where the
    operator named a bound of their own, in the DSN or in `PGCONNECT_TIMEOUT`."""
    if "PGCONNECT_TIMEOUT" in os.environ or "connect_timeout" in conninfo_to_dict(dsn):
        return {}
    return {"connect_timeout": CONNECT_SECONDS}
