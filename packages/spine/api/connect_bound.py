"""How long a request waits for its database connection to open.

psycopg's own wait is 130 s, and a request holds one of the process's 40 worker
threads for all of it: 40 people opening the report page while the database accepts
connections and never replies stopped every other page for over two minutes.

**Only reading has a limit.** A limit also refuses a database that is slow but
alive, and refuses it at every press, because each press starts from nothing. A
reader loses a reload. What a person or a carrier SENDS (a report, a freeze, a
sign-in, a text) waits at least as long as it would without this module.

The wait is chosen once per request, from its method and path, before anything
else runs: the session and seat checks in front of an act wait as long as the act.
No handler chooses its own. A wait that runs out raises
`psycopg.errors.ConnectionTimeout`, an `OperationalError`: each door answers it as
it answers a refused connection. `access.seal_page` opens its own connection and
keeps psycopg's wait: nobody would see that its record was lost.
"""
import os
from contextvars import ContextVar

import psycopg
from psycopg.conninfo import conninfo_to_dict

from packages.spine.api.body_limit import _strip_root_prefix

#: PROVISIONAL, engineering's choice: a page a member reads. On live databases short
#: of CPU 5 s refused far more of them than 10 s, and 10 s still refused some.
PAGE_SECONDS = 10
#: PROVISIONAL, engineering's choice: what the console reads. An operator who cannot
#: see the queue cannot act on it, so it waits longer than a page.
CONSOLE_SECONDS = 30

#: Opened with GET and still not limited, because an act cannot be made without it:
#: the session's own doors (the campus provider's callback signs a person in and ends
#: the earlier session; without `whoami` the console shows neither a sign-in nor a
#: switch), the posture that carries the switch that stops all sends, and the two pages
#: that are the only way to their form.
_IN_FRONT_OF_AN_ACT = ("/api/console/session/", "/api/console/send-posture", "/stop-email/")
_ASK_FORM = "/ask"
#: A carrier's text or event. Nobody can press it again, and nothing here shows that a
#: carrier repeats it, so its connection is tried twice. While pages held every thread
#: for 130 s, a text queued behind them began its own wait that much later, and so
#: outlasted a longer silence than one try does now that pages let go after 10 s.
_FROM_A_CARRIER = "/webhooks/"

#: Seconds (None is psycopg's own wait) and tries. Code outside a request gets this default.
_WAIT: ContextVar[tuple[int | None, int]] = ContextVar("_api_connect_wait", default=(None, 1))


def _wait_for(method: str, path: str) -> tuple[int | None, int]:
    if path.startswith(_FROM_A_CARRIER):
        return None, 2
    if (method not in ("GET", "HEAD") or path == _ASK_FORM
            or path.startswith(_IN_FRONT_OF_AN_ACT)):
        return None, 1
    return (CONSOLE_SECONDS if path.startswith("/api/console/") else PAGE_SECONDS), 1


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
        token = _WAIT.set(_wait_for(scope["method"], path))
        try:
            await self.app(scope, receive, send)
        finally:
            _WAIT.reset(token)


def open_connection(dsn: str) -> psycopg.Connection:
    """`psycopg.connect(dsn, autocommit=True)` with this request's wait. A bound the
    operator named, in the DSN or in `PGCONNECT_TIMEOUT`, wins."""
    seconds, tries = _WAIT.get()
    limit = {} if (seconds is None or "PGCONNECT_TIMEOUT" in os.environ
                   or "connect_timeout" in conninfo_to_dict(dsn)) else {"connect_timeout": seconds}
    for _ in range(tries - 1):
        try:
            return psycopg.connect(dsn, autocommit=True, **limit)
        except psycopg.OperationalError:
            pass
    return psycopg.connect(dsn, autocommit=True, **limit)
