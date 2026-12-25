"""The DURABLE provider breaker (founder ruling Q-14, 2026-08-06).

`DbProviderHealth` ports `understand.pipeline.ProviderHealth` onto the
`spine.provider_health` table so breaker state OUTLIVES one process and one
`run_pipeline` call: every worker records into it, and the member-intake
surface reads `is_open` from it to know whether to elevate the 911 line
(§5.1a(iii)). The in-memory class stays for the pipeline's own tests and the
replay harness; this is the shared, long-lived one a live intake service
injects.

**THE SEMANTICS ARE THE IN-MEMORY ONES, PORTED — read `ProviderHealth` for
the WHY behind each (they were each a door's finding):** a rolling window
capped at `BREAKER["window"]`; a sample FLOOR below which nothing opens (one
transient error must not cost a card its work); `opened_at` RE-STAMPED on
every record that keeps it open, not set-once (else the open window elapses
once per outage); recovery CLOSES it; `is_open` a PURE read (the surface must
never mutate the breaker by looking at it); and `admit` spends EXACTLY ONE
half-open probe — here a transactional CAS under `FOR UPDATE`, so the
in-memory single-process lock becomes a cross-process one and two workers
cannot both probe a provider that is probably still dead.

**THE ONE SEMANTIC THE DURABLE BREAKER ADDS: the probe is LEASED.** The
in-memory probe dies with its process, so a crashed holder frees the token
for free; a durable `probing` set by a process that then dies would strand
the token FOREVER (the reckoning's OPERATOR HIGH — Understand dark
fleet-wide, releasable only by manual SQL). So `admit` treats a `probing`
older than `BREAKER["probe_lease_seconds"]` as a dead holder and re-takes
it; the latch self-heals on the next admit past the lease.

The one semantic that CHANGES, and must: the clock. The in-memory version
used `time.monotonic()`, which is per-process; a shared breaker reads the
DB's wall clock (`now()`), the only clock every worker agrees on.

CONNECTIONS: each op runs in its own short transaction, on a connection no
other op is using. The caller supplies either a zero-arg `connect()` factory
(the API's readers lend the connection they already hold) or a DSN (the
worker). A DSN gets a `KeptConnection`: one connection, kept between ops and
dialled again when it is dead or silent, because a connect per op was 14 for
every report. Two ops at once still never share it: the second opens and closes a
connection of its own. **Ceiling, named:** that second op pays for a whole
connect. The worker asks from its beat's one thread, so it is rare there.
"""
from __future__ import annotations

import contextlib
import math
import threading
import time

import psycopg
from psycopg.types.json import Json

from packages.spine.operations.beat_watch import ReadDeadlineConnection
from packages.spine.understand.pipeline import BREAKER
from packages.spine.understand.router import NoRatifiedRoute, route_in_force

#: THE ONE PROVIDER KEY (the piece-2 door's P1, closed). The api reader
#: (`app._safety_line_elevated`) and every production writer (the pipeline's
#: caller) must construct the breaker under the SAME key, or the reader reads
#: a breaker nobody writes and the §5.1a(iii) signal dies silently — the door
#: proved it live with an outage recorded under a model-name key. So the key
#: is ONE shared symbol, a scan refuses any production construction that
#: names another (test_intake_interstitial), and the value is the PROVIDER
#: (the upstream vendor whose outage this measures) — never a per-model name:
#: §5.1's breaker is "provider health", and one vendor's outage takes all its
#: models with it.
#:
#: **SINCE 2026-08-20 (D-094) THE SHARED SYMBOL IS THE FUNCTION BELOW, and
#: this constant is its DOCUMENTED FALLBACK.** The mind is routed by ratified
#: rows (`router.route_in_force`), so the provider whose outage the breaker
#: measures is the ROUTED one; production constructs the breaker as
#: `DbProviderHealth(…, provider=health_provider(conn))` — the writer
#: (`worker.durable_health`) and both readers (`api/app.py`,
#: `api/console_api.py`) alike — and the scan now REFUSES the bare constant.
#: The constant stays for exactly two jobs: the value `health_provider`
#: returns while NO route is ratified (so legacy readers and the honestly
#: unconfigured campus keep the breaker they always had), and the
#: constructor default every witness that builds its own breaker relies on.
HEALTH_PROVIDER = "anthropic"


def health_provider(conn) -> str:
    """The breaker key: the ROUTED provider (the wildcard route in force),
    or `HEALTH_PROVIDER` ONLY when no route is ratified. `UnknownProvider`
    propagates — a ratified row naming a provider outside the allowlist is
    loud everywhere, never a quiet fallback to the wrong key."""
    try:
        return route_in_force(conn, step=None).provider
    except NoRatifiedRoute:
        return HEALTH_PROVIDER


#: A kept connection unused for longer than this is replaced, not asked. A
#: firewall or NAT that forgot an idle connection says nothing, and asking
#: down that path costs `KEPT_CHECK_SECONDS`. 60 s spans the 30 s between two
#: beats.
KEPT_IDLE_SECONDS = 60

#: How long a kept connection has to answer the check before each use. The
#: path can forget it at any moment and say nothing, and the kernel then waits
#: 15 minutes or more. This wait comes out of the step's own time
#: (`BUDGETS["first_progress_seconds"]`, 6 s, runs from before `admit`), so it
#: stays far below that. A healthy database that answers later than this costs
#: this wait and one new connection, never the call.
KEPT_CHECK_SECONDS = 1.0


class KeptConnection:
    """The zero-arg `connect()` factory that keeps ONE autocommit connection.

    ONE FAILED BREAKER CALL SENDS A CARD TO A PERSON FOR GOOD, so keeping a
    connection may never fail a call that a fresh one would have served, nor
    hold it up for longer than `KEPT_CHECK_SECONDS`:

      * taking it is a NON-BLOCKING try-lock. Whoever cannot have it at once
        opens and closes a connection of its own, so a step abandoned while
        its `record` hangs holds up nobody;
      * it is asked an empty query before each use, and replaced within the
        same call when it is dead, does not answer in `KEPT_CHECK_SECONDS`, or
        has been idle too long;
      * an op that raises takes the connection with it, so the next caller
        never inherits a transaction;
      * it is closed when this object goes, which is when the worker ends.

    Not `psycopg_pool`: an undeclared dependency, and measured after an
    outage it failed two more calls with the database already back."""

    def __init__(self, dsn: str):
        self._dsn = dsn
        self._lock = threading.Lock()
        self._kept = None       # the one connection, or nothing
        self._used_at = 0.0

    def _dial(self):
        # NEVER PREPARED: psycopg prepares a statement on its sixth run, and
        # a prepared one can be refused after a migration. A connection per op
        # never got that far; a kept one would.
        conn = ReadDeadlineConnection.connect(
            self._dsn, autocommit=True, prepare_threshold=None)
        # Only the check has a deadline. An op may wait its turn for the row,
        # as it always could.
        conn.io_seconds = math.inf
        return conn

    def _drop(self) -> None:
        conn, self._kept = self._kept, None
        if conn is not None:
            conn.close()  # waits for nobody: libpq does not block on goodbye

    __del__ = _drop

    def _live(self):
        if self._kept is not None:
            if time.monotonic() - self._used_at > KEPT_IDLE_SECONDS:
                self._drop()
            else:
                try:
                    self._kept.io_seconds = KEPT_CHECK_SECONDS
                    self._kept.execute("")
                    self._kept.io_seconds = math.inf
                except psycopg.Error:
                    self._drop()
        if self._kept is None:
            self._kept = self._dial()
        return self._kept

    @contextlib.contextmanager
    def __call__(self):
        if not self._lock.acquire(blocking=False):
            with self._dial() as conn:
                yield conn
            return
        try:
            yield self._live()
            self._used_at = time.monotonic()
        except BaseException:
            self._drop()
            raise
        finally:
            self._lock.release()


class DbProviderHealth:
    """A drop-in for `ProviderHealth` (`record`/`is_open`/`admit`/
    `release_probe`) backed by `spine.provider_health`."""

    def __init__(self, connect, provider: str = HEALTH_PROVIDER):
        #: a DSN, which gets one kept connection, or a zero-arg callable
        #: returning a connection as a context manager (autocommit is fine —
        #: the read-modify-write ops open their own `transaction()`).
        self._connect = (KeptConnection(connect) if isinstance(connect, str)
                         else connect)
        self.provider = provider

    def _ensure(self, cur) -> None:
        cur.execute("INSERT INTO spine.provider_health (provider) VALUES (%s) "
                    "ON CONFLICT (provider) DO NOTHING", (self.provider,))

    def record(self, ok: bool, latency_ms: int | None = None) -> None:
        window = max(1, BREAKER["window"])
        floor = min(BREAKER["min_samples"], window)
        with self._connect() as conn:
            with conn.transaction():
                with conn.cursor() as cur:
                    self._ensure(cur)
                    cur.execute("SELECT outcomes FROM spine.provider_health "
                                "WHERE provider = %s FOR UPDATE",
                                (self.provider,))
                    outcomes = list(cur.fetchone()[0])
                    outcomes.append([bool(ok), latency_ms])
                    outcomes = outcomes[-window:]
                    # `probing` is ALWAYS cleared by a record — a probe that
                    # reported its outcome hands the token back.
                    if len(outcomes) < floor:
                        cur.execute(
                            "UPDATE spine.provider_health SET outcomes = %s, "
                            "probing = false, updated_at = now() "
                            "WHERE provider = %s",
                            (Json(outcomes), self.provider))
                        return
                    # §5.1's latency half, the same law the in-memory
                    # breaker carries (Movement 4): slow counts as bad.
                    slow_ms = BREAKER["latency_to_open_ms"]
                    bad = sum(1 for o, lat in outcomes
                              if not o or (lat is not None
                                           and lat >= slow_ms))
                    if bad / len(outcomes) >= BREAKER["error_rate_to_open"]:
                        # RE-STAMPED, not set-once (ProviderHealth line 262).
                        cur.execute(
                            "UPDATE spine.provider_health SET outcomes = %s, "
                            "opened_at = now(), probing = false, "
                            "updated_at = now() WHERE provider = %s",
                            (Json(outcomes), self.provider))
                    else:
                        # RECOVERY CLOSES IT (ProviderHealth line 266).
                        cur.execute(
                            "UPDATE spine.provider_health SET outcomes = %s, "
                            "opened_at = NULL, probing = false, "
                            "updated_at = now() WHERE provider = %s",
                            (Json(outcomes), self.provider))

    @property
    def is_open(self) -> bool:
        """PURE — the answer §5.1a(iii)'s intake surface reads. No row yet
        means a provider that has never failed: closed."""
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT opened_at IS NOT NULL FROM "
                            "spine.provider_health WHERE provider = %s",
                            (self.provider,))
                row = cur.fetchone()
        if row is None:
            return False
        if not row:
            return True
        val = row[0]
        return val if type(val) is bool else True

    def admit(self) -> tuple[bool, bool]:
        """`(may this step go, did it spend the half-open probe)`. The
        `FOR UPDATE` is the cross-process lock: concurrent admits serialize,
        so exactly one sees a spendable token past the window and spends it.

        THE PROBE IS LEASED (`BREAKER["probe_lease_seconds"]`). A token is
        held only while its `updated_at` is within the lease; a `probing`
        older than that is a DEAD HOLDER — the process that took it died or
        threw before `record`/`release_probe`, which before this lease left
        `probing` stranded forever and Understand dark fleet-wide (the
        reckoning's OPERATOR HIGH). Such a stale probe is re-taken here, so
        the latch self-heals on the next admit past the lease — no boot
        sweep, no manual SQL. (Break-glass, if you cannot wait out the
        lease: `UPDATE spine.provider_health SET probing = false WHERE
        provider = '<p>'`.)"""
        with self._connect() as conn:
            with conn.transaction():
                with conn.cursor() as cur:
                    self._ensure(cur)
                    cur.execute(
                        "SELECT opened_at IS NULL, "
                        "  (opened_at IS NOT NULL AND "
                        "   now() - opened_at >= make_interval(secs => %s)), "
                        "  (probing AND "
                        "   now() - updated_at < make_interval(secs => %s)) "
                        "FROM spine.provider_health WHERE provider = %s "
                        "FOR UPDATE",
                        (BREAKER["open_seconds"], BREAKER["probe_lease_seconds"],
                         self.provider))
                    closed, past_window, probe_live = cur.fetchone()
                    if closed:
                        return (True, False)
                    if not past_window:
                        return (False, False)
                    if probe_live:
                        return (False, False)
                    # not probing, OR a STALE probe (holder dead past the
                    # lease): re-take a fresh token — this re-stamps
                    # updated_at, so a stranded latch cannot outlive the lease.
                    cur.execute("UPDATE spine.provider_health SET "
                                "probing = true, updated_at = now() "
                                "WHERE provider = %s", (self.provider,))
                    return (True, True)

    def release_probe(self) -> None:
        """Give back a token that never went ON THE WIRE (a not-dispatched
        step). Call ONLY from the step whose `admit` reported spending it."""
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute("UPDATE spine.provider_health SET probing = false, "
                            "updated_at = now() WHERE provider = %s",
                            (self.provider,))
