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
notices, the resumed ones, the released ones and the ride-back asks. `send.py` only asks `spent()` and says when a
row goes out (`handing_over`); it reads no clock of its own (`tests/test_send_clock.py`). A witness hands in a budget
on its own clock, so the inequality is witnessed by construction, never by how fast a machine is.

**A BEAT WITH REPORTS TO READ SENDS WHAT IS URGENT IN PASSES OF ITS OWN, EACH WITH ITS OWN CLOCK AND BUDGET.** Reading
ten reports can take minutes, so one stamp and one budget over all of it would break the inequality above: the last
pass would move rows with a stamp already past the sweep, and a second worker would steal its live calls. So
`worker.beat` reads the send clock and builds a budget again for each pass, and hands each pass only what the passes
before it left of `SEND_BUDGET_SECONDS`: texts hold back the rest of the beat (the pages above all) no longer than they
did in one pass. What a pass took is counted from its FIRST ROW (`sending`), not from its start: what it read before
that (the due rows, the day's count of people) the next pass must read again, and a campus where that reading outlasts
the early share would otherwise text nobody for as long as reports keep coming. The passes among the reports share
`EARLY_SEND_SECONDS`, their reading included, by `yield_after`, and send harm corrections and life-safety notices
alone; the rest is kept for the pass after the last report, which sends everything. An early pass that has used its
share YIELDS, which reads as a stop and never as a spent budget: a spent budget fails the rows that have waited past
`send.NOT_ATTEMPTED_BOUND`, and this beat still has seconds to send them in. For the same reason it fails no row
because the wire cannot be reached (`yields`): the last pass asks the wire again. And it yields where a notice that
still waits could not go (`give_way`): a freeze lifted a moment later would let the next one take its people's place
under the day's cap, or its seconds.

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

#: PROVISIONAL (ruling 72; not yet registered, as above): how much of it the send passes among a beat's reports may
#: use. The rest is for the pass after the last report, in the dispatch organ's own order: what is still queued of a
#: life-safety notice goes first, then a life-safety notice approved while the reports were read.
EARLY_SEND_SECONDS = 20.0


class SendBudget:
    """`spent()` once `seconds` have passed on `clock` since construction, or once `stop()` says so.

    `clock` is a monotonic clock (the process's by default; a witness passes its own); `stop` is the worker's stop
    flag, or None. `yield_after`: seconds after which this pass yields to a later one of the same beat (above)."""

    def __init__(self, seconds: float, *, clock=time.monotonic, stop=None, yield_after: float | None = None):
        self._seconds, self._clock, self._stop = float(seconds), clock, stop
        self._yield_after = yield_after
        self._started = clock()
        self._first_row = None
        self._stopped = False

    @property
    def clock(self):
        """The clock this budget runs on, read-only (#946): `worker.beat` hands it to page delivery's one judgment
        per beat, which times each page try's wire calls on it and never asks `spent()`."""
        return self._clock

    def elapsed(self) -> float:
        """Seconds since this budget began: what its pass cost the beat."""
        return self._clock() - self._started

    def handing_over(self) -> None:
        """A row is about to be handed to the wire. The first one is where this pass begins to send."""
        if self._first_row is None:
            self._first_row = self._clock()

    def sending(self) -> float:
        """Seconds since the first row was handed over, 0 when none was: what this pass took of the beat's sending."""
        return 0.0 if self._first_row is None else self._clock() - self._first_row

    def yields(self) -> bool:
        """True when a later pass of the same beat follows this one: what this one cannot do, that one tries again."""
        return self._yield_after is not None

    def give_way(self) -> None:
        """A notice that still waits could not go. When a later pass of the same beat follows, this one yields here, so
        that nothing which ranks behind that notice goes ahead of it; the last pass goes on, as a single pass does."""
        if self.yields():
            self._stopped = True

    def stopped(self) -> bool:
        """True when the worker's stop flag (`stop()`) fired (#945), or this pass has yielded: distinct
        from time exhaustion so a stopping worker moves no further row (F9)
        while a live worker whose time budget was spent elsewhere may still
        fail rows already past `NOT_ATTEMPTED_BOUND` without opening a wire.
        Latches once fired so `stop()` is never double-invoked."""
        if self._stopped:
            return True
        if self._stop is not None and bool(self._stop()):
            self._stopped = True
            return True
        if self._yield_after is not None and self.elapsed() >= self._yield_after:
            self._stopped = True
            return True
        return False

    def spent(self) -> bool:
        if self.stopped():
            return True
        return self.elapsed() >= self._seconds
