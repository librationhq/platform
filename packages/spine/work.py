"""Whose fault is an error: the item's own, or the database's?

A step that walks a list asks this before it gives an item up. An item given
up because the database was busy is healthy work, lost for good. So only an
error that says something about the ITEM may cost the item.
"""
from enum import Enum

import psycopg


class Fault(Enum):
    #: The database or this machine could not do it now. The same item is
    #: tried again on the next pass, and this never counts against it.
    PASSING = "passing"
    #: Nothing more can be read or written here: undo, connect again.
    GONE = "connection gone"
    #: Code, schema and rights do not fit together, or a trigger or an index
    #: is broken. Waiting does not heal it, and the item did not cause it.
    RELEASE = "release broken"
    #: The item fails again on the next pass; the one behind it may not.
    ITEM = "the item's own"


#: By SQLSTATE, or by its class (the first two characters), and only where
#: the driver's own exception class would mislead; `whose_fault` has the rest.
_BY_SQLSTATE = {
    # Too large or too deep for the server: this row, on every pass.
    "54": Fault.ITEM,
    **dict.fromkeys((
        # no such column, table, function, right, schema or statement
        "42", "3F", "26", "0A",
        # a trigger or a function that does what it may not
        "27", "2D", "2F", "38", "39", "55000",
        # a damaged index, or a fault the server cannot name
        "XX",
    ), Fault.RELEASE),
}

#: `intake/damper.py`'s `WORLD`: what says nothing about the item.
_PASSING = (psycopg.OperationalError, psycopg.InternalError,
            psycopg.InterfaceError, OSError, MemoryError)


def whose_fault(exc: BaseException, conn=None) -> Fault:
    """The one table. What it does not know stays the item's own fault.

    Asked after the item's own savepoint has rolled back. `conn` is gone only
    on an exact `True`, so a stand-in is never gone by accident."""
    if (getattr(conn, "closed", False) is True
            or getattr(conn, "broken", False) is True):
        return Fault.GONE
    code = getattr(exc, "sqlstate", None) or ""
    known = _BY_SQLSTATE.get(code) or _BY_SQLSTATE.get(code[:2])
    if known is not None:
        return known
    return Fault.PASSING if isinstance(exc, _PASSING) else Fault.ITEM
