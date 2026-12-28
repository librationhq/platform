"""Reads the one statement `run_send` writes a notice's delivery rows with, for
stand-ins that have no database.

The rows come out as the table would hold them, each value under the name of
its COLUMN: the names are followed from the column list through the SELECT to
the array each one is taken from, so two arrays given in the wrong order, or a
column fed from the wrong one, shows in the row. A statement of another shape
is refused, never guessed at. DB-free on purpose."""
from __future__ import annotations

import re

_NAMES = r"[a-z_]+(?:, [a-z_]+)*"
_SHAPE = re.compile(
    rf"INSERT INTO spine\.delivery_projections \((?P<columns>{_NAMES})\) "
    r"SELECT (?P<taken>.+) FROM unnest\((?P<arrays>.+)\) "
    rf"AS (?P<alias>[a-z_]+)\((?P<fields>{_NAMES})\)")
_NEVER_NULL = ("tenant_id", "notice_id", "recipient_ref", "channel", "state",
               "created_at", "updated_at")


def minted_rows(sql: str, args) -> list[dict]:
    """Every row the statement writes, in the order it writes them."""
    shape = _SHAPE.fullmatch(sql)
    if shape is None:
        raise AssertionError(f"not the statement the mint writes: {sql!r}")
    columns, taken, arrays, fields = (
        shape[part].split(", ") for part in
        ("columns", "taken", "arrays", "fields"))
    given, lists = args[:len(args) - len(arrays)], args[len(args) - len(arrays):]
    if (len(taken) != len(columns) or len(fields) != len(arrays)
            or taken.count("%s") != len(given)
            or not all(re.fullmatch(r"%s::(text|timestamptz)\[\]", a)
                       for a in arrays)):
        raise AssertionError(f"its names and its values do not match: {sql!r}")
    rows, keys = [], set()
    # `strict`: the server would fill a shorter array up with NULL.
    for leg in zip(*lists, strict=True):
        field = {f"{shape['alias']}.{name}": value
                 for name, value in zip(fields, leg)}
        scalars = iter(given)
        row = {column: next(scalars) if source == "%s" else field[source]
               for column, source in zip(columns, taken)}
        key = tuple(str(row[k]) for k in
                    ("tenant_id", "notice_id", "recipient_ref", "channel"))
        if key in keys or any(row[k] is None for k in _NEVER_NULL):
            raise AssertionError(f"the table refuses this row: {row}")
        keys.add(key)
        rows.append(row)
    return rows
