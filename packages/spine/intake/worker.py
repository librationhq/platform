"""The STANDING drain — the half of §5.0 step 4 the arrival path cannot be.

The opportunistic drain inside `submit_report` carries the queue forward
only when A MEMBER ARRIVES. That is backwards for the failure it has to
survive: when the flood STOPS, the queue stays full and there is nobody
left to drain it — and the surface has already told those reporters
"received — it will be picked up". A queue whose only drainer is the
next arrival stalls exactly when the surge ends.

RATE, NOT SPEED — the ponytail note in damper.py, made law here. This
worker must NOT drain faster than the window admits. §5.0 step 4's limit
exists because unbounded `unverified` intake × per-tripwire
handoff-with-human-confirmation is a denial of service on the campus
safety desk (SEC-5). A worker that empties the queue as fast as it can
lands the whole flood on the desk anyway: it would MOVE the flood, not
damp it.

**AND THE FIRST VERSION OF THIS FILE GOT THAT WRONG THREE WAYS, every
one found by a door and MEASURED, so the shape below is the shape that
survived:**

  · it computed a per-tick BUDGET as the SUM of each queued channel's
    headroom, while `drain_overflow` claims channel-AGNOSTICALLY — so
    channel B's budget was spent on channel A's rows and the cap
    MULTIPLIED by the number of queued channels (six channels → 120
    landed against a cap of 20);
  · it took NO LOCK, re-opening the exact race door F6 closed on the
    arrival path — four concurrent ticks landed 80 against a cap of 20,
    each individually reporting "drained 20, budget 20". `FOR UPDATE
    SKIP LOCKED` prevents double-LANDING; it says nothing about RATE,
    and the first version conflated the two;
  · it recomputed `cap - landed` for itself instead of asking the module
    that owns the rule, so a change to the admission law would have
    moved the arrival path and left the worker on the old one.

The cure was to stop inventing a budget and instead be **exactly as
disciplined as an arrival, once per row**: take the same advisory lock
on the same key, re-read the headroom INSIDE that lock, drain a single
row. Read-decide-act is then serial against arrivals and against other
workers, which is what a cap means. The loop bound below is a courtesy
to the tick's wall-clock, not the safety property.

THE TRIGGER IS NOT THE POINT. Today it is a plain sleep loop
(`python -m packages.spine.intake.worker`). D-080 chose procrastinate and
its own decision docket places "schema placement for the queue-plane
tables + the worker role's grants" at the FIRST ORCHESTRATOR SLICE — not
here. `drain_tick` is the part that carries the law, and because it now
locks, it stays correct when procrastinate runs several workers, which
is procrastinate's default.

ONE TENANT PER PROCESS, like the API: a worker cannot enumerate tenants
for itself — `spine.tenants` is FORCE-RLS'd and a context-free session
correctly sees zero rows — so multi-tenant scheduling is the
orchestrator's job, not a privilege this process should hold. A second
tenant needs a second worker until that slice lands.

WHAT NOTHING HERE WATCHES, named because it is this file's job now: if
arrivals hold the window at the cap, headroom stays 0 and the queue
grows without bound — the growth condition door R3 named in damper.py.
This worker will not fix that and cannot detect it. Leg 4's
Registry-seeded queue-age alarm is what is supposed to, and it is PARKED
as Q-6; `overflow_age_seconds` is printed every tick so the reading at
least reaches a log.
"""
import os
import time

import psycopg

from packages.spine.intake import damper

# ponytail: the tick interval is NOT a rate limit and must never be
# mistaken for one — the WINDOW is, and it is enforced per row under the
# lock below. A shorter interval only makes the queue drain sooner
# within the same budget; a longer one only makes it drain later.
TICK_SECONDS = 5

# A world failure (the drain re-raises those by design — they say nothing
# about the row) must not kill the standing worker. It backs off,
# RECONNECTS, and tries again; the rows stay queued and claimable.
BACKOFF_SECONDS = 30

# Wall-clock courtesy, not the safety property: the cap is enforced per
# row under the lock. This only stops one tick from running long.
MAX_ROWS_PER_TICK = 50


def _queued_channels(conn, *, tenant_id: str) -> list[str]:
    """The channels with something waiting.

    A row whose payload carries NO usable `source_channel`, or one
    outside the law's vocabulary, used to be invisible here — and since
    the tick only considers channels it can see, such a row NEVER
    DRAINED: it sat forever, age climbing, while the tick reported
    `drained 0`. That is a stall the opportunistic drain does not have,
    because it claims channel-agnostically, and leg 2 must not be weaker
    than the path it supplements. So an unrecognised row widens the
    lock/headroom set to EVERY allowed channel — the most restrictive
    reading available — and the row is claimed and quarantined like any
    other poison instead of haunting the queue.

    ponytail: O(queue) per tick, because `source_channel` lives inside
    the payload rather than in a column. Deliberate and docketed — the
    cure is to promote it to a column when a SECOND intake channel
    lands, at which point the claim itself can be channel-scoped and
    this whole dance disappears. It runs on a background tick, never on
    a member's arrival path.
    """
    with conn.cursor() as cur:
        cur.execute(
            "SELECT DISTINCT payload->>'source_channel' "
            "FROM spine.intake_overflow WHERE tenant_id = %s", (tenant_id,))
        seen = {r[0] for r in cur.fetchall()}
    if not seen:
        return []
    if seen - damper.ALLOWED_CHANNELS:
        return sorted(damper.ALLOWED_CHANNELS)
    return sorted(seen)


def drain_tick(conn, *, tenant_id: str) -> dict:
    """One standing pass. Never lands more than the window admits."""
    channels = _queued_channels(conn, tenant_id=tenant_id)
    drained = []
    for _ in range(MAX_ROWS_PER_TICK):
        if not channels:
            break
        got = None
        with conn.transaction():
            # The arrival path's own lock, same key, taken in sorted
            # order so a worker holding several can never deadlock
            # against another — an arrival only ever holds one, so no
            # cycle exists.
            with conn.cursor() as cur:
                for channel in channels:
                    cur.execute(
                        "SELECT pg_advisory_xact_lock(hashtext(%s))",
                        (f"{tenant_id}:{channel}",))
            # Re-read INSIDE the lock. This is the entire safety
            # property: the claim is channel-agnostic, so the row about
            # to be taken may belong to ANY queued channel, and only the
            # MINIMUM headroom is safe for all of them.
            room = min(damper.headroom(conn, tenant_id=tenant_id,
                                       source_channel=c) for c in channels)
            if room > 0:
                got = damper.drain_overflow(conn, tenant_id=tenant_id,
                                            limit=1)
        if not got:
            break
        drained += got
    return {"drained": len(drained), "channels": len(channels),
            "age_seconds": damper.overflow_age_seconds(
                conn, tenant_id=tenant_id)}


def _connect(dsn: str, tenant_id: str):
    conn = psycopg.connect(dsn, autocommit=True)
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                    (tenant_id,))
    return conn


def run_forever(dsn: str, *, tenant_id: str,
                interval: int = TICK_SECONDS) -> None:  # pragma: no cover
    """The standing loop. RECONNECTS on a world failure.

    The first version connected ONCE, outside the loop, and caught world
    failures to back off and retry. A door restarted PostgreSQL under it
    and watched every later tick raise against the corpse — forever —
    while the process stayed up and its own log said "backing off". That
    is precisely the state this file exists to abolish ("nobody left to
    drain it"), with a liveness probe reporting healthy.

    So a world failure now means the CONNECTION too. The reconnect goes
    through `_connect`, which re-applies the tenant context: a bare
    `psycopg.connect` would come back RLS-blind, see zero rows, and
    report `drained: 0` forever — trading a loud stall for a silent one,
    which is worse.

    The asymmetry is deliberate: anything OUTSIDE `damper.WORLD` (schema
    skew raising ProgrammingError, say) is NOT caught and ends the
    process. A supervisor restarting a dead worker is recoverable; a
    worker that wedges quietly is not.
    """
    conn = _connect(dsn, tenant_id)
    while True:
        try:
            out = drain_tick(conn, tenant_id=tenant_id)
            if out["drained"] or out["age_seconds"]:
                print(f"drain: {out['drained']} landed across "
                      f"{out['channels']} channel(s), oldest queued "
                      f"{out['age_seconds']}s", flush=True)
            time.sleep(interval)
        except damper.WORLD as exc:
            print(f"drain: the world failed ({type(exc).__name__}) — "
                  f"reconnecting in {BACKOFF_SECONDS}s", flush=True)
            time.sleep(BACKOFF_SECONDS)
            try:
                conn.close()
            except Exception:
                pass
            conn = _connect(dsn, tenant_id)


if __name__ == "__main__":  # pragma: no cover
    # The SAME variable the API reads — a worker that invented its own
    # name meant copying the API's environment got a KeyError at boot.
    run_forever(os.environ["SPINE_DATABASE_URL"],
                tenant_id=os.environ["SPINE_TENANT_ID"])
