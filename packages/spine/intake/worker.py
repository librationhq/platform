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
damp it. So a tick's budget is the same headroom the arrival path
computes — `cap - landed_in_window` — and never more. The queue drains
as the window rolls, which is the shape the desk can actually absorb.

The cap needs no enforcement of its own here, and that is worth saying
plainly rather than trusting: a drained submission LANDS as an
`unverified` report, so it counts against the very window the next tick
reads. The budget is self-closing. `test_the_tick_never_lands_more_than
_the_cap_in_one_window` is the proof, not this paragraph.

THE TRIGGER IS NOT THE POINT. Today it is a plain sleep loop
(`python -m packages.spine.intake.worker`). D-080 chose procrastinate and
its own decision docket places "schema placement for the queue-plane
tables + the worker role's grants" at the FIRST ORCHESTRATOR SLICE — not
here. Dragging four `public.procrastinate_*` tables into the DoS-damper
slice merely to obtain a cron trigger would be the tail wagging the dog.
`drain_tick` is the part that carries the law; when the orchestrator
slice lands it becomes an `@app.periodic` body, unchanged.

ONE TENANT PER PROCESS, like the API (D-081's scaffold: the tenant comes
from `SPINE_TENANT_ID`). A worker cannot enumerate tenants for itself —
`spine.tenants` is FORCE-RLS'd and a context-free session correctly sees
zero rows — so multi-tenant scheduling is the orchestrator's job, not a
privilege this process should hold. Named, not hidden: a second tenant
needs a second worker until that slice lands.
"""
import os
import time

import psycopg

from packages.spine.intake import damper

# ponytail: the tick interval is NOT a rate limit and must never be
# mistaken for one — the WINDOW is the rate limit, and it self-enforces.
# A shorter interval only makes the queue drain sooner within the same
# budget; a longer one only makes it drain later.
TICK_SECONDS = 5

# A world failure (the drain re-raises those by design — they say nothing
# about the row) must not kill the standing worker. It backs off and
# tries again; the rows stay queued and claimable.
BACKOFF_SECONDS = 30


def _queued_channels(conn, *, tenant_id: str) -> list[str]:
    """The channels with something waiting.

    ponytail: O(queue) per tick, because `source_channel` lives inside
    the payload rather than in a column. That is deliberate and
    docketed — a payload-expression index would reintroduce the
    pathological scan 0008 removed, and this runs on a background tick,
    never on a member's arrival path. The cure rides the slice that
    lands a SECOND intake channel: promote it to a column and index it.
    """
    with conn.cursor() as cur:
        cur.execute(
            "SELECT DISTINCT payload->>'source_channel' "
            "FROM spine.intake_overflow WHERE tenant_id = %s", (tenant_id,))
        return sorted(r[0] for r in cur.fetchall() if r[0])


def drain_tick(conn, *, tenant_id: str) -> dict:
    """One standing pass. Never lands more than the window admits."""
    drained, budget = [], 0
    for channel in _queued_channels(conn, tenant_id=tenant_id):
        landed, _queued = damper.window_counts(
            conn, tenant_id=tenant_id, source_channel=channel)
        headroom = damper.ADMISSION["unverified_per_window"] - landed
        if headroom <= 0:
            continue
        budget += headroom
        drained += damper.drain_overflow(
            conn, tenant_id=tenant_id, limit=headroom)
    return {"drained": len(drained), "budget": budget,
            "age_seconds": damper.overflow_age_seconds(
                conn, tenant_id=tenant_id)}


def run_forever(dsn: str, *, tenant_id: str,
                interval: int = TICK_SECONDS) -> None:  # pragma: no cover
    conn = psycopg.connect(dsn, autocommit=True)
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                    (tenant_id,))
    while True:
        try:
            out = drain_tick(conn, tenant_id=tenant_id)
            if out["drained"] or out["age_seconds"]:
                print(f"drain: {out['drained']} landed "
                      f"(budget {out['budget']}), oldest queued "
                      f"{out['age_seconds']}s", flush=True)
            time.sleep(interval)
        except damper._WORLD as exc:
            # The world, not the row. Nothing is lost; back off.
            print(f"drain: the world failed ({type(exc).__name__}) — "
                  f"backing off {BACKOFF_SECONDS}s", flush=True)
            time.sleep(BACKOFF_SECONDS)


if __name__ == "__main__":  # pragma: no cover
    run_forever(os.environ["SPINE_DSN"],
                tenant_id=os.environ["SPINE_TENANT_ID"])
