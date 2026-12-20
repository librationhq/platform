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


class SendBudget:
    """`spent()` once `seconds` have passed on `clock` since construction, or once `stop()` says so.

    `clock` is a monotonic clock (the process's by default; a witness passes its own); `stop` is the worker's stop
    flag, or None."""

    def __init__(self, seconds: float, *, clock=time.monotonic, stop=None):
        self._seconds, self._clock, self._stop = float(seconds), clock, stop
        self._started = clock()
        self._stopped = False

    @property
    def clock(self):
        """The clock this budget runs on, read-only (#946): `worker.beat` hands it to page delivery's one judgment
        per beat, which times each page try's wire calls on it and never asks `spent()`."""
        return self._clock

    def stopped(self) -> bool:
        """True when the worker's stop flag (`stop()`) fired (#945): distinct
        from time exhaustion so a stopping worker moves no further row (F9)
        while a live worker whose time budget was spent elsewhere may still
        fail rows already past `NOT_ATTEMPTED_BOUND` without opening a wire.
        Latches once fired so `stop()` is never double-invoked."""
        if self._stopped:
            return True
        if self._stop is not None and bool(self._stop()):
            self._stopped = True
            return True
        return False

    def spent(self) -> bool:
        if self.stopped():
            return True
        return self._clock() - self._started >= self._seconds
