"""`each`, the walk through a list of work: one item that fails does not stop
the others, and its error is still the step's error.
"""
import logging
from dataclasses import dataclass, field

import psycopg


log = logging.getLogger(__name__)

#: So many items in a row that the DATABASE could not do end a walk: each may
#: have cost a whole time limit, and so would each one behind them.
_IN_A_ROW = 3
#: What the driver files under the database's trouble (`OperationalError`,
#: `InternalError`) though it says nothing about the next item: an SQLSTATE,
#: or its class (the first two characters).
_NOT_SICK = (
    # Somebody else held the item's rows (a lock, a deadlock, a serialization
    # failure): three such at the head of a list would hide the rest of it.
    "55P03", "40P01", "40001",
    # Too large or too deep for the server: this row, on every pass.
    "54",
    # A trigger or a function that does what it may not, a damaged index, or
    # a fault the server cannot name.
    "27", "2D", "2F", "38", "39", "55000", "XX",
)
#: How many failed items the log names.
_NAMED = 20


@dataclass
class Outcome:
    """What one walk did; `raise_first` ends the step with it."""
    #: What `do` returned, added up.
    moved: int = 0
    #: (its name, the type of its error) of each item that failed.
    failed: list = field(default_factory=list)
    #: Neither: the walk ended before them, and they stay on their list.
    left: int = 0
    #: The first error itself.
    first: Exception | None = None


def each(conn, items, do, *, name=None, stop=None) -> Outcome:
    """`do(item)` for every item of a list, in order: one that fails is noted
    and the next one still has its turn. THE CALLER ENDS WITH `raise_first`,
    so the step fails as it did before, only later.

    `items` is the list or the function that reads it: a list that cannot be
    read is a failure of this walk, and the caller's next walk still runs.
    `do` opens its own transaction and returns how much it moved. `name`
    names an item for the log; without it a failure is only counted there.

    Three things end a walk early:
      - a connection that is gone, or this machine (`OSError`,
        `MemoryError`): raised at once;
      - `stop()` answers true: the worker was asked to stop;
      - `_IN_A_ROW` items in a row that the database could not do.
    There is no time budget, on purpose: on a list its items stay on, a
    budget would do the same first ones on every pass."""
    out, todo, well, in_a_row = Outcome(), (), 0, 0

    def note(named, exc) -> int:
        # gone only on an exact `True`: a stand-in is never gone by accident
        if (getattr(conn, "closed", False) is True
                or getattr(conn, "broken", False) is True
                or isinstance(exc, (psycopg.InterfaceError, OSError,
                                    MemoryError))):
            raise exc
        if out.first is None:
            out.first = exc
        out.failed.append((named, type(exc).__name__))
        if (isinstance(exc, (psycopg.OperationalError, psycopg.InternalError))
                and not (exc.sqlstate or "").startswith(_NOT_SICK)):
            return in_a_row + 1
        return 0

    try:
        try:
            todo = items() if callable(items) else items
        except Exception as exc:  # noqa: BLE001 — noted, raised later
            note("the list", exc)
        for item in todo:
            if in_a_row == _IN_A_ROW or (stop is not None and stop()):
                break
            try:
                out.moved += do(item) or 0
                well, in_a_row = well + 1, 0
            except Exception as exc:  # noqa: BLE001 — noted, raised later
                in_a_row = note(name and name(item), exc)
    finally:
        out.left = max(0, len(todo) - well - len(out.failed))
        if out.failed or out.left:
            log.warning(
                "%s: %d failed, %d went well, %d left: %s",
                getattr(do, "__qualname__", "each"), len(out.failed), well,
                out.left,
                ", ".join(f"{named} {kind}" if named else kind
                          for named, kind in out.failed[:_NAMED]))
    return out


def raise_first(report: dict, *outcomes: Outcome) -> dict:
    """`report` of what these walks moved; or, when an item failed, the first
    error itself, which brings `report` along as its `walked`."""
    for out in outcomes:
        if out.first is not None:
            out.first.walked = report
            raise out.first
    return report
