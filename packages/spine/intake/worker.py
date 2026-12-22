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
    headroom, while the claim was channel-AGNOSTIC — so channel B's
    budget was spent on channel A's rows and the cap MULTIPLIED (six
    channels → 120 landed against a cap of 20);
  · it took NO LOCK, re-opening the exact race door F6 closed on the
    arrival path — four concurrent ticks landed 80 against a cap of 20,
    each individually reporting "drained 20, budget 20";
  · it recomputed `cap - landed` for itself instead of asking the module
    that owns the rule;
  · and then the CURE for the first of those — take the MINIMUM headroom
    across queued channels — turned the cap from a CEILING into a GATE.
    One channel at its cap froze every other channel's queue: twenty
    member reports, twenty free slots, nothing draining, and a
    `tripwire_lexicon` report ("a fire in the east stairwell, someone
    trapped") still queued after twenty consecutive ticks.

**THERE WAS NO THIRD MOVE, and that was the finding.** The cap is
`tenant × channel × tier × window`; the claim was scoped to `tenant`
alone. A caller deciding how many rows to drain was deciding a
per-channel budget for rows it could not aim — guess high and the cap
multiplies, guess low and the queue stalls. Migration 0010 fixed the
axis instead: `source_channel` is a COLUMN, the claim is scoped to it,
and this worker now drains ONE CHANNEL AT A TIME under THAT CHANNEL's
own lock. Both horns disappear because the mismatch that created them
is gone.

What remains is to be **exactly as disciplined as an arrival, once per
row**: take the same advisory lock on the same key — now ONE key, the
channel being drained — re-read that channel's headroom INSIDE the lock,
and drain a single row of that channel. Read-decide-act is serial
against arrivals and against other workers, which is what a cap means.
The loop bound below is a courtesy to the tick's wall-clock, not the
safety property.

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
from packages.spine.intake.intake import _require_canonical_uuid
from packages.spine.tenancy import assert_session_tenant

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
# row, per channel, under that channel's lock. This only stops one tick
# from running long.
MAX_ROWS_PER_CHANNEL = 50


def _queued_channels(conn, *, tenant_id: str) -> list[str]:
    """The channels with something waiting.

    Reads the COLUMN now (0010), not the payload, so this is an index
    read rather than a scan — and rows with no usable channel simply do
    not appear, because `sweep_unchanneled` has already carried them to
    the dead-letter where they belong.
    """
    tenant_id = _require_canonical_uuid(tenant_id, field="tenant_id")
    with damper._read_snapshot(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                # `damper.ACTIVE`: a done row keeps its channel (ruling 160)
                # and is not waiting, so it names no channel to drain.
                "SELECT DISTINCT source_channel FROM spine.intake_overflow "
                "WHERE tenant_id = %s AND source_channel IS NOT NULL AND "
                + damper.ACTIVE, (tenant_id,))
            return sorted(r[0] for r in cur.fetchall())


def _still_queued(conn, *, tenant_id: str, channel: str) -> bool:
    tenant_id = _require_canonical_uuid(tenant_id, field="tenant_id")
    with damper._read_snapshot(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            damper._require_storable_text(channel, field="channel")
            cur.execute(
                # `not_before` matters here too: without it a channel
                # holding only DEFERRED rows looked "still queued", so the
                # tick retried its full budget — taking the arrival lock
                # each time — and drained nothing.
                # …and `damper.ACTIVE`, or a channel whose rows are all DONE
                # (ruling 160: kept, marked, scrubbed) would look queued forever.
                "SELECT 1 FROM spine.intake_overflow WHERE tenant_id = %s "
                "AND source_channel = %s AND " + damper.ACTIVE + " "
                "AND (not_before IS NULL OR not_before <= now()) LIMIT 1",
                (tenant_id, channel))
            return cur.fetchone() is not None


def drain_tick(conn, *, tenant_id: str) -> dict:
    """One standing pass. Never lands more than each window admits."""
    tenant_id = _require_canonical_uuid(tenant_id, field="tenant_id")
    with damper._read_snapshot(conn, require_snapshot_isolation=False):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
    # Rows that name no usable channel are dead-lettered FIRST and
    # OUTSIDE the rate path: they cannot land, so they can consume no
    # channel's headroom, and charging them against one is what let a
    # single malformed row freeze a tenant's whole queue.
    swept = damper.sweep_unchanneled(conn, tenant_id=tenant_id)
    # The content-key clock. The write path can only enforce the key it
    # touches, so a tenant that goes quiet — or one whose whole traffic
    # is emergency-worded and therefore carve-out exempt — kept expired
    # digests forever. This is where "expires with the burst" becomes
    # true of the STORE and not just of the counter.
    expired = damper.sweep_expired_keys(conn, tenant_id=tenant_id)
    drained = []
    for channel in _queued_channels(conn, tenant_id=tenant_id):
        for _ in range(MAX_ROWS_PER_CHANNEL):
            got = None
            with conn.transaction():
                # ONE lock: the arrival path's own key for THIS
                # channel. The version before took every queued
                # channel's lock per row, which turned one stuck session
                # into a cross-channel intake hang.
                with conn.cursor() as cur:
                    # TRY, never WAIT. `pg_advisory_xact_lock` has no
                    # timeout, so a client that died mid-submit holding
                    # this key froze every LATER channel in the tick —
                    # measured at twelve seconds and unbounded, with a
                    # `tripwire_lexicon` report waiting behind it and
                    # the worker printing nothing. That is the same harm
                    # the headroom horn caused, wearing the lock axis.
                    # Skipping is free: the loop is idempotent and the
                    # next tick retries.
                    cur.execute(
                        "SELECT pg_try_advisory_xact_lock(hashtext(%s))",
                        (f"{tenant_id}:{channel}",))
                    if not cur.fetchone()[0]:
                        break
                with damper._locked_tx_scope(conn):
                    if damper.headroom(conn, tenant_id=tenant_id,
                                       source_channel=channel) > 0:
                        got = damper.drain_overflow(
                            conn, tenant_id=tenant_id,
                            source_channel=channel, limit=1)
            if got is None:
                break                       # this channel's window is full
            if not got:
                # EMPTY, or that row was poison and was dead-lettered, or
                # another drainer holds it. Distinguish, because
                # conflating them cost a whole tick's drain to one
                # badly-sorted poison row while the window stood open.
                if _still_queued(conn, tenant_id=tenant_id, channel=channel):
                    continue
                break
            drained += got
    return {"drained": len(drained), "swept": swept,
            "expired_keys": expired,
            "age_seconds": damper.overflow_age_seconds(
                conn, tenant_id=tenant_id)}


def _connect(dsn: str, tenant_id: str):
    tenant_id = _require_canonical_uuid(tenant_id, field="tenant_id")
    conn = psycopg.connect(dsn, autocommit=True)
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant_id,))
    except Exception:
        # A connection that never got its tenant context is worse than
        # none. ~~"it would come back RLS-blind and report an empty
        # queue"~~ — RETIRED 2026-08-27 (Movement 3): true only where RLS
        # binds; on the shipped superuser role it would read EVERY
        # campus's queue, full and valid — worse than empty. The GUC is
        # what the tenant predicates and the guard scope by on any role,
        # and it becomes RLS's key on 0116's spine_app.
        conn.close()
        raise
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
    tenant_id = _require_canonical_uuid(tenant_id, field="tenant_id")
    conn = None
    while True:
        try:
            if conn is None:
                conn = _connect(dsn, tenant_id)
            out = drain_tick(conn, tenant_id=tenant_id)
            if (out["drained"] or out["swept"] or out["expired_keys"]
                    or out["age_seconds"] is not None):
                age = out["age_seconds"]
                print(f"drain: {out['drained']} landed, {out['swept']} "
                      f"dead-lettered, {out['expired_keys']} keys expired, "
                      f"queue "
                      + (f"oldest {age:.0f}s" if age is not None
                         else "empty"), flush=True)
            time.sleep(interval)
        except Exception as exc:
            world_exc = damper._find_reconnectable_world_error(exc, conn=conn)
            if world_exc is None:
                raise
            # The CONNECT is inside the try on purpose: it was in this
            # handler once, so an outage lasting longer than one backoff
            # killed the process on the reconnect attempt — while the
            # docstring claimed only non-WORLD errors could do that.
            # Exact-type recursive classification (#3718) also catches
            # `assert_session_tenant()`-wrapped `WORLD` errors,
            # `ExceptionGroup`s carrying `WORLD`, and `_read_snapshot()`
            # dead-connection errors while rejecting `@property __class__`
            # spoofs and non-WORLD errors.
            print(f"drain: the world failed ({type(world_exc).__name__}) — "
                  f"reconnecting in {BACKOFF_SECONDS}s", flush=True)
            try:
                if conn is not None:
                    conn.close()
            except Exception:
                pass
            conn = None
            time.sleep(BACKOFF_SECONDS)


if __name__ == "__main__":  # pragma: no cover
    # The SAME variable the API reads — a worker that invented its own
    # name meant copying the API's environment got a KeyError at boot.
    run_forever(os.environ["SPINE_DATABASE_URL"],
                tenant_id=os.environ["SPINE_TENANT_ID"])
