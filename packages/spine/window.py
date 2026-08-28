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

import json
from datetime import datetime, time
from zoneinfo import ZoneInfo


def assemble_window(conn, *, tenant_id: str):
    """`(window_at, None)` or `(None, the-honest-reason)`."""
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
        if now.tzinfo is None:
            # astimezone on a naive datetime assumes the WORKER HOST's
            # zone — the tenant's clock silently replaced by the box's
            # (the door's #6). Every production caller passes aware
            # (beat's now is timezone.utc); a future naive one fails
            # HERE, not in a misfiled card.
            raise ValueError("window_at needs an aware datetime — a "
                             "naive one would read the host's clock, "
                             "not the campus's")
        local = now.astimezone(tz)
        if weekdays_only and local.weekday() >= 5:
            return "after_hours"
        return ("business_hours"
                if open_t <= local.time() < close_t else "after_hours")

    return window_at, None
