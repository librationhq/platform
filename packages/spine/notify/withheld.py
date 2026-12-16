"""WHY A MESSAGE WAS WITHHELD, read off its row (issue 515).

A withheld row (`delivery_projections.state = 'endpoint_suppressed'`) keeps
its reason in free text, `detail`, written by one of four writers: the mint
and the drive write exactly one word (`send.py::_consent_why`); the sibling
cancel appends its whole mark (`send.py::record_dlr`); a notice's end appends
`notice <act>d: never sent — <the seat's typed reason>` (`lifecycle.py`).
Their seal, `delivery.endpoint_suppressed`, carries the same reason as `why`.

This reads that word back for the operator's notice read. Its marks are
`restore_reach.py`'s own constants, imported by name, so each word is spelled
once. It is the second reader of `detail` beside
`restore_reach._obligation_survives` until a later slice makes it the one;
`test_withheld_reason_is_served.py` sets the two against each other on every
form the writers produce.
"""
from __future__ import annotations

import re
from types import MappingProxyType
from typing import Literal

from packages.spine.notify.restore_reach import (_ENDING_MARKS,
                                                 _OBLIGATION_ENDED,
                                                 _OBLIGATION_SURVIVES,
                                                 _SIBLING_CANCEL_MARK)

#: Every reason a writer records, and nothing else. `notice_dispatch_expired`
#: arrives with pull request 909.
WHY = ("opted_out", "no_endpoint", "declaration_revoked", "sibling_delivered",
       "notice_resolved", "notice_expired", "notice_dispatch_expired")
#: A detail no writer this module knows produced: a legacy or seated row.
UNCLASSIFIED = "unclassified"
#: The closed vocabulary the read serves.
Why = Literal[WHY + (UNCLASSIFIED,)]

_CANONICAL_WHY: MappingProxyType[str, str] = MappingProxyType(
    {w: w for w in WHY}
)
_DIRECT_WHY: MappingProxyType[str, str] = MappingProxyType(
    {w: _CANONICAL_WHY[w] for w in _OBLIGATION_SURVIVES + _OBLIGATION_ENDED}
)

_JOIN = " — "
#: The notice-end writer's mark, anchored at the start of the detail or after
#: a join, and closed by a join or the end: the first one found is the
#: writer's, because a seat's typed reason is written after it.
_ENDED = re.compile("(?:^|" + re.escape(_JOIN) + r")notice ([a-z_]+)"
                    + re.escape(_ENDING_MARKS[0]) + "(?=" + re.escape(_JOIN)
                    + r"|\Z)")


def withheld_why(detail: str | None) -> str:
    """The recorded reason of one withheld row, or `unclassified`. Pure, and
    never raises.

    The rules run in this order: (a) the mint's or the drive's one word;
    (b) the notice-end writer's mark, before (c), so a typed reason that
    spells another writer's mark cannot pass for it; (c) the sibling
    cancel's whole mark, alone or appended; (d) anything else."""
    if type(detail) is not str:
        return UNCLASSIFIED
    direct = _DIRECT_WHY.get(detail)
    if direct is not None:
        return direct
    ended = _ENDED.search(detail)
    if ended is not None:
        return _CANONICAL_WHY.get(f"notice_{ended.group(1)}", UNCLASSIFIED)
    if (detail == _SIBLING_CANCEL_MARK
            or detail.endswith(_JOIN + _SIBLING_CANCEL_MARK)):
        return _CANONICAL_WHY["sibling_delivered"]
    return UNCLASSIFIED
