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

CONNECTIONS: a caller supplies a zero-arg `connect()` factory; each op runs
in its own short transaction on its own connection, so the pipeline's
concurrent daemon-thread `record`s never share one. **Ceiling, named:** that
is one connect per outcome — fine for the walking skeleton; a pooled
`connect` is the upgrade if record volume ever demands it.
"""
from __future__ import annotations

import time

from psycopg.types.json import Json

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


class DbProviderHealth:
    """A drop-in for `ProviderHealth` (`record`/`is_open`/`admit`/
    `release_probe`) backed by `spine.provider_health`."""

    def __init__(self, connect, provider: str = HEALTH_PROVIDER):
        #: a zero-arg callable returning a fresh connection (autocommit is
        #: fine — the read-modify-write ops open their own `transaction()`).
        self._connect = connect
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

    def record_observed(self, ok, latency_ms, observation):
        """One unchanged record, observed after its connection/transaction exit.

        The interval bounds commit completion, not an exact DB commit clock or
        a historical locked-state snapshot. No final rolling window is adopted
        as this invocation's private historical state.
        """
        if observation.provider_key != self.provider:
            raise ValueError('observation provider differs from durable health provider')
        started = time.monotonic()
        self.record(ok, latency_ms)
        observation.emit('health_record', ok=ok, latency_ms=latency_ms,
                         operation_started_t=started, durable_commit_completed=True)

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
        return bool(row[0]) if row else False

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
