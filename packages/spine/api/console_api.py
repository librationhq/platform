"""The operator console's OWN read edge.

PILOT ARC A · phase 1.

**WHY A SEPARATE MODULE AND NOT MORE OF `app.py`.** Two pilot arcs are
building at once and `app.py` is the file they would both edit. Every console
route from here on lands in this file, so the shared surface is exactly ONE
line in `app.py` (`app.include_router(console_router)`) instead of one hunk
per route. The two routes that already exist there (`/api/console/queue`,
`/api/console/cards/{card_id}/evidence`, `app.py:340` and `:357`) are left
where they are — moving them would be a large diff in the shared file to buy
tidiness, which is the trade this boundary exists to refuse.

**AUTH: UNAUTHENTICATED, AND THAT IS THE DECLARED HOUSE POSTURE, NOT AN
OVERSIGHT** — the same sentence `app.py:376-378` writes for the sibling
console reads: §6 puts SSO in Phase 2, so there is no session layer to
authenticate against and `_witnessed_tier()` returns `unverified` for the same
reason. **But the console is an OPERATOR surface and this route is a wider
posture than the queue's**: it reports whether the campus's sends are frozen
and names the human who threw the switch. That is not reporter data and not
person-data, but it is operational intelligence about a campus's safety
machinery. FLAGGED FOR THE FOUNDER — the recommendation is written up in the
pilot arc A report; nothing here decides it.
"""
from __future__ import annotations

import os
from contextlib import contextmanager

import psycopg
from fastapi import APIRouter

from packages.spine.console.posture import SendPosture, read_send_posture

router = APIRouter(prefix="/api/console", tags=["console"])


# ponytail: `app.py` has the identical pair. It is not imported from there
# because `app.py` imports THIS module, and the cycle is worse than six lines
# of psycopg boilerplate over the same env var. The day a third module needs
# it, lift both into `packages/spine/api/db.py` and let all three import it —
# that edit is cheap; making it today would mean a bigger diff in the one file
# two arcs share.
def _dsn() -> str:
    return os.environ["SPINE_DATABASE_URL"]


@contextmanager
def _conn():
    conn = psycopg.connect(_dsn(), autocommit=True)
    try:
        yield conn
    finally:
        conn.close()


@router.get("/send-posture", response_model=SendPosture)
def console_send_posture() -> SendPosture:
    """The rail's `Sends` row — may this campus send right now, and if not,
    who stopped it and why.

    A READ, and only a read. Throwing or lifting a freeze is
    `notify/freeze.py::set_freeze`, it is the gravest control in the product,
    and it belongs to phase 3 — behind a cover, a 3-second hold, a name and a
    typed reason (DESIGN.md §5.8). This endpoint cannot change the switch and
    is not a step toward one.

    It reproduces the dispatch fence's predicate exactly, defaults and all,
    because a rail that says `open` while the fence refuses every send is a
    worse failure than a rail that says nothing —
    `test_console_posture.py::test_the_display_AGREES_with_the_fences_own_sql`
    reads the fence's SQL out of `notify/send.py` and holds the two together.
    """
    tenant_id = os.environ["SPINE_TENANT_ID"]
    with _conn() as conn:
        return read_send_posture(conn, tenant_id=tenant_id)
