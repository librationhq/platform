"""One page of a console list: `PAGE_SIZE` rows, and what they are a page of.

The access record of a look names every row it served and holds 4,096 values at
most (`access._MAX_JSON_NODES`), so a list without an end stops answering when it
is longest. A page is asked for by name: a client that names none gets the whole
list, because it could not say that rows are missing.

A page starts after a PLACE in the list's order, not at a row number: rows that
arrive or leave between two pages make no other row be skipped or met twice.
"""
from __future__ import annotations

import re

from pydantic import BaseModel, ConfigDict

PAGE_SIZE = 100

#: A row's place: its rank (0 or more), its moment in microseconds since 1970,
#: its id. It travels in a URL, so it names no person.
Place = tuple[int, int, str]

#: Before every row, because no rank is below 0: the first page starts here.
FIRST: Place = (-1, 0, "00000000-0000-0000-0000-000000000000")

_PLACE = re.compile(
    r"([0-9]{1,2})_(-?[0-9]{1,18})_"
    r"([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})")


class ListPage(BaseModel):
    """What the rows beside it are of the whole list, read in one statement with them."""

    model_config = ConfigDict(extra="forbid")

    #: Every row of the list, on this page or not.
    total: int
    #: How many of them come before this page.
    before: int
    #: The place the next page starts after; None when this page ends the list.
    next_after: str | None


def parse_place(raw: str) -> Place:
    """Read a `next_after`, or '' for the first page. Raises `ValueError`."""
    if raw == "":
        return FIRST
    match = _PLACE.fullmatch(raw)
    if match is None:
        raise ValueError("not the place of a page")
    return int(match[1]), int(match[2]), match[3]


def read_page(cur, *, open_rows: str, body: str, params: dict,
              after: Place) -> tuple[list[tuple], ListPage]:
    """The page after `after`: the `body` of each row, and the page's own facts.

    `open_rows` selects `rank, moment, id` of every row of the list, and `body`
    the served columns of the one row `cut.id`; both are SQL of the calling module,
    never input. The count looks at every row of the list; `body` runs for the page.
    """
    cur.execute(
        "WITH open_rows AS MATERIALIZED (" + open_rows + "), "
        "cut AS (SELECT * FROM open_rows WHERE (rank, moment, id) "
        "> (%(p_rank)s::int, %(p_moment)s::bigint, %(p_id)s::uuid) "
        "ORDER BY rank, moment, id LIMIT %(p_size)s) "
        "SELECT (SELECT count(*) FROM open_rows), "
        "(SELECT count(*) FROM open_rows WHERE (rank, moment, id) "
        "<= (%(p_rank)s::int, %(p_moment)s::bigint, %(p_id)s::uuid)), "
        "cut.*, body.* "
        # One row even when the page is empty: it carries the counts.
        "FROM (VALUES (1)) AS always (one) LEFT JOIN cut ON true "
        "LEFT JOIN LATERAL (" + body + ") AS body ON true "
        "ORDER BY cut.rank, cut.moment, cut.id",
        {**params, "p_rank": after[0], "p_moment": after[1], "p_id": after[2],
         "p_size": PAGE_SIZE})
    found = cur.fetchall()
    total, before = found[0][:2]
    rows = [row[2:] for row in found if row[4] is not None]
    more = before + len(rows) < total
    return [row[3:] for row in rows], ListPage(
        total=total, before=before,
        next_after="{}_{}_{}".format(*rows[-1][:3]) if more else None)
