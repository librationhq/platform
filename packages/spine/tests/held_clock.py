"""The test database's clock, held still or placed at an exact instant.

`db_util.step_clock` shifts a clock that keeps running, so a test that needs
"one microsecond before the deadline", or a lease that cannot run out while
the runner stalls, cannot be written with it alone. Here the same four
wrappers it installs (`test_clock.clock_timestamp`, `now`,
`transaction_timestamp`, `statement_timestamp`) read one fixed instant plus
the same offset row: `db_util.step_clock` still moves the clock, now by
exactly what it is told, and `db_util.reset_clock` still removes everything.
Not a test module (unittest's `test*.py` glob does not find it).

What reads this clock: every function, trigger, default and statement that
names the clock unqualified, on any connection opened after the hold and on
the ones passed in. What does not: a function pinned to
`pg_catalog` first (the clock-reading triggers of 0143, 0153, 0162, 0165, 0167
and 0169), `pg_sleep_until`, and any Python clock. A held clock ends no lock or
statement timeout: those run on the server's own time.
"""
import psycopg

from packages.spine.tests import db_util

_SCHEMA = db_util._CLOCK_SCHEMA


def _bodies(conn, held_at):
    for fn, volatility in db_util._CLOCK_FUNCTIONS:
        base = f"pg_catalog.{fn}()" if held_at is None else f"'{held_at.isoformat()}'::timestamptz"
        conn.execute(
            f"CREATE OR REPLACE FUNCTION {_SCHEMA}.{fn}() RETURNS timestamptz LANGUAGE sql {volatility} AS $$ "
            f"SELECT {base} OPERATOR(pg_catalog.+) pg_catalog.make_interval(secs => "
            f"(SELECT offset_seconds FROM {_SCHEMA}.state WHERE singleton)) $$")


def reading(conn):
    """What the database's clock reads on `conn` (a connection already on it)."""
    return conn.execute("SELECT clock_timestamp()").fetchone()[0]


def hold(case, *conns):
    """Stop the clock where it stands, for the rest of `case` or until `run`;
    a clock already held stays where it is. The real clock is back when
    `case` ends."""
    case.addCleanup(db_util.reset_clock, *conns)
    db_util.step_clock(0, *conns)
    with psycopg.connect(db_util.DSN, autocommit=True, connect_timeout=10) as conn:
        _bodies(conn, conn.execute("SELECT clock_timestamp() - pg_catalog.make_interval(secs => offset_seconds) "
                                   f"FROM {_SCHEMA}.state WHERE singleton").fetchone()[0])


def move_to(instant, *conns):
    """Place a held clock at `instant` exactly, forward or back."""
    with psycopg.connect(db_util.DSN, autocommit=True, connect_timeout=10) as conn:
        away = (instant - reading(conn)).total_seconds()
        db_util.step_clock(away, *conns)
        now = reading(conn)
    if now != instant:
        raise AssertionError(f"the test database's clock was placed at {instant} and reads {now}: it is not held")


def run(*conns):
    """Let a held clock run on from the instant it stands at, never back."""
    with psycopg.connect(db_util.DSN, autocommit=True, connect_timeout=10) as conn:
        away = conn.execute("SELECT extract(epoch FROM clock_timestamp() - pg_catalog.clock_timestamp())").fetchone()[0]
        offset = conn.execute(f"SELECT offset_seconds FROM {_SCHEMA}.state WHERE singleton").fetchone()[0]
        _bodies(conn, None)
    db_util.step_clock(float(away) - offset, *conns)
