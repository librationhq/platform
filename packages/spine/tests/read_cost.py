"""What a shipped read costs: the rows and pages of each statement it sends.

Not a test module: `planned` is for the tests that show how a read grows. It has
a file of its own because the checks admit `db_util.py`, which names the test
database's image, only in a closed form."""
from __future__ import annotations

import re
from typing import NamedTuple
from unittest import mock

import psycopg


class Read(NamedTuple):
    """One statement as the server ran it, seen from one table (`planned`)."""
    role: str       # the role it ran as
    scans: list     # how it scanned the table
    visited: float  # rows of the table it looked at, kept or thrown away
    pages: int      # pages it touched in all, those of its functions included
    indexes: set    # every index in its plan


def _nodes(plan: dict):
    yield plan
    for child in plan.get("Plans", ()):
        yield from _nodes(child)


def planned(read, relation: str, table: str | None = None):
    """Run `read`; return its answer and one `Read` of `table` for each
    statement it sent with `relation` after a FROM or a JOIN. Name `table`
    (without its schema) when `relation` is a view over it.

    Each statement is explained on its own connection, in its own role and with
    its own parameters, just before it runs, and what the explaining did is
    rolled back.

    **THE GROWTH TEST:** the same act on a history and on four times that
    history; `visited` and `pages` may each differ by 10 at most. Compare both:
    `visited` cannot see an index walked from end to end for one row. Run the
    act once before, because a connection's first statements also read the
    catalogue. The plan is the one made for these parameters; the one plan that
    a long-lived connection keeps for all of them is not seen."""
    table = table or relation.rpartition(".")[2]
    names = re.compile(rf"\b(?:FROM|JOIN)\s+{re.escape(relation)}\b", re.I)
    seen = []
    real = psycopg.Cursor.execute

    def execute(cur, query, params=None, **kw):
        if isinstance(query, str) and names.search(query):
            with cur.connection.transaction(force_rollback=True):
                probe = cur.connection.cursor()
                real(probe, "SELECT current_user::text")
                role = probe.fetchone()[0]
                real(probe, "EXPLAIN (ANALYZE, BUFFERS, TIMING OFF, FORMAT JSON) "
                     + query, params)
                plan = probe.fetchone()[0][0]["Plan"]
            nodes = list(_nodes(plan))
            over = [n for n in nodes if n.get("Relation Name") == table]
            assert over, f"the plan never reaches {table}: {query}"
            seen.append(Read(
                role, [n["Node Type"] for n in over],
                sum((n["Actual Rows"] + n.get("Rows Removed by Filter", 0)
                     + n.get("Rows Removed by Index Recheck", 0))
                    * n["Actual Loops"] for n in over),
                plan["Shared Hit Blocks"] + plan["Shared Read Blocks"],
                {n["Index Name"] for n in nodes if "Index Name" in n}))
        return real(cur, query, params, **kw)

    with mock.patch.object(psycopg.Cursor, "execute", execute):
        answer = read()
    return answer, seen
