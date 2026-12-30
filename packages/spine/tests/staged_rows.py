"""Reads the statement that writes many events at once, for stand-ins that
have no database.

Ending a notice writes one event for each person, placing or lifting a legal
hold one for each card, all in one INSERT ... SELECT. A stand-in that keeps
`(tenant, card, payload)` of every event gets them here one by one, in the
order in which the server writes them. Another shape is refused, never guessed
at; every other statement is handed back as it is. DB-free on purpose."""
from __future__ import annotations

import re

_COLUMNS = (r"INSERT INTO spine\.event_staging "
            r"\(tenant_id, card_id, literal, payload{}\) SELECT ")
#: One text for many cards: the two holds.
_CARDS = re.compile(
    _COLUMNS.format(", created_at")
    + r"%s::uuid, c\.card_id, '[a-z_.]+', %s::jsonb, clock_timestamp\(\) "
    r"FROM unnest\(%s::uuid\[\]\) WITH ORDINALITY AS c\(card_id, n\) "
    r"ORDER BY c\.n")
#: Many texts on one card: the people of a notice.
_PEOPLE = re.compile(
    _COLUMNS.format("")
    + r"%s::uuid, %s::uuid, '[a-z_.]+', e\.payload::jsonb "
    r"FROM unnest\(%s::text\[\]\) WITH ORDINALITY AS e\(payload, n\) "
    r"ORDER BY e\.n")


def staged_rows(sql: str, params) -> list:
    """`(tenant, card, payload)` of each event of `sql`, or `[params]`."""
    if not ("INSERT INTO spine.event_staging" in sql and "unnest(" in sql):
        return [params]
    if _CARDS.fullmatch(sql):
        tenant, payload, cards = params
        return [(tenant, card, payload) for card in cards]
    if _PEOPLE.fullmatch(sql):
        tenant, card, payloads = params
        return [(tenant, card, payload) for payload in payloads]
    raise AssertionError(f"not a statement this reader knows: {sql!r}")
