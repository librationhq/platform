"""The campus window's CLOCK — the seam `window_at` waited for.

R-3, ruled 2026-08-28 ("Prep + on-call page", the founder in council):
the campus answers 08:00–18:00 tenant-local, weekdays — his numbers, on
the ratified `campus_window` policy row (0119) against the tenant's own
timezone (0075). 0032 ratified the VOCABULARY (`business_hours` /
`after_hours`; seats declare which they answer;
`route/resolve._answering_in_window` matches rota to token) and until
this clock the token for NOW lived nowhere — `window_at` stayed
honestly None and the routing organ reported `unconfigured`: no
ratified card had ever been routed by the production worker.

BOOT-ONCE, LIKE THE MIND: the row and the timezone are read at
assembly; the returned callable varies with `now` alone (a calendar
window is definitionally time-varying — the worker's own seam comment).
A mid-day change to the ratified row lands at the next boot, the same
law the mind's assembly keeps.

UNCONFIGURED HONESTY (assemble_understanding's shape): a campus with no
timezone (0075's column is nullable until Gate A's hands-list seats it)
or no ratified row gets `(None, reason)` — the organ then says
`unconfigured` aloud, never a guessed clock. Q-31's precedent, cited at
the seam: we refuse to route on a guessed clock exactly as we refuse
"to send a holdable notice on a guessed clock".
"""
from __future__ import annotations

from contextlib import contextmanager
import json
from datetime import datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

try:
    from psycopg.pq import TransactionStatus as _PgTransactionStatus
    _TX_IDLE = _PgTransactionStatus.IDLE
    _TX_INTRANS = _PgTransactionStatus.INTRANS
except ImportError:  # pragma: no cover — stdlib-only zero-DB test runs
    _PgTransactionStatus = None
    _TX_IDLE = None
    _TX_INTRANS = None

_ONE_DAY = timedelta(days=1)


@contextmanager
def _read_snapshot(conn):
    """Run `assemble_window`'s multi-statement reads inside ONE atomic
    ``REPEATABLE READ READ ONLY`` MVCC snapshot without leaking an open
    transaction (#3335).

    - ``closed=True`` or ``broken=True`` (exact ``bool``): fails closed with
      ``RuntimeError``.
    - Real psycopg ``IDLE`` (both ``autocommit=False`` and ``autocommit=True``):
      enters a ``REPEATABLE READ READ ONLY`` transaction via
      ``conn.transaction()``, returning ``conn`` cleanly to ``IDLE`` on both
      normal return and exception.
    - Real psycopg ``INTRANS`` (caller-owned transaction): runs directly on
      ``conn`` without nesting ``BEGIN`` or ``SET TRANSACTION``.
    - Any other real psycopg status (``INERROR``, ``ACTIVE``, ``UNKNOWN``):
      fails closed with ``RuntimeError``.
    - Offline test doubles / ``MagicMock`` without a real
      ``psycopg.pq.TransactionStatus``: runs directly on ``conn``.
    """
    if getattr(conn, "closed", False) is True or getattr(conn, "broken", False) is True:
        raise RuntimeError(
            "window assembly refused: connection is closed or broken"
        )
    info = getattr(conn, "info", None)
    tx_status = getattr(info, "transaction_status", None)
    if _PgTransactionStatus is None or not isinstance(tx_status, _PgTransactionStatus):
        yield
        return
    if tx_status == _TX_IDLE:
        tx_fn = getattr(conn, "transaction", None)
        if not callable(tx_fn):
            raise RuntimeError(
                "window assembly refused: IDLE connection does not support "
                "conn.transaction()"
            )
        with tx_fn():
            with conn.cursor() as cur:
                cur.execute(
                    "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY"
                )
            yield
        return
    if tx_status == _TX_INTRANS:
        yield
        return
    raise RuntimeError(
        f"window assembly refused: connection transaction_status is "
        f"{tx_status!r} (expected IDLE or INTRANS)"
    )


def assemble_window(conn, *, tenant_id: str):
    """`(window_at, None)` or `(None, the-honest-reason)`."""
    with _read_snapshot(conn):
        with conn.cursor() as cur:
            cur.execute("SELECT timezone FROM spine.tenants WHERE "
                        "tenant_id = %s", (tenant_id,))
            row = cur.fetchone()
            tz_name = row[0] if row else None
            if not tz_name:
                return None, ("the tenant carries no timezone (0075's column "
                              "awaits Gate A's hands-list) — a window without "
                              "a timezone is a guessed clock")
            # one row per key (policy_key is the bare PRIMARY KEY, 0067);
            # versions bump in place under 0068's trigger.
            cur.execute("SELECT value FROM spine.send_policy WHERE "
                        "policy_key = 'campus_window'")
            row = cur.fetchone()
            if row is None:
                return None, ("no ratified campus_window row — the campus's "
                              "hours are nobody's to invent")
    value = row[0] if isinstance(row[0], dict) else json.loads(row[0])
    try:
        # 0075's trigger validates timezones via Postgres AT TIME ZONE,
        # which also accepts abbreviations ('PST') that ZoneInfo refuses
        # (the R-3 door's #7) — a divergence that would crash-loop the
        # worker at boot. Unconfigured-honest instead: loud, named,
        # fixable by a human.
        tz = ZoneInfo(tz_name)
    except Exception:
        return None, (f"the tenant's timezone {tz_name!r} is not an IANA "
                      "zone this clock can read — seat a canonical name "
                      "(e.g. 'America/New_York')")
    open_t = time.fromisoformat(value["open_local"])
    close_t = time.fromisoformat(value["close_local"])
    if not open_t < close_t:
        # The CHECK types the row's SHAPE; it cannot cheaply order two
        # HH:MM strings. A close at-or-before open would make the window
        # silently never-open (open<=t<close always false) — the R-3
        # door's #3. Midnight-spanning windows are UNMODELLED; the day a
        # campus ratifies a night shift, this refusal is where that
        # design lands, loudly, instead of as permanent after_hours.
        return None, (f"the ratified window {value['open_local']}-"
                      f"{value['close_local']} never opens (close must "
                      "be after open; midnight-spanning windows are "
                      "unmodelled)")
    weekdays_only = value["days"] == "weekdays"

    def window_at(now: datetime) -> str:
        if type(now) is not datetime or now.tzinfo is None:
            # astimezone on a naive datetime assumes the WORKER HOST's
            # zone — the tenant's clock silently replaced by the box's
            # (the door's #6). Exact `datetime` also blocks subclasses
            # overriding `astimezone`/`weekday`/`time` (#3335).
            raise ValueError("window_at needs an aware exact datetime — a "
                             "naive or subclassed one would read the host's "
                             "clock or spoof the campus window")
        try:
            offset = now.utcoffset()
        except (TypeError, ValueError) as exc:
            raise ValueError(
                "window_at needs a valid UTC offset strictly within (-24h, +24h)"
            ) from exc
        if type(offset) is not timedelta or not (-_ONE_DAY < offset < _ONE_DAY):
            raise ValueError(
                "window_at needs a valid UTC offset strictly within (-24h, +24h)"
            )
        try:
            utc_now = (
                datetime(
                    now.year,
                    now.month,
                    now.day,
                    now.hour,
                    now.minute,
                    now.second,
                    now.microsecond,
                    tzinfo=timezone.utc,
                )
                - offset
            )
            local = utc_now.astimezone(tz)
        except OverflowError as exc:
            raise ValueError(
                "window_at datetime exceeds valid UTC/local bounds"
            ) from exc
        if weekdays_only and local.weekday() >= 5:
            return "after_hours"
        return ("business_hours"
                if open_t <= local.time() < close_t else "after_hours")

    return window_at, None
