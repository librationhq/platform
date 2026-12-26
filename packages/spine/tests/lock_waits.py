"""Ask PostgreSQL who waits for whom, instead of guessing it from the clock.

A test that holds a lock and wants to show that another session waits for it
used to say "the thread had not finished after 0.35 s, so it is blocked". On a
busy machine a thread that has not even connected passes that check, so a
product that no longer takes the lock passes too. The functions here return on
one of two real events: the waiting is seen in `pg_blocking_pids`, or the other
side has ended without waiting. `HANG` bounds a hang and nothing else: reaching
it is a failure, never an answer.
"""
from __future__ import annotations

import threading
import time

from packages.spine.tests import db_util

#: Ends a hang. No green run comes near it, whatever the machine is doing.
HANG = 60.0


def _ended(actor) -> bool:
    """`actor`: a thread, or an Event set at the end of the other side's work;
    of several, one that has ended is enough."""
    if isinstance(actor, (list, tuple)):
        return any(map(_ended, actor))
    is_set = getattr(actor, "is_set", None)
    return is_set() if is_set is not None else not actor.is_alive()


def seen_waiting(holder, actor, *, waiter=None, query="", locktype=None,
                 mode=None, count=1) -> bool:
    """True once a session is seen waiting for a lock that `holder` (a
    connection, or a backend's pid) holds; False if `actor` ended first.

    A session that waits behind another waiter counts too: the second one for a
    row queues behind the first. `waiter`: the one connection or pid that must
    wait; without it, any `count` sessions of the database.
    `query`: a piece of the waiting statement, spaces collapsed.
    `locktype`, `mode`: of the lock not granted, as `pg_locks` names them.
    The holder lets nothing go while this looks, so a named `waiter` that waits
    for the holder somewhere else stays there: that fails at once.
    """
    import psycopg
    pid = _pid(holder)
    want = None if waiter is None else _pid(waiter)
    with psycopg.connect(db_util.DSN, autocommit=True) as watch:
        deadline, elsewhere = time.monotonic() + HANG, 0
        while True:
            # Read both limits BEFORE the locks, so that each gets a last look.
            over, late = _ended(actor), time.monotonic() > deadline
            right, waiting = watch.execute(
                "WITH RECURSIVE behind(pid) AS ("
                "  SELECT pid FROM pg_stat_activity"
                "  WHERE %(holder)s = ANY(pg_blocking_pids(pid))"
                "  UNION SELECT a.pid FROM pg_stat_activity a, behind b"
                "  WHERE b.pid = ANY(pg_blocking_pids(a.pid))) "
                "SELECT count(*) FILTER (WHERE "
                "strpos(regexp_replace(a.query, '\\s+', ' ', 'g'), %(query)s) > 0 "
                "AND ((%(locktype)s::text IS NULL AND %(mode)s::text IS NULL) "
                "     OR EXISTS (SELECT 1 FROM pg_locks l WHERE l.pid = a.pid "
                "     AND NOT l.granted "
                "     AND l.locktype = coalesce(%(locktype)s, l.locktype) "
                "     AND l.mode = coalesce(%(mode)s, l.mode)))), count(*) "
                "FROM behind JOIN pg_stat_activity a USING (pid) "
                "WHERE %(want)s::int IS NULL OR pid = %(want)s",
                {"holder": pid, "want": want, "query": query,
                 "locktype": locktype, "mode": mode}).fetchone()
            if right >= count:
                return True
            # Seen more than once: a wait may begin between the query's two reads.
            elsewhere = elsewhere + 1 if want is not None and waiting else 0
            if over:
                return False
            if elsewhere > 5 or late:
                raise AssertionError(
                    (f"backend {want} waits for {pid}, but not for the lock named"
                     if elsewhere > 5 else
                     f"after {HANG:.0f} s nothing waits for backend {pid} and "
                     "the other side has not ended")
                    + f" ({query!r}, {locktype}, {mode}): {_sessions(watch)}")
            time.sleep(0.01)


def behind(test, holder, act, what, *, release=None, meanwhile=None, **which):
    """Run `act` on its own thread while `holder`, an open transaction, holds
    the lock that `act` must wait for. Once the wait is seen, call `meanwhile`
    and let the holder go (`release`, or its commit). Returns what `act`
    returned, or the exception it raised; an `act` that ends without waiting
    fails the test. `which` narrows the wait, as in `seen_waiting`.
    """
    out: list = []

    def run():
        try:
            out.append(act())
        except BaseException as exc:  # noqa: BLE001 - the caller judges it
            out.append(exc)

    actor = threading.Thread(target=run, name=what, daemon=True)
    actor.start()
    try:
        waited = seen_waiting(holder, actor, **which)
        if waited and meanwhile is not None:
            meanwhile()
    finally:
        (release or holder.commit)()
        actor.join(HANG)
    test.assertTrue(waited, f"{what}: ended without waiting for the lock: {out!r}")
    test.assertFalse(actor.is_alive(), f"{what}: never finished")
    return out[0]


def clock_for_a_lock_wait(test, *conns):
    """Install the stepped database clock (`db_util.step_clock`) for a test in
    which time passes WHILE a transaction waits. Call it before any lock is
    held; then call the function it returns, with the seconds, during the wait.

    `now()` keeps the transaction's own start here, as PostgreSQL's does: were
    it stepped too, a product that judges an expiry by `now()` instead of a
    clock read after the lock would look right.
    """
    import psycopg
    test.addCleanup(db_util.reset_clock, *conns)
    db_util.step_clock(0, *conns)
    with psycopg.connect(db_util.DSN, autocommit=True) as admin:
        for fn in ("now", "transaction_timestamp"):
            admin.execute(
                f"CREATE OR REPLACE FUNCTION test_clock.{fn}() RETURNS timestamptz "
                f"LANGUAGE sql STABLE AS $$ SELECT pg_catalog.{fn}() $$")
    return db_util.step_clock


def finish(test, *threads) -> None:
    """Join each thread; a thread that is still alive is a hang, and says so."""
    for thread in threads:
        thread.join(HANG)
        test.assertFalse(thread.is_alive(), f"{thread.name} never finished")


def _pid(side) -> int:
    return side if isinstance(side, int) else side.info.backend_pid


def _sessions(watch) -> list:
    return watch.execute(
        "SELECT pid, state, wait_event_type, wait_event, pg_blocking_pids(pid), "
        "left(regexp_replace(query, '\\s+', ' ', 'g'), 120) "
        "FROM pg_stat_activity WHERE datname = current_database() "
        "AND pid <> pg_backend_pid()").fetchall()
