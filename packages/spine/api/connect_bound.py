"""How long a request waits for its database connection to open, and what `/healthz`
says while requests wait.

psycopg's own wait is 130 s, and a request holds one of the process's 40 worker
threads for all of it: 40 people opening the report page while the database accepts
connections and never replies stopped every other page for over two minutes.

**Only the four pages a member reads have a limit, by name.** A limit also refuses a
database that is slow but alive, and refuses it at every press, because each press
starts from nothing: while that lasts, a reader does not see the page. Everything else
waits at least as long as it would without this module: what a person or a carrier
SENDS (a report, a freeze, a sign-in, a text), and every read of the console, because
its screens draw their acts from what they read. A route nobody has named here gets
the long wait.

The wait is chosen once per request, from its method and path, before anything
else runs: the session and seat checks in front of an act wait as long as the act.
No handler chooses its own. A wait that runs out raises
`psycopg.errors.ConnectionTimeout`, an `OperationalError`: each door answers it as
it answers a refused connection. `access.seal_page` opens its own connection and
keeps psycopg's wait: nobody would see that its record was lost.
"""
import asyncio
import os
import time
from contextvars import ContextVar

import psycopg
from psycopg.conninfo import conninfo_to_dict
from starlette.concurrency import run_in_threadpool

from packages.spine.api.body_limit import _strip_root_prefix

#: PROVISIONAL, engineering's choice: a page a member reads. On live databases short
#: of CPU 5 s refused far more of them than 10 s, and 10 s still refused some.
PAGE_SECONDS = 10
_PAGES = ("/r/", "/n/", "/ask/", "/api/intake/safety-posture")
#: A carrier's text or event. Nobody can press it again, and nothing here shows that a
#: carrier repeats it, so its connection is tried twice. While pages held every thread
#: for 130 s, a text queued behind them began its own wait that much later, and so
#: outlasted a longer silence than one try does now that pages let go after 10 s.
_FROM_A_CARRIER = "/webhooks/"

#: Seconds (None is psycopg's own wait) and tries. Code outside a request gets this default.
_WAIT: ContextVar[tuple[int | None, int]] = ContextVar("_api_connect_wait", default=(None, 1))

#: PROVISIONAL, engineering's choice. The host replaces a process after three probes
#: without an answer (`infra/apprunner.tf`): with this about 105 s after the last thread
#: is lost. It must stay above 35, where it would act sooner than without this module.
STUCK_SECONDS = 60
#: The outer limit, for a process with a thread or two left and a slow database, where the
#: line only grows. Longer than any request opens connections (520 s: a text that stops
#: everything), so 40 of those are still left alone.
IN_LINE_SECONDS = 540
#: The connections that are opening now, and when the last one stopped (`time.monotonic`).
_opening: set[object] = set()
_opened_at = 0.0
#: The empty job that stands in line for a worker thread, and since when.
_turn: asyncio.Future | None = None
_turn_since = 0.0


def _wait_for(method: str, path: str) -> tuple[int | None, int]:
    if path.startswith(_FROM_A_CARRIER):
        return None, 2
    if method in ("GET", "HEAD") and path.startswith(_PAGES):
        return PAGE_SECONDS, 1
    return None, 1


async def wait_if_stuck() -> None:
    """In front of `/healthz`. Returns at once, unless every worker thread hangs on
    something that nothing here ends (a query on a dead connection, a lock): an empty job
    has stood in line for a thread for STUCK_SECONDS, and no connection was opening in all
    that time; or it has stood there for IN_LINE_SECONDS, whatever was opening. Then this
    waits in line too, so the probe gets no answer. A process that waits for a silent
    database is not stuck: each opening ends by itself (the one in `access.seal_page` is
    not counted). One job stands in line at a time, however often this is asked. Raises
    when no thread could be started for the last."""
    global _turn, _turn_since
    last = _turn
    if last is None or last.done():
        _turn, _turn_since = asyncio.ensure_future(run_in_threadpool(int)), time.monotonic()
        if last is not None and not last.cancelled():
            last.result()
    elif (not _opening and time.monotonic() - max(_turn_since, _opened_at) > STUCK_SECONDS
          or time.monotonic() - _turn_since > IN_LINE_SECONDS):
        await asyncio.wait([_turn])


class ConnectWait:
    """Chooses the wait for everything the request does. Starlette runs a plain `def`
    route and dependency in a worker thread with a copy of this context."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        path = _strip_root_prefix(scope["path"], scope.get("root_path") or "")
        if path == "/healthz":
            await wait_if_stuck()
        token = _WAIT.set(_wait_for(scope["method"], path))
        try:
            await self.app(scope, receive, send)
        finally:
            _WAIT.reset(token)


def open_connection(dsn: str) -> psycopg.Connection:
    """`psycopg.connect(dsn, autocommit=True)` with this request's wait. A bound the
    operator named, in the DSN or in `PGCONNECT_TIMEOUT`, wins."""
    global _opened_at
    seconds, tries = _WAIT.get()
    limit = {} if (seconds is None or "PGCONNECT_TIMEOUT" in os.environ
                   or "connect_timeout" in conninfo_to_dict(dsn)) else {"connect_timeout": seconds}
    this = object()
    _opening.add(this)
    try:
        for _ in range(tries - 1):
            try:
                return psycopg.connect(dsn, autocommit=True, **limit)
            except psycopg.OperationalError:
                pass
        return psycopg.connect(dsn, autocommit=True, **limit)
    finally:
        _opened_at = time.monotonic()       # before the count: `wait_if_stuck` reads the count first
        _opening.discard(this)
