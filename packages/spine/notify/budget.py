"""THE PER-BEAT SEND BUDGET (#502 slice 2): how long one beat's dispatch organ may keep handing rows to the wire.

**WHY IT EXISTS: A SECOND WORKER'S SWEEP MUST NEVER STEAL A LIVE CALL.** Every move the dispatch organ makes is
stamped with the beat's send clock, read ONCE when the organ began (`worker.beat`; `send._move`). A second worker
(two workers, or a rolling restart) calls a row `outcome_ambiguous` once that stamp is `send.SEND_UNKNOWN_SECONDS`
old on ITS send clock (`send.mark_ambiguous`). So what must stay under the sweep is not one call but the organ's
elapsed time before a row's move PLUS that call: the attacker's P-STEAL stole a live call with `2 x total <= sweep`
holding, and the person whose accept was lost would be texted again at 15 minutes. The budget is checked before
each row is handed to the wire; once it is spent the rest stay `queued` for the next beat. With the budget at
`SEND_BUDGET_SECONDS` and one call held to its total by the adapter, the last row is moved before the budget runs
out and its call ends before

    SEND_BUDGET_SECONDS + total  <  send.SEND_UNKNOWN_SECONDS        (30 + 20 = 50 < 60)

so no sweep can see a live row as stuck. `notify/wires.py` refuses the boot of a wire whose total breaks it.

**IT IS HANDED IN, LIKE THE SEND CLOCK, AND NEVER READ INSIDE THE SEND PATHS.** `worker.beat` builds one when its
dispatch organ starts (or takes one a caller passes) and hands it to every send path of that organ: the new
notices, the resumed ones, the released ones and the ride-back asks. `send.py` only asks `spent()`; it reads no
clock of its own (`tests/test_send_clock.py`). A witness hands in a budget on its own clock, so the inequality is
witnessed by construction, never by how fast a machine is.

**IT ALSO HEARS A STOP.** A SIGTERM is honoured between organs (`worker.beat`); the budget the worker builds reads
the same flag, so a stop asked during a fan-out moves no further row.

Page delivery is NOT held by it: a page owed is never put behind the budget, and its lease is on the database's
clock, set at each attempt's own intent (60 s against a 20 s call), so no sweep can steal a page's call.
"""
from __future__ import annotations

import time

#: PROVISIONAL (ruling 72; #502 slice 2; not yet registered: the register of provisional settings is the
#: founder's): seconds a beat's dispatch organ may keep handing rows to the wire. See the inequality above.
SEND_BUDGET_SECONDS = 30.0

#: PROVISIONAL (ruling 72; #945): portion of `SEND_BUDGET_SECONDS` reserved for high-need and harmed recipients
#: when any are waiting on the same beat. Carved OUT of `SEND_BUDGET_SECONDS` (never added above it), so the hard
#: sweep inequality `SEND_BUDGET_SECONDS + total < SEND_UNKNOWN_SECONDS` holds for every row.
HIGH_NEED_RESERVE_SECONDS = 10.0


class SendBudget:
    """`spent(high_need=...)` once the beat's allowance has passed on `clock` since construction, or once `stop()`
    says so.

    `clock` is a monotonic clock (the process's by default; a witness passes its own); `stop` is the worker's stop
    flag, or None. When `reserve_for_high_need()` is active (or `high_need_reserve > 0`), ordinary rows stop at
    `seconds - reserve` while high-need and harmed rows continue up to the hard ceiling `seconds` (#945)."""

    def __init__(self, seconds: float, *, clock=time.monotonic, stop=None,
                 high_need_reserve: float = 0.0):
        self._seconds, self._clock, self._stop = float(seconds), clock, stop
        self._started = clock()
        clamped = max(0.0, min(float(high_need_reserve), max(0.0, self._seconds)))
        self._base_reserve = clamped
        self._reserve = clamped
        self._reserve_holds = 0

    @property
    def clock(self):
        """The clock this budget runs on, read-only (#946): `worker.beat` hands it to page delivery's one judgment
        per beat, which times each page try's wire calls on it and never asks `spent()`."""
        return self._clock

    def stopped(self) -> bool:
        """True when a process stop (SIGTERM/SIGINT) ended this beat early, distinct from elapsed budget."""
        return self._stop is not None and bool(self._stop())

    def reserve_for_high_need(self, seconds: float = HIGH_NEED_RESERVE_SECONDS) -> None:
        """Reserve up to `seconds` (capped at half of this budget) inside `self._seconds` for waiting high-need
        or harmed rows (#945). Reference-counted so nested reserves do not clobber outer ones."""
        cap = max(0.0, self._seconds / 2.0)
        clamped = max(0.0, min(float(seconds), cap))
        self._reserve_holds += 1
        self._reserve = max(self._reserve, clamped)

    def clear_high_need_reserve(self) -> None:
        """Release one dynamic reserve hold, restoring the constructor's baseline once no holds remain."""
        if self._reserve_holds > 0:
            self._reserve_holds -= 1
        if self._reserve_holds == 0:
            self._reserve = self._base_reserve

    def spent(self, *, high_need: bool = False) -> bool:
        if self.stopped():
            return True
        limit = self._seconds if high_need else max(0.0, self._seconds - self._reserve)
        return self._clock() - self._started >= limit

    spent_for = spent


def is_stopped(budget) -> bool:
    """Whether `budget` ended because a process stop was requested (safe for minimal test stubs)."""
    if budget is None:
        return False
    fn = getattr(budget, "stopped", None)
    return bool(fn()) if fn is not None else False


def is_spent(budget, *, high_need: bool = False) -> bool:
    """Ask `budget` whether a row of this need class may start (compatible with zero-arg `spent()` stubs)."""
    if budget is None:
        return False
    fn = getattr(budget, "spent_for", None)
    if fn is not None:
        return bool(fn(high_need=high_need))
    return bool(budget.spent())


def reserve_high_need(budget, seconds: float = HIGH_NEED_RESERVE_SECONDS) -> None:
    """Reserve high-need headroom on `budget` if it supports reservation."""
    fn = getattr(budget, "reserve_for_high_need", None)
    if fn is not None:
        fn(seconds)


def clear_high_need(budget) -> None:
    """Clear dynamic high-need headroom on `budget` if it supports reservation."""
    fn = getattr(budget, "clear_high_need_reserve", None)
    if fn is not None:
        fn()
